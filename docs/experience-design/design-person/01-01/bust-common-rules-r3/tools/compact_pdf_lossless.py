#!/usr/bin/env python3
"""Reapply the recorded, lossless PDF stream packing and verify every page.

The manifest records stream encodings selected for the published edition.
The input is the PDF from compose_review.py before this packing stage.
Dependencies: PyMuPDF, numpy, and zopfli for streams using that compressor.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import zlib

import fitz
import numpy as np


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def pack_literals(chunk: bytes) -> bytearray:
    blocks, tail = divmod(len(chunk), 128)
    out = bytearray()
    if blocks:
        rows = np.empty((blocks, 129), dtype=np.uint8)
        rows[:, 0] = 127
        rows[:, 1:] = np.frombuffer(chunk[:blocks * 128], dtype=np.uint8).reshape(blocks, 128)
        out.extend(rows.tobytes())
    if tail:
        out.append(tail - 1)
        out.extend(chunk[-tail:])
    return out


def run_length_encode(raw: bytes) -> bytes:
    a = np.frombuffer(raw, dtype=np.uint8)
    edges = np.r_[0, np.flatnonzero(a[1:] != a[:-1]) + 1, len(a)]
    selected = np.flatnonzero(np.diff(edges) >= 3)
    out, cursor = bytearray(), 0
    for index in selected:
        start, end = int(edges[index]), int(edges[index + 1])
        if cursor < start:
            out.extend(pack_literals(raw[cursor:start]))
        blocks, tail = divmod(end - start, 128)
        value = int(a[start])
        out.extend(bytes([129, value]) * blocks)
        if tail == 1:
            out.extend(bytes([0, value]))
        elif tail:
            out.extend(bytes([257 - tail, value]))
        cursor = end
    if cursor < len(raw):
        out.extend(pack_literals(raw[cursor:]))
    out.append(128)
    return bytes(out)


def encode(raw: bytes, rule: dict, cache_dir: Path | None) -> bytes:
    expected = rule['encoded_sha256']
    cached = cache_dir / f'{expected}.bin' if cache_dir else None
    if cached and cached.exists():
        packed = cached.read_bytes()
    else:
        data = run_length_encode(raw) if rule['mode'] == 'rle' else raw
        if rule['compressor'] == 'zlib':
            packed = zlib.compress(data, rule['level'])
        elif rule['compressor'] == 'zopfli':
            import zopfli.zlib
            packed = zopfli.zlib.compress(data, numiterations=rule['iterations'])
        else:
            raise ValueError(f"Unknown compressor: {rule['compressor']}")
    if digest(packed) != expected:
        raise ValueError(f"Compressed stream differs at xref {rule['xref']}")
    return packed


def compact(source: Path, output: Path, manifest: Path, cache_dir: Path | None = None) -> dict:
    if source.resolve() == output.resolve():
        raise ValueError('Keep the uncompressed input separate from the output')
    policy = json.loads(manifest.read_text(encoding='utf-8'))
    source_doc = fitz.open(source)
    edited = fitz.open(source)
    for rule in policy['selected_streams']:
        xref = rule['xref']
        raw = edited.xref_stream(xref)
        if raw is None or digest(raw) != rule['decoded_sha256']:
            raise ValueError(f'Input stream differs at xref {xref}')
        packed = encode(raw, rule, cache_dir)
        edited.update_stream(xref, packed, compress=False)
        filters = '[/FlateDecode /RunLengthDecode]' if rule['mode'] == 'rle' else '/FlateDecode'
        edited.xref_set_key(xref, 'Filter', filters)
        edited.xref_set_key(xref, 'DecodeParms', 'null')
        if edited.xref_stream(xref) != raw:
            raise ValueError(f'Lossless decoding failed at xref {xref}')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='liferp-pdf-pack-', dir=output.parent) as directory:
        candidate = Path(directory) / 'candidate.pdf'
        edited.save(candidate, garbage=4, use_objstms=1, no_new_id=True, compression_effort=9)
        edited.close()
        final = fitz.open(candidate)
        if len(final) != len(source_doc) or final.get_toc() != source_doc.get_toc():
            raise ValueError('Page count or PDF outline changed')
        pages = []
        for index, (before, after) in enumerate(zip(source_doc, final), 1):
            if before.get_text() != after.get_text():
                raise ValueError(f'PDF text changed on page {index}')
            before_links = [(item.get('uri'), list(item['from'])) for item in before.get_links()]
            after_links = [(item.get('uri'), list(item['from'])) for item in after.get_links()]
            if before_links != after_links:
                raise ValueError(f'PDF links changed on page {index}')
            left = before.get_pixmap(matrix=fitz.Matrix(1.25, 1.25), alpha=False)
            right = after.get_pixmap(matrix=fitz.Matrix(1.25, 1.25), alpha=False)
            if (left.width, left.height, left.n) != (right.width, right.height, right.n) or left.samples != right.samples:
                raise ValueError(f'Page pixels changed on page {index}')
            pages.append({'page': index, 'pixel_sha256': digest(right.samples), 'identical': True})
        final.close()
        source_doc.close()
        size = candidate.stat().st_size
        if size >= policy.get('maximum_pdf_bytes', 12_500_000):
            raise ValueError(f'Packed PDF exceeds the upload limit: {size} bytes')
        result = {'pdf_bytes': size, 'pdf_sha256': digest(candidate.read_bytes()),
                  'page_count': len(pages), 'all_page_pixels_identical': True, 'pages': pages}
        os.replace(candidate, output)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--manifest', required=True, type=Path)
    parser.add_argument('--cache-dir', type=Path)
    parser.add_argument('--result-json', type=Path)
    args = parser.parse_args()
    result = compact(args.input, args.output, args.manifest, args.cache_dir)
    if args.result_json:
        args.result_json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in result.items() if key != 'pages'}))


if __name__ == '__main__':
    main()
