#!/usr/bin/env python3
"""Audit the saved PDF against independent source values and embedded pixels.

This reads the existing publication. It does not regenerate models or figures,
and it does not certify Blockbench, Minecraft, appearance adoption or motion.
"""
from pathlib import Path
from collections import Counter
import hashlib
import json
import fitz

ROOT = Path(__file__).resolve().parents[1]
FIELDS = [
    ('身体高', 'height'), ('目線高', 'eye_height'),
    ('肩中心間', 'shoulder_center_span'), ('肩周り最大外幅', 'shoulder_outer_width'),
    ('胸部外幅', 'chest_width'), ('胸部奥行', 'chest_depth'),
    ('骨盤部外幅', 'pelvis_width'), ('骨盤部奥行', 'pelvis_depth'),
    ('腰部外幅', 'waist_width'), ('腰部奥行', 'waist_depth'),
    ('上腕幅', 'upper_arm_width'), ('太腿幅', 'thigh_width'),
    ('股関節高', 'hip_y'), ('膝高', 'knee_y'), ('肩から指先', 'arm_to_fingertip'),
]


def main():
    path = ROOT / 'review.pdf'
    source = json.loads((ROOT / 'candidates.json').read_text())['all_candidates']
    page_map = json.loads((ROOT / 'page-map.json').read_text())['pages']
    pdf = fitz.open(path)
    assert len(pdf) == len(page_map) == 30, 'Unexpected pagination'
    pages = []
    cached = {}
    for page, entry in zip(pdf, page_map):
        expected = []
        for name in entry['figures']:
            if name not in cached:
                image_path = ROOT / name
                assert image_path.exists(), name
                cached[name] = fitz.Pixmap(str(image_path)).digest.hex()
            expected.append(cached[name])
        embedded = [x['digest'].hex() for x in page.get_image_info(hashes=True)]
        assert Counter(embedded) == Counter(expected), f'Image mismatch page {page.number+1}'
        outside = []
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines', []):
                for span in line['spans']:
                    x0, y0, x1, y1 = span['bbox']
                    if x0 < -0.5 or y0 < -0.5 or x1 > page.rect.width + 0.5 or y1 > page.rect.height + 0.5:
                        outside.append(span['text'])
        assert not outside, f'Out-of-page text {page.number+1}: {outside}'
        assert 'Blockbench未確認' in page.get_text(), f'Missing verification boundary {page.number+1}'
        pages.append({'page': page.number+1, 'image_placements': len(embedded),
                      'source_pixel_digests_match': True, 'text_outside_page': False})
    values = []
    for i, candidate in enumerate(source):
        pno = 9 + i
        lines = [x.strip() for x in pdf[pno].get_text().splitlines() if x.strip()]
        assert any(x.startswith(candidate['id']+'｜') for x in lines)
        for label, key in FIELDS:
            row = lines.index(label)
            actual_u, actual_m = map(float, lines[row+1:row+3])
            assert abs(actual_u-candidate['metrics_u'][key]) <= 0.000051, (candidate['id'], key, 'u')
            assert abs(actual_m-candidate['metrics_m'][key]) <= 0.0000051, (candidate['id'], key, 'm')
            assert abs(actual_u/16-actual_m) <= 0.0000083, (candidate['id'], key, 'conversion')
        values.append({'id': candidate['id'], 'page': pno+1, 'metric_rows_checked': len(FIELDS),
                       'u_and_m_match_source_with_display_rounding': True})
    # Horizontal pairs must have the same vertical position and display scale.
    pairs = []
    for pno in [4, 5]:
        images = pdf[pno].get_image_info(hashes=True)
        assert len(images) == 8
        for i in range(0, 8, 2):
            left, right = images[i]['bbox'], images[i+1]['bbox']
            assert abs(left[1]-right[1]) < 0.1 and left[2] < right[0]
            assert abs((left[2]-left[0])-(right[2]-right[0])) < 0.1
            assert abs((left[3]-left[1])-(right[3]-right[1])) < 0.1
        pairs.append({'page': pno+1, 'horizontal_equal_scale_pairs': 4})
    result = {
        'pdf_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'pdf_bytes': path.stat().st_size, 'page_count': len(pdf),
        'source_files_are_not_regenerated': True,
        'image_placements_checked': sum(x['image_placements'] for x in pages),
        'unique_source_figures_checked': len(cached),
        'dimensional_values_checked': len(source)*len(FIELDS)*2,
        'pages': pages, 'candidate_dimension_rows': values,
        'plain_texture_pair_layout': pairs,
        'limitations': ['Numerical/source/PDF checks only.',
                       'Page-by-page visual review is recorded separately.',
                       'Blockbench and Minecraft remain unverified; adoption pending.'],
    }
    out = ROOT / 'proof/saved-pdf-checks.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({k: result[k] for k in ['pdf_sha256', 'page_count',
          'image_placements_checked', 'unique_source_figures_checked', 'dimensional_values_checked']}))


if __name__ == '__main__':
    main()
