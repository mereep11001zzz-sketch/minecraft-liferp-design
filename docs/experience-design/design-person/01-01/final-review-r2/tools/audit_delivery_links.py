#!/usr/bin/env python3
"""Audit the current R2 delivery without editing its models, images or PDF.

The fetch manifest is a bounded current-review set, not a crawl of old reviews.
The two reports generated here cannot contain their own final SHA-256; they are
listed explicitly for an out-of-band hash after this command finishes.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import html
import json
import re
import subprocess
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit
import zipfile

import fitz

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
R1 = HERE.parent / 'final-review-r1'
EDITION = 'P01-01-FINAL-REVIEW-R2'
REMOTE = 'https://github.com/mereep11001zzz-sketch/minecraft-liferp-design'
OWNER_REPO = 'mereep11001zzz-sketch/minecraft-liferp-design'
SELF_OUTPUTS = {HERE / 'data/delivery-link-audit.json', HERE / 'data/delivery-assets.json'}
PENDING_OUTPUTS = {HERE / 'data/criteria-evidence.json', HERE / 'data/criteria-evidence.csv'}
ENTRY_DOCS = [REPO / 'README.md', REPO / 'docs/experience-design/phase-01-person.md', HERE.parent / 'README.md']
CURRENT_CATALOGS = [
    'cases-combined.json', 'postures-combined.json', 'bust-cases.json',
    'posture-cases.json', 'age-cases.json', 'age-rejected-inputs.json',
    'bust-thin-initial-placement.json', 'posture-r1-arm-comparison.json',
    'bust-figures.json', 'posture-figures.json', 'age-figures.json',
    'supplement-figures.json', 'bust-render-manifest.json',
]
IMAGE_EXTS = {'.png', '.jpg', '.jpeg', '.webp', '.svg'}


def read(path):
    return json.loads(Path(path).read_text())


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def rel(path):
    return Path(path).resolve().relative_to(REPO).as_posix()


def excluded(path):
    return any(x in {'tmp', '__pycache__', '.git'} for x in Path(path).parts) or Path(path).suffix in {'.pyc', '.pyo'}


def write(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


class Audit:
    def __init__(self):
        self.errors = []
        self.pending = []
        self.warnings = []
        self.links = []
        self.hash_checks = []
        self.hash_seen = set()
        self.assets = defaultdict(set)
        self.cache = {}
        self.model_paths = set()
        self.model_ids = set()
        self.models_by_id = {}
        self.case_ids = set()
        self.json_checked = []
        self.json_cache = {}
        self.pointer_checks = []
        self.anchor_cache = {}
        self.tracked = set()
        self.tracked_dirs = set()
        # Read the index only; do not fetch or mutate the checkout. This lets
        # unrelated root navigation distinguish sparse files from broken links.
        proc = subprocess.run(['git', 'ls-files', '-z'], cwd=REPO, capture_output=True, check=True)
        self.tracked = set(proc.stdout.decode().split('\0'))
        for path in self.tracked:
            self.tracked_dirs.update(p.as_posix() for p in Path(path).parents if p.as_posix() != '.')

    def digest(self, path):
        path = Path(path).resolve()
        if path not in self.cache:
            self.cache[path] = sha_bytes(path.read_bytes())
        return self.cache[path]

    def json_document(self, path):
        path = Path(path).resolve()
        if path not in self.json_cache:
            self.json_cache[path] = read(path)
        return self.json_cache[path]

    def json_pointer(self, path, pointer):
        value = self.json_document(path)
        if pointer == '':
            return value
        if not pointer.startswith('/'):
            raise ValueError('not an RFC 6901 JSON pointer')
        for token in pointer[1:].split('/'):
            token = token.replace('~1', '/').replace('~0', '~')
            value = value[int(token)] if isinstance(value, list) else value[token]
        return value

    def add_asset(self, path, reason):
        path = Path(path).resolve()
        if not excluded(path) and path.is_file() and path.is_relative_to(REPO):
            self.assets[path].add(reason)

    def problem(self, code, source, target, **details):
        row = {'code': code, 'source': str(source), 'target': str(target), **details}
        self.errors.append(row)

    def local(self, value, source, prefer=None):
        """Resolve a declared file path using documented local conventions."""
        if not isinstance(value, str) or not value:
            return None
        value = unquote(html.unescape(value)).split('#')[0]
        if value.startswith(('http:', 'https:')):
            parsed = self.parse_target(value, Path(source))
            return parsed.get('path')
        p = Path(value)
        if p.is_absolute():
            return p.resolve() if p.is_relative_to(REPO) else None
        if value.startswith('docs/') or value == 'README.md' and Path(source) == REPO / 'README.md':
            return (REPO / value).resolve()
        bases = [Path(prefer)] if prefer else []
        bases += [Path(source).parent, HERE, HERE / 'figures', HERE / 'renders']
        for b in bases:
            if (b / p).is_file():
                return (b / p).resolve()
        return (bases[0] / p).resolve()

    def check_file(self, path, source, expected=None, reason='declared reference', required=True):
        if path is None:
            self.problem('unresolvable_path', source, None)
            return
        path = Path(path).resolve()
        if not path.is_relative_to(REPO):
            self.problem('path_outside_repository', source, path)
            return
        rp = rel(path)
        if path in SELF_OUTPUTS:
            return
        if not path.is_file():
            if path in PENDING_OUTPUTS:
                self.pending.append({'code': 'awaiting_in_progress_evidence', 'source': str(source), 'path': rp})
            elif not required and rp in self.tracked:
                self.warnings.append({'code': 'tracked_navigation_not_materialized', 'source': str(source), 'path': rp})
            else:
                self.problem('missing_file', source, rp)
            return
        self.add_asset(path, reason)
        if expected:
            marker = (str(source), rp, expected)
            if marker not in self.hash_seen:
                self.hash_seen.add(marker)
                actual = self.digest(path)
                row = {'source': str(source), 'path': rp, 'expected_sha256': expected, 'actual_sha256': actual, 'match': actual == expected}
                self.hash_checks.append(row)
                if not row['match']:
                    self.problem('hash_mismatch', source, rp, expected_sha256=expected, actual_sha256=actual)

    def parse_target(self, raw, source):
        raw = html.unescape(raw.strip().strip('<>'))
        parsed = urlsplit(raw)
        result = {'raw': raw, 'fragment': unquote(parsed.fragment)}
        if parsed.scheme in {'http', 'https'}:
            p = unquote(parsed.path)
            tail = None
            if parsed.netloc == 'github.com' and p.startswith('/' + OWNER_REPO + '/'):
                x = p[len('/' + OWNER_REPO + '/'):]
                if x.startswith(('blob/', 'raw/')):
                    tail = x.split('/', 1)[1]
            elif parsed.netloc == 'raw.githubusercontent.com' and p.startswith('/' + OWNER_REPO + '/'):
                tail = p[len('/' + OWNER_REPO + '/'):]
            if tail is None:
                result['kind'] = 'external_url'
                return result
            if '/docs/' in tail:
                ref, rp = tail.split('/docs/', 1)
                rp = 'docs/' + rp
            elif tail.endswith('/README.md'):
                ref, rp = tail[:-len('/README.md')], 'README.md'
            else:
                # Fixed SHA refs always have one path segment; branch refs may
                # include '/'. Known current branch is handled without guessing.
                known = 'work/bust-deformation-v05/'
                if tail.startswith(known):
                    ref, rp = known[:-1], tail[len(known):]
                else:
                    ref, sep, rp = tail.partition('/')
                    if not sep:
                        result['kind'] = 'external_url'
                        return result
            result.update(kind='repository_url', ref=ref, fixed_ref=bool(re.fullmatch('[0-9a-fA-F]{40}', ref)), path=(REPO / rp).resolve())
            return result
        if parsed.scheme or raw.startswith('//'):
            result['kind'] = 'external_url'
            return result
        p = unquote(parsed.path)
        result.update(kind='local', path=(Path(source).parent / p).resolve() if p else Path(source).resolve())
        return result

    def anchors(self, path):
        path = Path(path)
        if path in self.anchor_cache:
            return self.anchor_cache[path]
        text = path.read_text()
        found = set(re.findall(r'\bid=["\']([^"\']+)["\']', text))
        counts = Counter()
        for line in text.splitlines():
            match = re.match(r'^#{1,6}\s+(.+?)\s*#*$', line)
            if not match:
                continue
            title = re.sub('<[^>]*>', '', match.group(1))
            title = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', title).replace('`', '')
            title = html.unescape(title).lower()
            title = ''.join(c for c in title if c in '-_' or c.isspace() or not unicodedata.category(c).startswith(('P', 'S', 'C')))
            slug = title.replace(' ', '-')
            n = counts[slug]
            counts[slug] += 1
            found.add(slug + (f'-{n}' if n else ''))
        self.anchor_cache[path] = found
        return found

    def audit_link(self, raw, source, page=None, line=None, image=False, current=True):
        target = self.parse_target(raw, source)
        row = {'source': rel(source), 'url': raw, 'page': page, 'line': line, 'image': image, 'kind': target['kind']}
        if target['kind'] == 'external_url':
            row['status'] = 'external_not_requested_over_network'
            self.links.append(row)
            return
        p = target['path']
        row['path'] = rel(p) if p.is_relative_to(REPO) else str(p)
        if 'ref' in target:
            row['ref'] = target['ref']
            row['fixed_ref'] = target['fixed_ref']
            row['branch_url_intentional_at_this_stage'] = not target['fixed_ref']
        if p.is_dir():
            row['status'] = 'existing_directory'
        elif p in SELF_OUTPUTS:
            row['status'] = 'generated_audit_file_out_of_band_hash'
        elif p in PENDING_OUTPUTS and not p.exists():
            row['status'] = 'pending_in_progress_evidence'
            self.pending.append({'code': 'awaiting_in_progress_evidence', 'source': rel(source), 'path': rel(p)})
        elif not p.is_file():
            if not current and (row['path'] in self.tracked or row['path'] in self.tracked_dirs):
                row['status'] = 'tracked_navigation_not_materialized'
                row['tracked_directory'] = row['path'] in self.tracked_dirs
                self.warnings.append({'code': 'tracked_navigation_not_materialized', 'source': rel(source), 'path': row['path'], 'directory': row['tracked_directory']})
            else:
                row['status'] = 'missing'
                self.problem('broken_link', rel(source), row['path'], page=page, line=line)
        else:
            row['status'] = 'exists'
            # Navigation in root/Phase does not recursively pull old reviews.
            if p.is_relative_to(HERE) or current and (p.suffix in IMAGE_EXTS | {'.bbmodel', '.md', '.py', '.json', '.csv', '.gz'}):
                self.add_asset(p, 'markdown/PDF target')
            fragment = target.get('fragment')
            if fragment and p.suffix.lower() == '.md':
                row['anchor'] = fragment
                row['anchor_exists'] = fragment in self.anchors(p)
                if not row['anchor_exists']:
                    self.problem('missing_markdown_anchor', rel(source), row['path'], fragment=fragment, line=line)
            elif fragment.startswith('page=') and p.suffix.lower() == '.pdf':
                try:
                    number = int(fragment.split('=', 1)[1])
                    with fitz.open(p) as doc:
                        valid = 1 <= number <= len(doc)
                    if not valid:
                        self.problem('pdf_page_fragment_out_of_range', rel(source), row['path'], fragment=fragment)
                except ValueError:
                    self.problem('invalid_pdf_fragment', rel(source), row['path'], fragment=fragment)
        self.links.append(row)

    def markdown(self, path, current=True):
        self.add_asset(path, 'R2 document' if current else 'synchronized entry document')
        raw = path.read_text()
        # Remove fenced code while preserving line numbers.
        text = re.sub(r'(?ms)^```.*?^```\s*$', lambda m: '\n' * m.group(0).count('\n'), raw)
        pattern = re.compile(r'(!?)\[[^\]\n]*\]\(\s*(<[^>]+>|[^\s)]+)(?:\s+["\'][^\n]*?["\'])?\s*\)')
        for m in pattern.finditer(text):
            self.audit_link(m.group(2), path, line=text[:m.start()].count('\n')+1, image=bool(m.group(1)), current=current)
        for m in re.finditer(r'(?m)^\s*\[[^\]]+\]:\s*(\S+)', text):
            self.audit_link(m.group(1), path, line=text[:m.start()].count('\n')+1, current=current)
        for m in re.finditer(r'\b(?:href|src)=["\']([^"\']+)["\']', text):
            self.audit_link(m.group(1), path, line=text[:m.start()].count('\n')+1, current=current)

    def declared(self, node, source, pointer='$'):
        """Validate current catalog paths/hashes; skip intentional audit history."""
        if isinstance(node, list):
            for i, value in enumerate(node):
                self.declared(value, source, f'{pointer}[{i}]')
            return
        if not isinstance(node, dict):
            return
        origin = f'{rel(source)}:{pointer}'
        if isinstance(node.get('path'), str) and node['path'].startswith('docs/'):
            target = self.local(node['path'], source)
            if isinstance(node.get('relative_path'), str):
                relative_target = (Path(source).parent / node['relative_path']).resolve()
                if target != relative_target:
                    self.problem('relative_path_differs_from_repo_path', origin, node['path'], relative_path=node['relative_path'])
            jp = node.get('json_pointer')
            if isinstance(jp, str) and (jp == '' or jp.startswith('/')) and target.is_file():
                try:
                    self.json_pointer(target, jp)
                    self.pointer_checks.append({'source': origin, 'path': rel(target), 'json_pointer': jp, 'exists': True})
                except (KeyError, IndexError, ValueError, TypeError, json.JSONDecodeError) as exc:
                    self.problem('invalid_json_pointer', origin, node['path'], json_pointer=jp, detail=str(exc))
        pairs = [
            ('path', 'sha256'), ('model_path', 'model_sha256'),
            ('model_path', 'sha256'), ('model', 'model_sha256'),
            ('source_body_model', 'source_body_sha256'),
            ('source_reference_pose', 'source_reference_sha256'),
            ('source_catalog', 'source_catalog_sha256'), ('image', 'image_sha256'),
        ]
        for pk, hk in pairs:
            if isinstance(node.get(pk), str) and isinstance(node.get(hk), str) and re.fullmatch('[0-9a-f]{64}', node[hk]):
                self.check_file(self.local(node[pk], source), origin, node[hk], 'current catalog hash target')
        if isinstance(node.get('image'), str) and node.get('sha256') and 'path' not in node:
            self.check_file(self.local(node['image'], source), origin, node['sha256'], 'current figure hash target')
        if isinstance(node.get('model_path'), str) and isinstance(node.get('inputs'), dict) and node['inputs'].get('model_sha256'):
            self.check_file(self.local(node['model_path'], source), origin, node['inputs']['model_sha256'], 'render source model')
        if isinstance(node.get('source_sha256'), dict):
            for p, h in node['source_sha256'].items():
                self.check_file(self.local(p, source), origin, h, 'figure source model')
        for key in ['models', 'source_models', 'render_images', 'images']:
            value = node.get(key)
            if isinstance(value, dict):
                values = value.values()
            elif isinstance(value, list):
                values = value
            else:
                values = []
            for item in values:
                if isinstance(item, str) and (item.startswith('docs/') or Path(item).suffix in IMAGE_EXTS | {'.bbmodel'}):
                    self.check_file(self.local(item, source), origin, reason='current catalog reference')
        for key, value in node.items():
            if key not in {'history', 'review_history', 'source_sha256'}:
                self.declared(value, source, pointer + '.' + key)

    def manifest(self):
        source = HERE / 'data/model-manifest.json'
        data = read(source)
        candidates, rejected = data['models'], data['rejected_models']
        cpaths = {r['path'] for r in candidates}
        rpaths = {r['path'] for r in rejected}
        if len(cpaths) != 342 or len(rpaths) != 9 or cpaths & rpaths:
            self.problem('model_manifest_counts_or_separation', rel(source), None, candidates=len(cpaths), rejected=len(rpaths), intersection=sorted(cpaths & rpaths))
        self.model_paths = cpaths | rpaths
        self.model_ids = {r['model_id'] for r in candidates + rejected}
        self.models_by_id = {r['model_id']: r for r in candidates + rejected}
        if len(self.model_ids) != len(candidates) + len(rejected):
            self.problem('duplicate_model_id', rel(source), None)
        self.case_ids = {r['id'] for r in read(HERE / 'data/cases-combined.json')['cases']}
        for row in candidates + rejected:
            self.check_file(REPO / row['path'], rel(source), row['sha256'], 'registered model: ' + row['category'])
            for expected in row.get('expected_hashes', []):
                self.check_file(REPO / row['path'], rel(source) + ':expected_hashes', expected, 'registered model')
            for source_record in row.get('source_records', []):
                if source_record.get('catalog'):
                    self.check_file(REPO / source_record['catalog'], rel(source), source_record.get('sha256'), 'inherited/current provenance catalog')
        return {'candidate_and_uv_count': len(cpaths), 'rejected_count': len(rpaths), 'total_unique_models': len(self.model_paths), 'overlap': sorted(cpaths & rpaths)}

    def pdf(self):
        pdf_path = HERE / 'review.pdf'
        map_path = HERE / 'data/page-map.json'
        data = read(map_path)
        self.add_asset(pdf_path, 'current Japanese PDF')
        self.declared(data['figures'], map_path, '$.figures')
        actual = []
        with fitz.open(pdf_path) as doc:
            if len(doc) != data['page_count']:
                self.problem('pdf_page_count_mismatch', rel(map_path), rel(pdf_path), actual=len(doc), declared=data['page_count'])
            for n, page in enumerate(doc, 1):
                for link in page.get_links():
                    if link.get('uri'):
                        actual.append((n, link['uri']))
                        self.audit_link(link['uri'], pdf_path, page=n)
            count = len(doc)
        declared = [(row['page'], row['url']) for row in data['links']]
        delta_a = list((Counter(actual) - Counter(declared)).elements())
        delta_d = list((Counter(declared) - Counter(actual)).elements())
        if delta_a or delta_d:
            self.problem('pdf_links_differ_from_page_map', rel(map_path), rel(pdf_path), only_in_pdf=delta_a, only_in_page_map=delta_d)
        for p in data['pages']:
            for model in p.get('models', []):
                self.check_file(self.local(model, map_path), f'{rel(map_path)}:page{p["page"]}', reason='PDF page model')
                if model not in self.model_paths:
                    self.problem('PDF_model_not_in_manifest', rel(map_path), model, page=p['page'])
        proof_path = HERE / 'data/pdf-proof.json'
        if proof_path.exists():
            self.check_file(pdf_path, rel(proof_path), read(proof_path).get('pdf_sha256'), 'proved current PDF')
        branch_links = [row for row in self.links if row['source'] == rel(pdf_path) and row.get('ref') and not row.get('fixed_ref')]
        return {'path': rel(pdf_path), 'sha256': self.digest(pdf_path), 'page_count': count, 'actual_uri_links': len(actual), 'page_map_links': len(declared), 'links_match_page_map': not delta_a and not delta_d, 'source_ref': data.get('source_ref'), 'branch_uri_count': len(branch_links), 'branch_links_are_intentional_at_this_stage': bool(branch_links)}

    def packages(self):
        source = HERE / 'data/package-audit.json'
        result = []
        for package in read(source)['packages']:
            zp = HERE / package['zip']
            self.check_file(zp, rel(source), package['sha256'], 'separate editable/rejected ZIP')
            expected = {row['path']: row for row in package['files']}
            gzip_only = {row['path']: row for row in package.get('ZIP_only_plaintext_tables', [])}
            failed = []
            with zipfile.ZipFile(zp) as archive:
                names = {i.filename for i in archive.infolist() if not i.is_dir()}
                for path, row in expected.items():
                    if path not in names:
                        failed.append({'path': path, 'issue': 'not_in_zip'})
                        continue
                    b = archive.read(path)
                    if sha_bytes(b) != row['sha256']:
                        failed.append({'path': path, 'issue': 'archive_hash_vs_package_audit'})
                    lp = REPO / path
                    if lp.exists():
                        self.add_asset(lp, 'ZIP source / inherited rule')
                        if self.digest(lp) != sha_bytes(b):
                            failed.append({'path': path, 'issue': 'archive_source_stale'})
                    elif path in gzip_only:
                        gp = REPO / gzip_only[path]['source_gzip_path']
                        self.add_asset(gp, 'ZIP expanded table source')
                        if gzip.decompress(gp.read_bytes()) != b:
                            failed.append({'path': path, 'issue': 'ZIP_expanded_table_differs_from_gzip'})
                    else:
                        failed.append({'path': path, 'issue': 'source_file_missing'})
                registered = set(self.model_paths)
                contents = {p for p in names if p.endswith('.bbmodel')}
                manifest_name = 'package-candidate-manifest.json' if package['category'] == 'candidate' else 'package-rejected-manifest.json'
                pm = read(HERE / 'data' / manifest_name)
                declared = {r['path'] for r in pm['models']}
                if contents != declared or not contents <= registered:
                    failed.append({'issue': 'archive_model_set_differs', 'unexpected': sorted(contents - declared), 'missing': sorted(declared - contents), 'unregistered': sorted(contents - registered)})
                for row in pm['models']:
                    if row['path'] in names and sha_bytes(archive.read(row['path'])) != row['sha256']:
                        failed.append({'path': row['path'], 'issue': 'archive_model_hash_vs_manifest'})
            if failed:
                self.problem('package_requires_refresh_or_fix', rel(source), rel(zp), details=failed)
            result.append({'path': rel(zp), 'category': package['category'], 'declared_original_count': package['original_count'], 'actual_model_count': len(contents), 'failed_checks': failed, 'pass': not failed})
        return result

    def evidence(self):
        source = HERE / 'data/criteria-evidence.json'
        csv_path = source.with_suffix('.csv')
        for p in [source, csv_path]:
            self.check_file(p, 'required current-review evidence', reason='criterion evidence')
        if not source.exists():
            return {'status': 'pending_in_progress', 'paths': [rel(source), rel(csv_path)]}
        data = read(source)
        self.declared(data, source)
        rows = data.get('rows', [])
        ids = [row['evidence_id'] for row in rows]
        if len(set(ids)) != len(ids):
            self.problem('duplicate_criterion_evidence_id', rel(source), None)
        for criterion in data.get('criteria', []):
            for evidence_id in criterion.get('evidence_ids', []):
                if evidence_id not in ids:
                    self.problem('criterion_evidence_id_missing', rel(source), evidence_id)
        for row in rows:
            origin = rel(source) + ':' + row['evidence_id']
            for ref in row.get('model_refs', []):
                original = self.models_by_id.get(ref.get('model_id'))
                if original is None or original['path'] != ref['path'] or original['sha256'] != ref['sha256']:
                    self.problem('criterion_model_identity_mismatch', origin, ref.get('path'), model_id=ref.get('model_id'))
            for figure in row.get('figure_refs', []):
                link = figure.get('page_map_ref')
                if link:
                    try:
                        mapped = self.json_pointer(REPO / link['path'], link['json_pointer'])
                        if any(mapped.get(k) != figure.get(v) for k, v in [('path', 'path'), ('sha256', 'sha256'), ('page', 'pdf_page')]):
                            self.problem('criterion_figure_page_map_mismatch', origin, figure['path'])
                    except (KeyError, IndexError, ValueError, TypeError) as exc:
                        self.problem('criterion_figure_pointer_invalid', origin, figure.get('path'), detail=str(exc))
        # Each repo-relative path token is checked, but historical prose and IDs
        # are not guessed to be files. More schema-specific checks can coexist.
        paths = set()
        def collect(value):
            if isinstance(value, dict):
                for v in value.values(): collect(v)
            elif isinstance(value, list):
                for v in value: collect(v)
            elif isinstance(value, str) and value.startswith('docs/') and '\n' not in value:
                paths.add(value.split('#')[0])
        collect(data)
        for path in paths:
            self.check_file(REPO / path, rel(source), reason='criterion evidence target')
        return {'status': 'present_and_paths_checked', 'evidence_rows': len(rows), 'declared_path_count': len(paths), 'json_pointer_count': len(self.pointer_checks), 'sha256': self.digest(source)}

    def inherited_image_metadata(self):
        """Keep the exact saved camera/UV/model sidecar of used old images."""
        images = [p for p in self.assets if p.suffix.lower() in IMAGE_EXTS and not p.is_relative_to(HERE)]
        for image in images:
            sidecar = image.with_suffix('.json')
            if sidecar.is_file():
                self.add_asset(sidecar, 'referenced inherited image projection/model sidecar')
                self.declared(read(sidecar), sidecar)

    def finish(self, model_summary, pdf_summary, package_summary, evidence_summary):
        # Include every current R2 deliverable, even one not yet indexed; leave
        # old reviews bounded to explicit current dependencies only.
        for path in HERE.rglob('*'):
            if path.is_file() and not excluded(path) and path not in SELF_OUTPUTS:
                self.add_asset(path, 'R2 current deliverable')
        for p in SELF_OUTPUTS:
            self.assets[p].add('self-generated audit; out-of-band final hash')
        files = []
        for p in sorted(self.assets, key=rel):
            if p in SELF_OUTPUTS:
                files.append({'path': rel(p), 'sha256': None, 'bytes': None, 'reasons': sorted(self.assets[p]), 'out_of_band_hash_required': True})
            else:
                files.append({'path': rel(p), 'sha256': self.digest(p), 'bytes': p.stat().st_size, 'reasons': sorted(self.assets[p]), 'out_of_band_hash_required': False})
        pending = list({json.dumps(r, sort_keys=True): r for r in self.pending}.values())
        summary = {'asset_count': len(files), 'hashed_asset_count': sum(r['sha256'] is not None for r in files), 'total_hashed_bytes': sum(r['bytes'] or 0 for r in files), 'registered_model_count': len(self.model_paths), 'link_count': len(self.links), 'hash_reference_count': len(self.hash_checks), 'error_count': len(self.errors), 'pending_count': len(pending), 'warning_count': len(self.warnings)}
        assets = {'edition': EDITION, 'scope': 'Current R2 review, all R2 documents/figures/data/rules, 351 registered originals, explicit inherited current-view images/rules/catalogs, and two separated ZIPs.', 'repository': OWNER_REPO, 'fixed_ref': None, 'remote_fetch_verified': False, 'file_count': len(files), 'total_hashed_bytes': summary['total_hashed_bytes'], 'self_referential_reports': [rel(p) for p in sorted(SELF_OUTPUTS)], 'out_of_band_instruction': 'After this script finishes, compute local SHA-256 for entries marked out_of_band_hash_required and compare those exact bytes after fixed-ref retrieval. No report can embed its own SHA-256.', 'excluded': ['tmp/**', '**/__pycache__/**', '*.pyc', 'unreferenced historical PDFs and full historical-image crawls'], 'assets': files}
        output = {'edition': EDITION, 'status': 'FAIL' if self.errors else 'WAITING_FOR_IN_PROGRESS_EVIDENCE' if pending else 'PASS_LOCAL_REFERENCES', 'summary': summary, 'models': model_summary, 'pdf': pdf_summary, 'packages': package_summary, 'criteria_evidence': evidence_summary, 'markdown_documents': self.json_checked, 'errors': self.errors, 'pending': pending, 'warnings': self.warnings, 'links': self.links, 'hash_checks': self.hash_checks, 'json_pointer_checks': self.pointer_checks, 'scope_limits': ['Local existence/hash/reference audit only. Fixed GitHub URLs and their downloaded bytes must be checked after saving.', 'Branch URLs in the current PDF are recorded intentionally, not promoted to fixed-link verification.', 'No models, source figures, or PDF are modified.', 'Does not satisfy Blockbench application roundtrip or formal adoption.']}
        write(HERE / 'data/delivery-assets.json', assets)
        write(HERE / 'data/delivery-link-audit.json', output)
        return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--strict', action='store_true', help='Return nonzero for current failures or pending evidence.')
    args = parser.parse_args()
    audit = Audit()
    model_summary = audit.manifest()
    for path in sorted(HERE.rglob('*.md')):
        if not excluded(path):
            audit.markdown(path)
            audit.json_checked.append({'path': rel(path), 'sha256': audit.digest(path), 'scope': 'all R2 markdown links'})
    for path in ENTRY_DOCS:
        if path.exists():
            audit.markdown(path, current=False)
            audit.json_checked.append({'path': rel(path), 'sha256': audit.digest(path), 'scope': 'synchronized entry markdown links; no historical crawl'})
    for name in CURRENT_CATALOGS:
        path = HERE / 'data' / name
        if path.exists():
            audit.declared(read(path), path)
    pdf_summary = audit.pdf()
    package_summary = audit.packages()
    evidence_summary = audit.evidence()
    audit.inherited_image_metadata()
    result = audit.finish(model_summary, pdf_summary, package_summary, evidence_summary)
    print(json.dumps({'status': result['status'], **result['summary']}, ensure_ascii=False))
    if args.strict and result['status'] != 'PASS_LOCAL_REFERENCES':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
