#!/usr/bin/env python3
"""Re-fetch and verify the frozen v06 publication, without running fetched code.

Required: --commit FULL_SHA --destination NEW_OR_SAME_COMMIT_DIRECTORY
Optional: --before-render-dir DIRECTORY --output REPORT_JSON

The destination stores paths relative to v06. Previously materialized files
whose bytes match the fetched immutable manifest are reused. The first remote
manifest bytes, URL and SHA are retained in _verification/retrieval-source.json
for a same-commit resume. An existing manifest without that provenance is not
silently accepted or overwritten. Only raw.githubusercontent.com is contacted;
redirects, access-denied responses and checksum failures have no fallback.

The code deliberately has no publication commit default. Preparing this file
does not execute a remote check or create a successful verification record.
Dependencies for PDF verification: PyMuPDF and Pillow.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import build_opener, HTTPRedirectHandler, Request
import zipfile
from zoneinfo import ZoneInfo


REPOSITORY = 'mereep11001zzz-sketch/minecraft-liferp-design'
PREFIX = 'docs/experience-design/design-person/01-01/bust-cube-study/v06'
MANIFEST_PATH = 'data/artifact-manifest.json'
METADATA_DIRECTORY = '_verification'
EXPECTED_PAGES = 17
EXPECTED_MODELS = 12
WORKERS = 6
TIMEOUT_SECONDS = 15
MAX_ATTEMPTS = 3
MANIFEST_SIZE_LIMIT = 4 * 1024 * 1024
HASH_PATTERN = re.compile(r'[0-9a-f]{64}\Z')
BLOB_PATTERN = re.compile(r'[0-9a-f]{40}\Z')
REQUIRED_STATUS_TEXT = ('全12例外観不合格', '正式採用なし')


def now_jst():
    return datetime.now(ZoneInfo('Asia/Tokyo')).isoformat(timespec='seconds')


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def blob_sha1(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()


def safe_relative(value):
    if not isinstance(value, str) or not value or '\\' in value or '\x00' in value:
        raise ValueError('A repository-relative POSIX path is required')
    path = PurePosixPath(value)
    if (path.is_absolute() or any(p in ('', '.', '..') for p in value.split('/'))
            or path.as_posix() != value or ':' in value):
        raise ValueError(f'Unsafe relative path: {value!r}')
    if path.parts[0] == METADATA_DIRECTORY:
        raise ValueError(f'Reserved verification path: {value!r}')
    return value


def safe_join(root, relative):
    relative = safe_relative(relative)
    target = root.joinpath(*PurePosixPath(relative).parts)
    # Refuse an existing symlink at any point; no file outside destination can
    # be written or used as a purported retrieved artifact.
    cursor = root
    for part in PurePosixPath(relative).parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ValueError(f'Symlink in retrieval destination: {relative!r}')
    if not target.resolve(strict=False).is_relative_to(root.resolve()):
        raise ValueError(f'Path escapes retrieval destination: {relative!r}')
    return target


def url_for(commit, relative):
    relative = safe_relative(relative)
    return f'https://raw.githubusercontent.com/{REPOSITORY}/{commit}/{quote(PREFIX + "/" + relative, safe="/")}'


def atomic_write(path, data, replace=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and not replace:
        raise FileExistsError(f'Refusing to overwrite existing file: {path}')
    descriptor, temporary = tempfile.mkstemp(prefix='.liferp-retrieval-', dir=path.parent)
    temporary = Path(temporary)
    try:
        with os.fdopen(descriptor, 'wb') as stream:
            stream.write(data)
            stream.flush()
        if replace:
            os.replace(temporary, path)
        else:
            # Hard-link creation is atomic and cannot overwrite a file that
            # another process created after the initial existence check.
            os.link(temporary, path)
            temporary.unlink()
    finally:
        if temporary.exists():
            temporary.unlink()


def write_json(path, value, replace=True):
    atomic_write(path, (json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode('utf-8'), replace=replace)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch_bytes(url, byte_limit):
    """At most three ordinary GETs, without alternate hosts or credentials."""
    history = []
    for attempt in range(1, MAX_ATTEMPTS+1):
        try:
            opener = build_opener(NoRedirect())
            request = Request(url, headers={'User-Agent': 'LifeRP-Publication-Verification/1.0',
                                            'Accept-Encoding': 'identity'})
            with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
                if response.geturl() != url:
                    raise ValueError('Unexpected redirect; no alternate URL will be used')
                data = response.read(byte_limit+1)
                if len(data) > byte_limit:
                    raise ValueError('Response exceeds the declared byte limit')
                history.append({'attempt': attempt, 'status': int(response.status), 'success': True})
                return data, history
        except HTTPError as error:
            status = int(error.code)
            history.append({'attempt': attempt, 'status': status, 'success': False,
                            'error': 'HTTPError'})
            # 401/403 and redirects are access/route failures, not reasons to
            # try another client, account, endpoint or host.
            retryable = status in (404, 408, 425, 429, 500, 502, 503, 504)
        except (URLError, TimeoutError, ConnectionError, OSError) as error:
            history.append({'attempt': attempt, 'success': False,
                            'error': type(error).__name__, 'detail': str(error)})
            retryable = True
        except Exception as error:
            history.append({'attempt': attempt, 'success': False,
                            'error': type(error).__name__, 'detail': str(error)})
            retryable = False
        if not retryable or attempt == MAX_ATTEMPTS:
            failure = RuntimeError(f'GET failed without fallback: {url}')
            failure.attempts = history
            raise failure
        time.sleep(.4 * attempt)
    raise AssertionError('Unreachable retry state')


def load_remote_manifest(commit, destination):
    target = safe_join(destination, MANIFEST_PATH)
    record_path = destination / METADATA_DIRECTORY / 'retrieval-source.json'
    source_url = url_for(commit, MANIFEST_PATH)
    if record_path.is_symlink():
        raise ValueError('Retrieval provenance is a symlink')
    if record_path.exists():
        provenance = json.loads(record_path.read_text(encoding='utf-8'))
        if provenance.get('commit') != commit or provenance.get('url') != source_url:
            raise ValueError('Destination belongs to a different commit or source URL')
        if not target.is_file():
            raise ValueError('Saved retrieval provenance exists but manifest is missing')
        data = target.read_bytes()
        if sha256(data) != provenance.get('manifest_sha256'):
            raise ValueError('Saved first-GET manifest has changed')
        return json.loads(data), data, {**provenance, 'this_run': 'reused_first_GET_bytes',
                                      'network_requests_this_run': 0}
    if target.exists():
        raise ValueError('Existing manifest has no remote provenance; use a separate destination')
    data, attempts = fetch_bytes(source_url, MANIFEST_SIZE_LIMIT)
    parsed = json.loads(data)
    provenance = {'commit': commit, 'url': source_url, 'first_get_at_jst': now_jst(),
                  'manifest_sha256': sha256(data), 'manifest_git_blob_sha1': blob_sha1(data),
                  'manifest_bytes': len(data), 'initial_get_attempts': attempts}
    atomic_write(target, data)
    write_json(record_path, provenance, replace=False)
    return parsed, data, {**provenance, 'this_run': 'first_GET',
                         'network_requests_this_run': len(attempts)}


def validate_manifest(manifest):
    files = manifest.get('files') if isinstance(manifest, dict) else None
    if not isinstance(files, list) or not files:
        raise ValueError('artifact-manifest.json must have a non-empty files array')
    seen = set()
    entries = []
    for entry in files:
        if not isinstance(entry, dict):
            raise ValueError('Artifact manifest entry is not an object')
        relative = safe_relative(entry.get('path'))
        if relative in seen:
            raise ValueError(f'Duplicate artifact manifest path: {relative}')
        seen.add(relative)
        count = entry.get('bytes')
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise ValueError(f'Invalid byte count: {relative}')
        digest, git_digest = entry.get('sha256'), entry.get('git_blob_sha1')
        if not isinstance(digest, str) or not HASH_PATTERN.fullmatch(digest):
            raise ValueError(f'Invalid SHA-256: {relative}')
        if not isinstance(git_digest, str) or not BLOB_PATTERN.fullmatch(git_digest):
            raise ValueError(f'Invalid Git blob SHA-1: {relative}')
        entries.append({'path': relative, 'bytes': count, 'sha256': digest, 'git_blob_sha1': git_digest})
    required = {'review.pdf', 'editable-models.zip', 'data/cases.json'}
    if not required.issubset(seen):
        raise ValueError(f'Missing primary artifact(s) in manifest: {sorted(required-seen)}')
    model_paths = [p for p in seen if p.startswith('models/') and p.endswith('.bbmodel')]
    if len(model_paths) != EXPECTED_MODELS:
        raise ValueError(f'Expected {EXPECTED_MODELS} manifested models; found {len(model_paths)}')
    return entries


def retrieve_artifact(commit, destination, entry, manifest_bytes):
    relative = entry['path']
    result = {'path': relative, 'url': url_for(commit, relative), 'expected': entry.copy(),
              'attempts': [], 'pass': False}
    try:
        target = safe_join(destination, relative)
        if relative == MANIFEST_PATH:
            data = manifest_bytes
            mode = 'already_fetched_initial_manifest'
        elif target.exists():
            if not target.is_file():
                raise ValueError('Retrieval target is not a file')
            data = target.read_bytes()
            mode = 'existing_bytes_reused_after_hash_check'
        else:
            data, attempts = fetch_bytes(result['url'], entry['bytes'])
            result['attempts'] = attempts
            mode = 'downloaded_this_run'
        actual = {'bytes': len(data), 'sha256': sha256(data), 'git_blob_sha1': blob_sha1(data)}
        checks = {key: actual[key] == entry[key] for key in actual}
        result.update({'actual': actual, 'checks': checks, 'retrieval': mode})
        if not all(checks.values()):
            result['error'] = 'Checksum or byte-count mismatch; no replacement or second download attempted'
            return result
        if mode == 'downloaded_this_run':
            atomic_write(target, data)
        result['pass'] = True
    except Exception as error:
        result['error'] = f'{type(error).__name__}: {error}'
        result['attempts'] = getattr(error, 'attempts', result['attempts'])
    return result


def case_relative_path(value):
    value = safe_relative(value)
    prefix = PREFIX+'/'
    if not value.startswith(prefix):
        raise ValueError(f'Model path is outside v06: {value}')
    return safe_relative(value[len(prefix):])


def verify_models(destination, entries):
    cases = json.loads(safe_join(destination, 'data/cases.json').read_text(encoding='utf-8'))['cases']
    if not isinstance(cases, list):
        raise ValueError('cases.json cases is not an array')
    paths = [case_relative_path(c['path']) for c in cases]
    manifest_models = {e['path'] for e in entries if e['path'].startswith('models/') and e['path'].endswith('.bbmodel')}
    checks = {'twelve_cases': len(cases) == EXPECTED_MODELS,
              'unique_case_ids': len({c['id'] for c in cases}) == len(cases),
              'unique_model_paths': len(set(paths)) == len(paths),
              'case_paths_equal_manifest_model_paths': set(paths) == manifest_models}
    records = []
    for case, relative in zip(cases, paths):
        data = safe_join(destination, relative).read_bytes()
        model = json.loads(data)
        elements = model['elements']
        named = {e['name']: e for e in elements}
        item_checks = {
            'json_opened': True,
            'sha256_matches_cases': sha256(data) == case['sha256'],
            'generic_model_format': model.get('meta', {}).get('model_format') == 'free',
            'format_version_5_0': model.get('meta', {}).get('format_version') == '5.0',
            'twenty_nine_elements': len(elements) == len(named) == 29,
            'exact_two_named_bust_elements': {e['name'] for e in elements if e['name'].startswith('breast_')} == {'breast_R', 'breast_L'},
        }
        cube_records = []
        for name, sign in [('breast_R', 1), ('breast_L', -1)]:
            element = named.get(name)
            if element is None:
                item_checks[f'{name}_present'] = False
                continue
            size = float(case['input']['edge_u'])
            edge = [float(b)-float(a) for a, b in zip(element['from'], element['to'])]
            expected_rotation = [-float(case['input']['downward_deg']),
                                 -sign*float(case['input']['opening_deg']), 0.]
            rotation = element.get('rotation', [])
            cchecks = {
                'cube_type': element.get('type') == 'cube',
                'six_named_faces': set(element.get('faces', {})) == {'north', 'south', 'east', 'west', 'up', 'down'},
                'three_equal_edges_match_size_input': len(edge) == 3 and all(math.isfinite(v) and abs(v-size) < 1e-8 for v in edge),
                'no_mesh_vertices': 'vertices' not in element,
                'rescale_false': element.get('rescale') is False,
                'inflate_zero': element.get('inflate', 0) == 0,
                'no_stretch': element.get('stretch', [1, 1, 1]) == [1, 1, 1],
                'saved_rotation_matches_input': len(rotation) == 3 and all(abs(float(a)-b) < 1e-8 for a, b in zip(rotation, expected_rotation)),
            }
            cube_records.append({'name': name, 'edge_lengths_u': edge, 'checks': cchecks,
                                 'pass': all(cchecks.values())})
        records.append({'id': case['id'], 'path': relative, 'sha256': sha256(data),
                        'checks': item_checks, 'cubes': cube_records,
                        'pass': all(item_checks.values()) and len(cube_records) == 2 and all(c['pass'] for c in cube_records)})
    return {'performed': True, 'checks': checks, 'models': records,
            'pass': all(checks.values()) and all(r['pass'] for r in records),
            'scope': 'Downloaded JSON/hash and static cube structure check. No downloaded Python is executed and no Blockbench GUI import is claimed.'}, cases


def verify_pdf(destination, before_directory):
    import fitz
    from PIL import Image

    pdf_path = safe_join(destination, 'review.pdf')
    render_dir = destination / METADATA_DIRECTORY / 'renders'
    if before_directory is not None and before_directory.resolve() == render_dir.resolve():
        raise ValueError('Before-render directory must be independent of the new render destination')
    render_dir.mkdir(parents=True, exist_ok=True)
    pages = []
    with fitz.open(pdf_path) as document:
        page_count = document.page_count
        for index, page in enumerate(document):
            number = index+1
            text = page.get_text('text')
            compact = re.sub(r'\s+', '', text)
            status_checks = {token: token in compact for token in REQUIRED_STATUS_TEXT}
            pixmap = page.get_pixmap(matrix=fitz.Matrix(1.2, 1.2), colorspace=fitz.csRGB, alpha=False)
            png_bytes = pixmap.tobytes('png')
            output = render_dir / f'page-{number:02d}-mupdf.png'
            atomic_write(output, png_bytes, replace=True)
            rgb = pixmap.samples
            record = {'page': number, 'render': str(output), 'render_sha256': sha256(png_bytes),
                      'rgb_sha256': sha256(rgb), 'dimensions_px': [pixmap.width, pixmap.height],
                      'matrix': [1.2, 1.2], 'colorspace': 'RGB', 'alpha': False,
                      'non_adoption_text_checks': status_checks, 'rendered': True,
                      'text_status_pass': all(status_checks.values()), 'pixel_comparison_performed': False}
            if before_directory is not None:
                baseline = before_directory / f'page-{number:02d}-mupdf.png'
                record['before_image'] = str(baseline)
                if not baseline.is_file():
                    record.update({'pixel_match': False, 'pixel_comparison_error': 'Baseline image is missing'})
                else:
                    with Image.open(baseline) as image:
                        before = image.convert('RGB')
                        before_bytes = before.tobytes()
                        same_size = before.size == (pixmap.width, pixmap.height)
                    record.update({'before_image_sha256': sha256(baseline.read_bytes()),
                                   'before_rgb_sha256': sha256(before_bytes),
                                   'pixel_comparison_performed': True,
                                   'same_dimensions': same_size,
                                   'pixel_match': same_size and before_bytes == rgb})
            else:
                record['pixel_comparison_status'] = 'not_requested_no_baseline_directory'
            pages.append(record)
    render_pass = page_count == EXPECTED_PAGES and len(pages) == EXPECTED_PAGES and all(p['rendered'] and p['text_status_pass'] for p in pages)
    comparison_requested = before_directory is not None
    comparison_complete = comparison_requested and all(p['pixel_comparison_performed'] for p in pages)
    pixels_match = comparison_complete and all(p.get('pixel_match', False) for p in pages)
    return {'performed': True, 'pdf_sha256': sha256(pdf_path.read_bytes()), 'expected_page_count': EXPECTED_PAGES,
            'actual_page_count': page_count, 'engine': 'MuPDF via PyMuPDF', 'pymupdf_version': fitz.VersionBind,
            'pages': pages, 'render_and_status_text_pass': render_pass,
            'pixel_comparison_requested': comparison_requested,
            'all_pages_pixel_comparison_performed': comparison_complete,
            'all_pages_rgb_exact_match': pixels_match if comparison_requested else None,
            'pass': render_pass and (pixels_match if comparison_requested else True),
            'scope': 'All pages freshly rendered; RGB bytes compared without resizing when baseline PNGs are supplied. This is not a new human visual inspection.'}


def verify_zip(destination, entries, cases):
    path = safe_join(destination, 'editable-models.zip')
    outer = {e['path']: e for e in entries}
    case_models = {case_relative_path(c['path']): c['sha256'] for c in cases}
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        file_names = [info.filename for info in archive.infolist() if not info.is_dir()]
        for name in file_names:
            safe_relative(name)
        checks = {'unique_members': len(names) == len(set(names)),
                  'contents_manifest_present': 'ZIP-CONTENTS.json' in file_names}
        bad_entry = archive.testzip()
        checks['testzip_ok'] = bad_entry is None
        if not checks['contents_manifest_present']:
            return {'performed': True, 'checks': checks, 'testzip_bad_entry': bad_entry,
                    'pass': False, 'error': 'ZIP-CONTENTS.json missing'}
        contents_bytes = archive.read('ZIP-CONTENTS.json')
        contents = json.loads(contents_bytes)
        if isinstance(contents, dict):
            contents = contents.get('files')
        if not isinstance(contents, list):
            raise ValueError('ZIP-CONTENTS must be a list or an object with files')
        listed = [safe_relative(e['path']) for e in contents]
        checks['unique_contents_paths'] = len(listed) == len(set(listed))
        checks['contents_covers_all_other_files'] = set(listed) == set(file_names)-{'ZIP-CONTENTS.json'}
        zip_models = {name for name in file_names if name.startswith('models/') and name.endswith('.bbmodel')}
        checks['twelve_models_match_cases'] = len(zip_models) == EXPECTED_MODELS and zip_models == set(case_models)
        records = []
        for entry in contents:
            relative = entry['path']
            data = archive.read(relative)
            digest = sha256(data)
            echecks = {'bytes_match_zip_contents': len(data) == entry['bytes'],
                       'sha256_matches_zip_contents': digest == entry['sha256']}
            if relative in outer:
                echecks['matches_manifested_standalone_artifact'] = (digest == outer[relative]['sha256'] and len(data) == outer[relative]['bytes'])
            if relative in case_models:
                echecks['model_matches_cases_sha256'] = digest == case_models[relative]
            records.append({'path': relative, 'bytes': len(data), 'sha256': digest,
                            'checks': echecks, 'pass': all(echecks.values())})
    return {'performed': True, 'zip_sha256': sha256(path.read_bytes()), 'member_count': len(names),
            'zip_contents_sha256': sha256(contents_bytes), 'checks': checks, 'members': records,
            'testzip_bad_entry': bad_entry, 'pass': all(checks.values()) and all(r['pass'] for r in records),
            'scope': 'Archive opened and CRC-tested; ZIP-CONTENTS hashes checked for every listed file. No archive member extracted or executed. README files absent from the outer manifest receive internal ZIP verification only.'}


def run(args):
    destination = args.destination.expanduser().resolve()
    if destination == Path(__file__).resolve().parents[1]:
        raise ValueError('Destination must be separate from the working v06 source directory')
    destination.mkdir(parents=True, exist_ok=True)
    meta = destination / METADATA_DIRECTORY
    if meta.is_symlink():
        raise ValueError('Verification metadata directory is a symlink')
    meta.mkdir(parents=True, exist_ok=True)
    output = args.output.expanduser().resolve() if args.output else meta/'fixed-commit-verification.json'
    report = {'edition': 'P01-01-BUST-SIZE-SHAPE-v06', 'commit': args.commit,
              'repository': REPOSITORY, 'repository_prefix': PREFIX,
              'destination': str(destination), 'started_at_jst': now_jst(),
              'status': 'in_progress', 'pass': False, 'errors': [],
              'scope': ['Primary evidence is the frozen PDF, twelve editable originals, cases manifest and model ZIP.',
                        'Only paths listed in the fetched artifact manifest are re-fetched. README and publication audit files may be excluded and are not asserted verified unless listed.',
                        'All result booleans are set from completed checks. Missing HTTP, rendering or baseline checks remain failures or explicit non-performance.',
                        'Downloaded scripts are hashed as bytes and never executed. No approval, implementation or formal adoption is performed.'],
              'pdf': {'performed': False}, 'models': {'performed': False}, 'zip': {'performed': False}}
    try:
        manifest, manifest_bytes, manifest_record = load_remote_manifest(args.commit, destination)
        report['manifest'] = manifest_record
        entries = validate_manifest(manifest)
        report['manifest_entry_count'] = len(entries)
        records = []
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            pending = [pool.submit(retrieve_artifact, args.commit, destination, entry, manifest_bytes) for entry in entries]
            for future in as_completed(pending):
                records.append(future.result())
        records.sort(key=lambda record: record['path'])
        report['artifacts'] = records
        failed = [r['path'] for r in records if not r['pass']]
        report['all_manifested_files_match'] = not failed
        if failed:
            report['errors'].append({'stage': 'retrieval', 'failed_paths': failed})
        else:
            cases = None
            for stage in ('models', 'pdf', 'zip'):
                try:
                    if stage == 'models':
                        report['models'], cases = verify_models(destination, entries)
                    elif stage == 'pdf':
                        baseline = args.before_render_dir.expanduser().resolve() if args.before_render_dir else None
                        report['pdf'] = verify_pdf(destination, baseline)
                    elif cases is not None:
                        report['zip'] = verify_zip(destination, entries, cases)
                    else:
                        report['zip'] = {'performed': False, 'pass': False,
                                         'reason': 'Cannot compare ZIP models because cases verification did not finish'}
                except Exception as error:
                    report[stage] = {'performed': False, 'pass': False,
                                     'error': f'{type(error).__name__}: {error}'}
                    report['errors'].append({'stage': stage, 'error': f'{type(error).__name__}: {error}'})
            report['pass'] = all(report.get(stage, {}).get('pass', False) for stage in ('models', 'pdf', 'zip'))
        if report['pass']:
            report['status'] = ('pass_with_all_page_rgb_match' if report['pdf']['all_pages_pixel_comparison_performed']
                                else 'pass_without_baseline_pixel_comparison')
        else:
            report['status'] = 'failed_or_incomplete'
    except Exception as error:
        report['errors'].append({'stage': 'manifest_or_setup', 'error': f'{type(error).__name__}: {error}',
                                 'attempts': getattr(error, 'attempts', [])})
        report['status'] = 'failed_or_incomplete'
    report['finished_at_jst'] = now_jst()
    report['report_path'] = str(output)
    write_json(output, report)
    print(json.dumps({'status': report['status'], 'pass': report['pass'], 'report': str(output),
                      'manifest_files': report.get('manifest_entry_count', 0), 'errors': report['errors']}, ensure_ascii=False))
    return 0 if report['pass'] else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--commit', required=True, help='Full immutable 40-character Git commit SHA; no branch or abbreviated SHA')
    parser.add_argument('--destination', required=True, type=Path, help='Separate directory for files retrieved from that commit')
    parser.add_argument('--before-render-dir', type=Path, help='Pre-publication page-XX-mupdf.png images rendered with matrix 1.2')
    parser.add_argument('--output', type=Path, help='JSON report path; defaults to DESTINATION/_verification/fixed-commit-verification.json')
    args = parser.parse_args()
    args.commit = args.commit.lower()
    if not BLOB_PATTERN.fullmatch(args.commit):
        parser.error('--commit must be a full 40-character hexadecimal Git commit SHA')
    raise SystemExit(run(args))


if __name__ == '__main__':
    main()
