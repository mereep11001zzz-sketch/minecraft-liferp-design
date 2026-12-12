#!/usr/bin/env python3
"""Compare an independently retrieved fixed checkout with an expected snapshot.

Run this script from the authoring repository after root has cloned/fetched the
fixed commit independently. No clone, fetch, model edit, image write or PDF edit
is performed here. Only data/fixed-retrieval.json in the authoring repository is
written. A missing checkout or a failed comparison is recorded as FAIL.

Expected JSON: either a list of {path, sha256, bytes}, or an object with an
``assets`` or ``files`` list. All hashes, including the two self-describing
delivery reports, must already have been filled with their final actual hashes.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess

import fitz

HERE = Path(__file__).resolve().parents[1]
AUTHORING_REPO = next(p for p in HERE.parents if (p / '.git').exists())
R2_REL = HERE.relative_to(AUTHORING_REPO)
PDF_REL = (R2_REL / 'review.pdf').as_posix()
PROOF_REL = (R2_REL / 'data/pdf-proof.json').as_posix()
OUTPUT = HERE / 'data/fixed-retrieval.json'
EDITION = 'P01-01-FINAL-REVIEW-R2'


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def git(checkout, *args):
    result = subprocess.run(['git', '-C', str(checkout), *args], capture_output=True, text=True)
    if result.returncode:
        # Commands here contain no credentials and never invoke a transport.
        raise RuntimeError('git ' + ' '.join(args) + ': ' + result.stderr.strip())
    return result.stdout.strip()


def absolute_git_path(checkout, value):
    p = Path(value)
    return p.resolve() if p.is_absolute() else (checkout / p).resolve()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkout', required=True, type=Path, help='Independently retrieved checkout; must differ from the authoring repository.')
    parser.add_argument('--commit', required=True, help='Exact 40-character fixed Git commit SHA.')
    parser.add_argument('--expected', required=True, type=Path, help='Pre-publication snapshot with actual path/sha256/bytes for every asset.')
    args = parser.parse_args()
    checkout = args.checkout.resolve()
    expected_path = args.expected.resolve()
    errors = []
    records = []
    pages = []
    expected_rows = []
    snapshot_sha = None
    expected_by_path = {}
    environment = {
        'checkout': str(checkout),
        'requested_commit': args.commit,
        'head': None,
        'head_matches_requested_commit': False,
        'independent_git_directory': False,
        'alternates_absent': False,
        'tracked_worktree_clean': False,
        'network_operations_by_this_script': False,
    }
    pdf_result = {
        'path': PDF_REL,
        'baseline_proof': PROOF_REL,
        'baseline_proof_sha256': None,
        'expected_page_count': 100,
        'actual_page_count': None,
        'all_100_RGB_hashes_match': False,
        'renderer': 'PyMuPDF 1.5x RGB, alpha=False',
        'pymupdf_version': fitz.VersionBind,
        'page_images_written': False,
    }

    def error(code, **details):
        errors.append({'code': code, **details})

    if not re.fullmatch(r'[0-9a-fA-F]{40}', args.commit):
        error('commit_must_be_exact_40_character_SHA')
    if checkout == AUTHORING_REPO.resolve():
        error('checkout_is_authoring_repository_not_independent_retrieval')
    if not checkout.is_dir():
        error('checkout_missing', path=str(checkout))
    if not expected_path.is_file():
        error('expected_snapshot_missing', path=str(expected_path))
    else:
        try:
            snapshot_sha = digest(expected_path)
            snapshot = json.loads(expected_path.read_text())
            expected_rows = snapshot if isinstance(snapshot, list) else snapshot.get('assets', snapshot.get('files'))
            if not isinstance(expected_rows, list) or not expected_rows:
                raise ValueError('expected snapshot must contain a nonempty assets/files list')
            for index, row in enumerate(expected_rows):
                if not isinstance(row, dict):
                    error('invalid_expected_row', index=index)
                    continue
                path, sha, size = row.get('path'), row.get('sha256'), row.get('bytes')
                pure = PurePosixPath(path) if isinstance(path, str) else None
                if not pure or pure.is_absolute() or '..' in pure.parts or not pure.parts or '.git' in pure.parts or '\\' in path:
                    error('unsafe_or_invalid_expected_path', index=index, path=path)
                    continue
                if not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{64}', sha):
                    error('expected_SHA_missing_or_invalid', index=index, path=path)
                if not isinstance(size, int) or isinstance(size, bool) or size < 0:
                    error('expected_size_missing_or_invalid', index=index, path=path)
                if path in expected_by_path:
                    error('duplicate_expected_path', path=path)
                expected_by_path[path] = row
            for required in [PDF_REL, PROOF_REL]:
                if required not in expected_by_path:
                    error('required_PDF_or_proof_missing_from_expected_snapshot', path=required)
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            error('invalid_expected_snapshot', detail=str(exc))
            expected_rows = []

    if checkout.is_dir():
        try:
            top = Path(git(checkout, 'rev-parse', '--show-toplevel')).resolve()
            head = git(checkout, 'rev-parse', 'HEAD')
            git_dir = absolute_git_path(checkout, git(checkout, 'rev-parse', '--git-dir'))
            common = absolute_git_path(checkout, git(checkout, 'rev-parse', '--git-common-dir'))
            inside = git(checkout, 'rev-parse', '--is-inside-work-tree') == 'true'
            clean = git(checkout, 'status', '--porcelain', '--untracked-files=no') == ''
            independent = top == checkout and inside and git_dir == common and git_dir.is_relative_to(checkout) and checkout != AUTHORING_REPO.resolve()
            environment.update(head=head, head_matches_requested_commit=head.lower() == args.commit.lower(), git_dir=str(git_dir), git_common_dir=str(common), independent_git_directory=independent, tracked_worktree_clean=clean)
            if head.lower() != args.commit.lower():
                error('checkout_HEAD_mismatch', requested=args.commit, actual=head)
            if not independent:
                error('checkout_git_directory_not_independent', git_dir=str(git_dir), common_dir=str(common), top=str(top))
            if not clean:
                error('retrieved_tracked_worktree_is_modified')
            alternate_files = sorted({git_dir / 'objects/info/alternates', common / 'objects/info/alternates'})
            present = [str(p) for p in alternate_files if p.exists()]
            env_override = {key: bool(os.environ.get(key)) for key in ['GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_OBJECT_DIRECTORY']}
            no_alternates = not present and not any(env_override.values())
            environment.update(alternates_absent=no_alternates, alternates_files_present=present, object_store_environment_override_present=env_override)
            if not no_alternates:
                error('alternates_or_object_store_override_present', files=present, environment_keys=[k for k, v in env_override.items() if v])
        except (RuntimeError, OSError, ValueError) as exc:
            error('checkout_git_inspection_failed', detail=str(exc))

    print(json.dumps({'stage': 'checkout_and_snapshot_inspected', 'expected_files': len(expected_by_path), 'errors_so_far': len(errors)}, ensure_ascii=False), flush=True)

    # Each explicit expected path is verified, even if another file fails.
    for path, row in sorted(expected_by_path.items()):
        candidate = checkout / path
        actual_sha = None
        actual_size = None
        exists = candidate.is_file()
        safe = candidate.resolve().is_relative_to(checkout)
        if not safe:
            error('retrieved_path_escapes_checkout', path=path)
        elif not exists:
            error('retrieved_file_missing', path=path)
        else:
            actual_size = candidate.stat().st_size
            actual_sha = digest(candidate)
            if actual_size != row.get('bytes') or actual_sha != row.get('sha256'):
                error('retrieved_file_hash_or_size_mismatch', path=path, expected_sha256=row.get('sha256'), actual_sha256=actual_sha, expected_bytes=row.get('bytes'), actual_bytes=actual_size)
        records.append({'path': path, 'expected_sha256': row.get('sha256'), 'actual_sha256': actual_sha, 'expected_bytes': row.get('bytes'), 'actual_bytes': actual_size, 'exists': exists, 'inside_checkout': safe, 'match': bool(exists and safe and actual_sha == row.get('sha256') and actual_size == row.get('bytes'))})

    baseline_path = HERE / 'data/pdf-proof.json'
    pdf_path = checkout / PDF_REL
    try:
        baseline = json.loads(baseline_path.read_text())
        pdf_result['baseline_proof_sha256'] = digest(baseline_path)
        baseline_rows = baseline['pages']
        baseline_by_page = {row['page']: row for row in baseline_rows}
        if sorted(baseline_by_page) != list(range(1, 101)) or len(baseline_rows) != 100 or baseline.get('page_count') != 100:
            error('baseline_proof_not_exactly_100_unique_pages')
        expected_proof = expected_by_path.get(PROOF_REL)
        if not expected_proof or expected_proof.get('sha256') != pdf_result['baseline_proof_sha256']:
            error('current_baseline_proof_differs_from_prepublication_expected_snapshot')
        expected_pdf = expected_by_path.get(PDF_REL)
        if not expected_pdf or expected_pdf.get('sha256') != baseline.get('pdf_sha256'):
            error('baseline_PDF_SHA_differs_from_expected_PDF')
        if pdf_path.is_file():
            with fitz.open(pdf_path) as document:
                pdf_result['actual_page_count'] = len(document)
                if len(document) != 100:
                    error('retrieved_PDF_not_100_pages', actual=len(document))
                for number, page in enumerate(document, 1):
                    expected_page = baseline_by_page.get(number, {})
                    pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), colorspace=fitz.csRGB, alpha=False)
                    actual_rgb_sha = hashlib.sha256(pix.samples).hexdigest()
                    pixels = [pix.width, pix.height]
                    match = actual_rgb_sha == expected_page.get('RGB_sha256') and pixels == expected_page.get('pixels')
                    pages.append({'page': number, 'expected_RGB_sha256': expected_page.get('RGB_sha256'), 'actual_RGB_sha256': actual_rgb_sha, 'expected_pixels': expected_page.get('pixels'), 'actual_pixels': pixels, 'match': match})
                    if not match:
                        error('retrieved_PDF_page_RGB_mismatch', page=number)
                    if number % 20 == 0:
                        print(json.dumps({'stage': 'PDF_RGB_comparison', 'pages': number, 'all_so_far_match': all(r['match'] for r in pages)}), flush=True)
            pdf_result['all_100_RGB_hashes_match'] = len(pages) == 100 and all(row['match'] for row in pages)
        else:
            error('retrieved_PDF_missing')
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        error('PDF_or_baseline_comparison_failed', detail=str(exc))

    all_files = bool(expected_by_path) and len(records) == len(expected_by_path) and all(row['match'] for row in records)
    passed = not errors and all_files and pdf_result['all_100_RGB_hashes_match']
    result = {
        'edition': EDITION,
        'status': 'PASS_FIXED_RETRIEVAL' if passed else 'FAIL',
        'verified_at_utc': datetime.now(timezone.utc).isoformat(),
        'fixed_commit': args.commit,
        'checkout_environment': environment,
        'expected_snapshot': {'path': str(expected_path), 'sha256': snapshot_sha, 'file_count': len(expected_by_path)},
        'summary': {'expected_file_count': len(expected_by_path), 'files_compared': len(records), 'all_expected_file_hashes_and_sizes_match': all_files, 'PDF_pages_compared': len(pages), 'all_100_PDF_RGB_hashes_match': pdf_result['all_100_RGB_hashes_match'], 'error_count': len(errors)},
        'files': records,
        'pdf': {**pdf_result, 'pages': pages},
        'errors': errors,
        'application_gate': 'PENDING_REQUIRED',
        'blockbench_application_verified_by_this_script': False,
        'formal_adoption': False,
        'complete_final_review_gate': False,
        'scope_limits': [
            'Verifies bytes in the independently retrieved fixed checkout; the caller performs clone/fetch.',
            'Does not open GitHub in a browser or prove interactive UI behavior.',
            'RGB equality ties the fetched PDF to the existing 100-page proof; it is not a new visual review.',
            'No model, image or PDF is modified; no page PNG is written.',
            'File/JSON/hash checks do not satisfy the mandatory Blockbench application roundtrip.',
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'output': str(OUTPUT), **result['summary']}, ensure_ascii=False), flush=True)
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
