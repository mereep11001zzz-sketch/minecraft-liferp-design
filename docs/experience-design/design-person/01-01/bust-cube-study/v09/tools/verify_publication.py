#!/usr/bin/env python3
"""Reacquire fixed-commit v09 bytes from an independently fetched Git store.

Reads the frozen manifest, restores its payload into --output, compares every
byte with the reviewed local files, parses the corrected model and unchanged reference, and renders
every PDF page with the same 1.2 x 1.2 MuPDF matrix as compose_review.py. It does
not publish, amend a commit, regenerate models, or modify reviewed files.
"""
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import json
import math
import re
import subprocess

import fitz
from PIL import Image, ImageChops


HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
PREFIX = PurePosixPath('docs/experience-design/design-person/01-01/bust-cube-study/v09')
FROZEN_SOURCE_SHA = 'e7cbc69aa3a8bf0b7f60eaf706fdbdfc5eb824dd27b3784da774e793824c347d'
PROOF_SCALE = 1.2  # compose_review.py finish(): fitz.Matrix(1.2, 1.2), alpha=False.
EPS = 1e-8


def digest(data):
    return hashlib.sha256(data).hexdigest()


def relative_path(value):
    path = PurePosixPath(value)
    if not value or path.is_absolute() or '..' in path.parts or str(path) in ['', '.']:
        raise AssertionError(f'Invalid relative artifact path: {value!r}')
    return path


def close_values(values, expected):
    return len(values) == len(expected) and all(
        isinstance(v, (int, float)) and math.isfinite(v) and abs(v - x) <= EPS
        for v, x in zip(values, expected))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--git-dir', required=True, type=Path)
    parser.add_argument('--commit', required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    if not re.fullmatch(r'[0-9a-fA-F]{40}', args.commit):
        raise AssertionError('--commit must be the full immutable 40-hex commit SHA')
    commit = args.commit.lower()
    git_dir = args.git_dir.resolve()
    if git_dir == (REPO / '.git').resolve():
        raise AssertionError('Use the independently fetched Git object store, not the reviewed checkout .git')
    alternates = git_dir / 'objects/info/alternates'
    if alternates.exists() and alternates.read_text().strip():
        raise AssertionError('The independently fetched Git store must not borrow objects through alternates')
    output = args.output.resolve()
    if output == HERE.resolve() or HERE.resolve() in output.parents:
        raise AssertionError('--output must be separate from the reviewed v09 source directory')
    output.mkdir(parents=True, exist_ok=True)
    proof = output / '_verification'
    proof.mkdir(exist_ok=True)

    def git(*arguments):
        return subprocess.check_output(['git', '--git-dir', str(git_dir), *arguments])

    resolved = git('rev-parse', '--verify', commit + '^{commit}').decode().strip()
    if resolved != commit:
        raise AssertionError('The provided object store did not resolve the requested immutable commit')

    def fetch(path):
        return git('show', commit + ':' + str(relative_path(str(path))))

    def restore(rel, data):
        destination = output.joinpath(*relative_path(str(rel)).parts)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
        return destination

    manifest_bytes = fetch(PREFIX / 'data/artifact-manifest.json')
    if manifest_bytes != (HERE / 'data/artifact-manifest.json').read_bytes():
        raise AssertionError('Remote artifact manifest differs from reviewed local manifest')
    manifest = json.loads(manifest_bytes)
    entries = manifest['files'] if isinstance(manifest, dict) else manifest
    if not isinstance(entries, list) or not entries:
        raise AssertionError('artifact-manifest.json must contain a nonempty files list')
    paths = [str(relative_path(entry['path'])) for entry in entries]
    if len(paths) != len(set(paths)):
        raise AssertionError('Duplicate artifact paths in manifest')
    required = {'review.pdf', 'data/cases.json', 'data/independent-geometry.json',
                'data/source-register.json', 'data/pdf-layout.json'}
    if not required.issubset(paths):
        raise AssertionError(f'Manifest omits required artifacts: {sorted(required - set(paths))}')
    restore('data/artifact-manifest.json', manifest_bytes)
    restored = {}
    rows = []
    for entry, rel in zip(entries, paths):
        data = fetch(PREFIX / rel)
        if len(data) != entry['bytes'] or digest(data) != entry['sha256']:
            raise AssertionError(f'Committed artifact does not match manifest: {rel}')
        if data != (HERE / rel).read_bytes():
            raise AssertionError(f'Committed artifact differs from reviewed local bytes: {rel}')
        restored[rel] = restore(rel, data)
        rows.append({'path': rel, 'bytes': len(data), 'sha256': digest(data),
                     'matches_manifest': True, 'matches_reviewed_local': True})

    cases_document = json.loads(restored['data/cases.json'].read_bytes())
    geometry = json.loads(restored['data/independent-geometry.json'].read_bytes())
    cases = cases_document['cases']
    expected_ids = {'D-standard-v08', 'D-standard-lower-edge-fix'}
    if len(cases) != 2 or {c['id'] for c in cases} != expected_ids:
        raise AssertionError('Expected exactly the reviewed v09 corrected model and unchanged reference')
    if cases_document.get('new_models') != 1 or cases_document.get('reference_copies') != 1 or cases_document.get('size_expansion_performed') is not False:
        raise AssertionError('v09 must remain one new model and one reference, without size expansion')
    roles = {c['id']: c.get('role') for c in cases}
    if roles != {'D-standard-v08': 'reference', 'D-standard-lower-edge-fix': 'candidate'}:
        raise AssertionError('Unexpected reference/candidate roles')
    source_path = str(relative_path(cases_document['source_path']))
    source_data = fetch(source_path)
    source_sha = digest(source_data)
    if source_sha != FROZEN_SOURCE_SHA or source_sha != cases_document['source_sha256']:
        raise AssertionError('Fixed v06 D-standard source preservation failed')
    if geometry.get('source_preservation_pass') is not True:
        raise AssertionError('Reviewed independent source preservation did not pass')
    if source_data != (REPO / source_path).read_bytes():
        raise AssertionError('Committed baseline differs from reviewed local baseline')
    baseline = json.loads(source_data)
    original_elements = {e['name']: e for e in baseline['elements']}
    if len(baseline['elements']) != len(original_elements) or len(original_elements) != 29:
        raise AssertionError('Unexpected source element count')
    protected_dir = proof / 'protected-source-files'

    # v09 has four protected originals: v06 D, v08's identical D, B-F2 v17,
    # and BODY-R5. The register and independent audit must describe the same set.
    register = json.loads(restored['data/source-register.json'].read_bytes())
    protected_entries = register['sources']
    audited_sources = {r['path']: r for r in geometry['protected_sources']}
    if len(protected_entries) != 4 or len(audited_sources) != 4 or {e['path'] for e in protected_entries} != set(audited_sources):
        raise AssertionError('Expected the same four protected sources in register and independent audit')
    if source_path not in audited_sources:
        raise AssertionError('Current v08 baseline is missing from protected sources')
    protected, seen = [], set()
    for entry in protected_entries:
        rel = str(relative_path(entry['path']))
        if rel in seen:
            raise AssertionError(f'Duplicate protected source: {rel}')
        seen.add(rel)
        audit = audited_sources[rel]
        if audit.get('unchanged') is not True or audit['expected_sha256'] != entry['sha256'] or audit['observed_sha256'] != entry['sha256']:
            raise AssertionError(f'Protected source register/audit mismatch: {rel}')
        data = fetch(rel)
        if digest(data) != entry['sha256'] or ('bytes' in entry and len(data) != entry['bytes']):
            raise AssertionError(f'Protected source changed at publication commit: {rel}')
        if data != (REPO / rel).read_bytes():
            raise AssertionError(f'Protected remote/local bytes differ: {rel}')
        destination = protected_dir.joinpath(*PurePosixPath(rel).parts)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
        protected.append({'path': rel, 'bytes': len(data), 'sha256': digest(data),
                          'saved_copy': str(destination.relative_to(output)), 'unchanged': True})

    independent_cases = {r['id']: r for r in geometry['cases']}
    if set(independent_cases) != expected_ids:
        raise AssertionError('Independent geometry case set differs from the two v09 originals')
    if independent_cases['D-standard-v08']['new_contract_pass'] is not False or independent_cases['D-standard-lower-edge-fix']['new_contract_pass'] is not True:
        raise AssertionError('The before-failure and after-pass distinction under the new lower contract must be preserved')
    model_records, case_paths = [], set()
    for case in cases:
        repo_path = relative_path(case['path'])
        try:
            rel = str(repo_path.relative_to(PREFIX))
        except ValueError as exc:
            raise AssertionError(f'Case outside v09: {case["path"]}') from exc
        if rel not in restored or not rel.endswith('.bbmodel'):
            raise AssertionError(f'Case model missing from restored payload: {rel}')
        case_paths.add(rel)
        data = restored[rel].read_bytes()
        if digest(data) != case['sha256'] or digest(data) != independent_cases[case['id']]['sha256']:
            raise AssertionError(f'Model differs from case and independent audit hashes: {rel}')
        model = json.loads(data)
        elements = model['elements']
        by_name = {e['name']: e for e in elements}
        if len(elements) != len(by_name) or len(elements) != 29 or set(by_name) != set(original_elements):
            raise AssertionError(f'Model does not preserve the 29 original named elements: {rel}')
        bust_names = {name for name in by_name if name.startswith('breast_')}
        if bust_names != {'breast_R', 'breast_L'}:
            raise AssertionError(f'Model does not contain exactly the original two bust elements: {rel}')
        preserved = [name for name, e in by_name.items()
                     if name not in bust_names and e == original_elements[name]]
        if len(preserved) != 27:
            raise AssertionError(f'Non-bust element changed: {rel}')
        for name in bust_names:
            e = by_name[name]
            lengths = [float(hi) - float(lo) for lo, hi in zip(e['from'], e['to'])]
            if e.get('type') != 'cube' or not close_values(lengths, [float(case['edge_u'])] * 3):
                raise AssertionError(f'Not a true equal-edge input-sized cube: {rel}/{name}')
            if set(e.get('faces', {})) != {'north', 'south', 'east', 'west', 'up', 'down'} or 'vertices' in e:
                raise AssertionError(f'Changed face structure or introduced mesh: {rel}/{name}')
            if e.get('faces') != original_elements[name].get('faces'):
                raise AssertionError(f'Original face/UV records changed: {rel}/{name}')
            if e.get('rescale') is not False or e.get('inflate', 0) != 0 or not close_values(e.get('stretch', [1, 1, 1]), [1, 1, 1]):
                raise AssertionError(f'Cube stretch/rescale/inflate changed: {rel}/{name}')
            sign = 1 if name == 'breast_R' else -1
            if not close_values(e.get('rotation', []), [-float(case['pitch_deg']), -sign * float(case['yaw_deg']), 0.]):
                raise AssertionError(f'Saved rotation disagrees with reviewed inputs: {rel}/{name}')
        expected_pitch = 65. if case['id'] == 'D-standard-v08' else 71.
        expected_delta = [0., 0., 0.] if case['id'] == 'D-standard-v08' else [.02, 0., -.08]
        if not close_values([case['edge_u'], case['yaw_deg'], case['pitch_deg']], [2.8, 8., expected_pitch]) or not close_values(case['anchor_delta_u'], expected_delta):
            raise AssertionError(f'Inputs differ from the reviewed single-candidate contract: {rel}')
        if any(model.get(key) != baseline.get(key) for key in ['outliner', 'groups', 'textures']):
            raise AssertionError(f'Original hierarchy or textures changed: {rel}')
        standard = case['id'] == 'D-standard-v08'
        if standard and data != source_data:
            raise AssertionError('D-standard-v08 reference is not byte-identical to the frozen source')
        model_records.append({'id': case['id'], 'path': rel, 'sha256': digest(data),
            'json_parsed': True, 'elements': 29, 'true_bust_cubes': 2,
            'non_bust_elements_unchanged': 27, 'source_hierarchy_and_textures_preserved': True,
            'standard_byte_identical_to_v06': True if standard else None,
            'static_geometry_result_preserved': independent_cases[case['id']]['static_geometry_pass'],
            'new_lower_contract_result_preserved': independent_cases[case['id']]['new_contract_pass'],
            'role': case['role'],
            'appearance_rejudged': False})
    all_payload_models = {rel for rel in restored if rel.endswith('.bbmodel')}
    if case_paths != all_payload_models:
        raise AssertionError('Restored bbmodel set differs from the two reviewed v09 originals')
    if not any(r['id'] == 'D-standard-v08' for r in model_records):
        raise AssertionError('The unchanged standard model is missing')

    layout = json.loads(restored['data/pdf-layout.json'].read_bytes())
    expected_pages = int(layout['page_count'])
    if expected_pages <= 0 or layout.get('visual_review_complete') is not True:
        raise AssertionError('Finish the all-page visual proof before publication retrieval verification')
    expected_preflight = ["get_text()", "get_text('dict')", "get_image_info()"]
    if layout.get('proof_preflight') != expected_preflight or layout.get('proof_matrix') != [PROOF_SCALE, PROOF_SCALE] or layout.get('proof_alpha') is not False:
        raise AssertionError('PDF proof rendering contract does not match the approved preflight, matrix, or alpha mode')
    pdf_info = layout['pdf']
    pdf_rel = str(relative_path(pdf_info['path']))
    if pdf_rel not in restored:
        raise AssertionError('Layout audit PDF is missing from manifest payload')
    pdf_bytes = restored[pdf_rel].read_bytes()
    if digest(pdf_bytes) != pdf_info['sha256'] or len(pdf_bytes) != pdf_info['bytes']:
        raise AssertionError('Reacquired PDF differs from the approved layout-audit PDF')
    page_checks = {int(r['page']): r for r in layout['page_checks']}
    if set(page_checks) != set(range(1, expected_pages + 1)):
        raise AssertionError('Layout audit does not cover every expected page')
    pages = []
    with fitz.open(restored[pdf_rel]) as doc:
        if len(doc) != expected_pages:
            raise AssertionError('Reacquired PDF page count differs from layout audit')
        for page in doc:
            number = page.number + 1
            filename = f'page-{number:02d}-mupdf.png'
            original_proof = REPO / 'tmp/pdfs/bust-v09' / filename
            if not original_proof.is_file():
                raise AssertionError(f'Reviewed proof PNG is missing: {original_proof}')
            if digest(original_proof.read_bytes()) != page_checks[number]['mupdf_png_sha256']:
                raise AssertionError(f'Reviewed proof is stale relative to PDF layout audit: page {number}')
            destination = proof / filename
            # Match compose_review.py's image-containing preflight before rendering.
            # In MuPDF 1.26.11, get_text('dict') populates an image cache which
            # changes subsequent rendered image pixels. Fresh-process checks isolate this
            # effect; clearing the cache restores the plain-render result. Keep
            # exact pixel equality and the reviewed PDF bytes, not a tolerance.
            # See ../v08/data/renderer-retrieval-check.json for measured evidence.
            page.get_text()
            page.get_text('dict')
            page.get_image_info()
            page.get_pixmap(matrix=fitz.Matrix(PROOF_SCALE, PROOF_SCALE), alpha=False).save(destination)
            with Image.open(destination) as actual, Image.open(original_proof) as expected:
                aa, bb = actual.convert('RGB'), expected.convert('RGB')
                if aa.size != bb.size or ImageChops.difference(aa, bb).getbbox() is not None:
                    raise AssertionError(f'Reacquired PDF page pixels differ from reviewed proof: page {number}')
                pixel_size = list(aa.size)
            pages.append({'page': number, 'pixels_equal_to_reviewed_page': True,
                          'pixel_size': pixel_size, 'render_sha256': digest(destination.read_bytes()),
                          'reviewed_proof_sha256': page_checks[number]['mupdf_png_sha256']})

    result = {
        'edition': 'P01-01-BUST-LOWER-EDGE-v09', 'publication_commit': commit,
        'work_branch': 'work/bust-deformation-v05',
        'retrieval': 'immutable commit git show from the supplied independently fetched Git object store',
        'artifact_manifest_sha256': digest(manifest_bytes),
        'verified_artifacts': rows, 'verified_artifact_count': len(rows),
        'protected_sources': protected, 'models_parsed': model_records,
        'pdf': {'path': pdf_rel, 'pages': expected_pages, 'bytes': len(pdf_bytes), 'sha256': digest(pdf_bytes),
                'matrix': [PROOF_SCALE, PROOF_SCALE], 'alpha': False,
                'preflight': ["get_text()", "get_text('dict')", "get_image_info()"],
                'pixel_comparison_tolerance': 0,
                'all_pages_reopened_and_rendered': True, 'all_pixels_equal_to_reviewed_pages': True,
                'page_checks': pages},
        'formal_adoption': False, 'MOD_implementation': False, 'advanced_to_01_02': False,
        'new_models': 1, 'reference_copies': 1, 'size_expansion_performed': False,
        'scope': 'Fixed-commit byte/model/PDF retrieval verification; preserves existing geometry and appearance decisions.',
        'overall': 'PASS',
    }
    destination = proof / 'fixed-commit-verification.json'
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'commit': commit, 'files': len(rows), 'models': len(model_records),
                      'pages': expected_pages, 'protected_sources': len(protected),
                      'result': str(destination), 'overall': 'PASS'}, ensure_ascii=False))


if __name__ == '__main__':
    main()
