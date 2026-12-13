#!/usr/bin/env python3
"""Compose a Japanese review PDF from the edition's explicit report.json.

No model or comparison image is authored here. Each figure is placed in full,
with unchanged aspect ratio, and bound to source SHA-256 identities. Long
tables are paginated at row boundaries. The final PDF uses embedded Noto CJK
font subsets with retained CFF glyph IDs, and is reopened for proof rendering.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path

import fitz
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
TMP = REPO / 'tmp' / 'bust-common-rules-r3-pdf'
W, H = 595.275591, 841.889764  # A4 portrait, points
M = 30.0
CW = W - 2 * M
INK = (0.085, 0.16, 0.20)
TEAL = (0.04, 0.39, 0.37)
MUTED = (0.32, 0.40, 0.43)
LINE = (0.79, 0.85, 0.87)
PALE = (0.96, 0.978, 0.98)
RED = (0.68, 0.23, 0.18)
FONT_PATHS = {}
FONTS = {}
SOURCE_REF = os.environ.get('LIFERP_R3_SOURCE_REF', 'work/bust-deformation-v05')
GH = 'https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/'
EDITION = 'P01-01-BUST-COMMON-RULES-R3'
TEXT_RECORDS = []
IMAGE_RECORDS = []
PAGE_RECORDS = []
LINK_RECORDS = []


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def resolve(path):
    path = Path(path)
    if path.is_absolute():
        return path
    return REPO / path if str(path).startswith('docs/') else HERE / path


def rel(path):
    return str(Path(path).resolve().relative_to(REPO))


def init_fonts(report):
    TMP.mkdir(parents=True, exist_ok=True)
    characters = json.dumps(report, ensure_ascii=False) + Path(__file__).read_text(encoding='utf-8')
    for key, weight in [('regular', 'Regular'), ('bold', 'Bold')]:
        original = '/usr/share/fonts/opentype/noto/NotoSansCJK-' + weight + '.ttc'
        face = TTFont(original, fontNumber=0)
        sub = subset.Subsetter(options=subset.Options(retain_gids=True))
        sub.populate(text=characters)
        sub.subset(face)
        target = TMP / ('NotoCJK-' + weight + '.otf')
        face.save(target)
        FONT_PATHS[key] = target
        FONTS[key] = fitz.Font(fontfile=str(target))


def lines(value, width, size=10.5, bold=False):
    font = FONTS['bold' if bold else 'regular']
    result, line = [], ''
    for ch in str(value) + '\n':
        if ch == '\n':
            result.append(line)
            line = ''
        elif font.text_length(line + ch, fontsize=size) > width:
            if not line:
                raise ValueError('A single glyph exceeds its available width')
            result.append(line)
            line = ch
        else:
            line += ch
    return result


def text(page, x, y, value, size=10.5, bold=False, color=INK):
    """Draw with a top coordinate and a recorded, conservative text box."""
    value = str(value)
    key = 'bold' if bold else 'regular'
    width = FONTS[key].text_length(value, fontsize=size)
    box = [x, y, x + width, y + size * 1.40]
    if x < M - .5 or box[2] > W - M + .5 or y < 0 or box[3] > H - 8:
        raise ValueError(('Text outside page bounds', page.number + 1, value, box))
    page.insert_text((x, y + size), value, fontname=key, fontsize=size, color=color)
    TEXT_RECORDS.append({'page': page.number + 1, 'text': value, 'bbox': box, 'font': key, 'size_pt': size})
    return y + size * 1.40


def paragraph(page, x, y, value, width=CW, size=10.5, bold=False, color=INK, leading=None):
    leading = leading or size * 1.5
    for line in lines(value, width, size, bold):
        text(page, x, y, line, size, bold, color)
        y += leading
    return y


def link(page, rectangle, url, label):
    page.insert_link({'kind': fitz.LINK_URI, 'from': fitz.Rect(rectangle), 'uri': url})
    LINK_RECORDS.append({'page': page.number + 1, 'bbox': list(rectangle), 'url': url, 'label': label})


def link_label(page, x, y, label, target, size=8.5):
    text(page, x, y, label, size, True, TEAL)
    width = FONTS['bold'].text_length(label, fontsize=size)
    url = target if target.startswith('https://') else GH + SOURCE_REF + '/' + rel(resolve(target))
    link(page, [x, y, x + width, y + size * 1.4], url, label)
    return x + width


def page_header(doc, spec, number, count):
    page = doc.new_page(width=W, height=H)
    for key, path in FONT_PATHS.items():
        page.insert_font(fontname=key, fontfile=str(path))
    text(page, M, 15, 'LifeRP / 01-01 / BUST RULES R3', 8.8, True, TEAL)
    state = '小さめ基準承認 / 正式採用なし'
    text(page, W - M - FONTS['regular'].text_length(state, fontsize=8.8), 15, state, 8.8, False, MUTED)
    yy = paragraph(page, M, 36, spec.get('title', ''), CW, 21, True, leading=26)
    if spec.get('subtitle'):
        yy = paragraph(page, M, yy + 3, spec['subtitle'], CW, 9.7, False, MUTED, 14)
    yy += 12
    footer = 'R3 承認基準反映版 / Blockbench 再読込：別枠・未実施 / 01-02 未着手'
    text(page, M, H - 23, footer, 8.0, False, MUTED)
    right = f'{number:02d} / {count:02d}'
    width = FONTS['regular'].text_length(right, fontsize=8.5)
    text(page, W - M - width, H - 23, right, 8.5, False, MUTED)
    page.draw_line((M, H - 32), (W - M, H - 32), color=LINE, width=.7)
    PAGE_RECORDS.append({'page': number, 'kind': spec['kind'], 'title': spec.get('title', ''), 'images': [], 'models': spec.get('models', []), 'source_report_page': spec.get('_report_page')})
    return page, yy


def image(page, path, slot, model=None):
    path = resolve(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    with Image.open(path) as original:
        iw, ih = original.size
    slot = fitz.Rect(slot)
    factor = min(slot.width / iw, slot.height / ih)
    w, h = iw * factor, ih * factor
    rect = fitz.Rect(slot.x0 + (slot.width - w) / 2, slot.y0 + (slot.height - h) / 2,
                     slot.x0 + (slot.width + w) / 2, slot.y0 + (slot.height + h) / 2)
    if rect.width <= 0 or rect.height <= 0:
        raise ValueError(('Empty figure slot', path, slot))
    page.insert_image(rect, filename=str(path), keep_proportion=False)
    record = {'page': page.number + 1, 'path': rel(path), 'sha256': sha(path), 'rect': list(rect),
              'source_pixels': [iw, ih], 'placed_whole': True, 'aspect_ratio_preserved': True}
    if model:
        target = resolve(model)
        record.update(model=rel(target), model_sha256=sha(target))
        link(page, rect, GH + SOURCE_REF + '/' + rel(target), target.name)
    IMAGE_RECORDS.append(record)
    PAGE_RECORDS[-1]['images'].append(rel(path))
    return record


def table_widths(spec):
    values = spec.get('widths') or [1] * len(spec['headers'])
    total = sum(values)
    return [CW * v / total for v in values]


def row_height(row, widths, size, bold=False):
    return max(25, max(len(lines(v, width - 14, size, bold)) for v, width in zip(row, widths)) * size * 1.45 + 11)


def paginate(report):
    result = []
    for number, source in enumerate(report.get('pages', []), 1):
        spec = dict(source)
        spec['_report_page'] = number
        if spec['kind'] != 'table':
            result.append(spec)
            continue
        widths = table_widths(spec)
        size = spec.get('font_size', 9.6)
        header = row_height(spec['headers'], widths, size, True)
        caption_h = len(lines(spec.get('caption', ''), CW, 9.2)) * 13.5 if spec.get('caption') else 0
        title_h = len(lines(spec.get('title', '') + ' / 99・99', CW, 21, True)) * 26
        subtitle_h = 3 + len(lines(spec['subtitle'], CW, 9.7)) * 14 if spec.get('subtitle') else 0
        start_y = 36 + title_h + subtitle_h + 12
        maxheight = H - 48 - 10 - caption_h - start_y
        current, height, groups = [], header, []
        for row in spec['rows']:
            if len(row) != len(spec['headers']):
                raise ValueError(('Wrong table column count', number, row))
            rh = row_height(row, widths, size)
            if rh + header > maxheight:
                raise ValueError(('One row exceeds a page', number, row))
            if current and height + rh > maxheight:
                groups.append(current)
                current, height = [], header
            current.append(row)
            height += rh
        if current or not groups:
            groups.append(current)
        for index, rows in enumerate(groups, 1):
            child = dict(spec)
            child['rows'] = rows
            if len(groups) > 1:
                child['title'] = spec['title'] + f' / {index}・{len(groups)}'
            result.append(child)
    return result


def draw_table(page, spec, y):
    widths = table_widths(spec)
    size = spec.get('font_size', 9.6)
    for index, row in enumerate([spec['headers']] + spec['rows']):
        bold = index == 0
        height = row_height(row, widths, size, bold)
        if y + height > H - 55:
            raise ValueError(('Table overflows', page.number + 1, row))
        x = M
        for cell, width in zip(row, widths):
            fill = (.89, .95, .94) if bold else ((.972, .984, .986) if index % 2 else (1, 1, 1))
            page.draw_rect(fitz.Rect(x, y, x + width, y + height), fill=fill, color=LINE, width=.4)
            paragraph(page, x + 7, y + 5, cell, width - 14, size, bold, TEAL if bold else INK, size * 1.45)
            x += width
        y += height
    if spec.get('caption'):
        paragraph(page, M, y + 10, spec['caption'], CW, 9.2, False, MUTED, 13.5)


def draw_figure(page, spec, y):
    caption = spec.get('caption', '')
    status = spec.get('status', '')
    captionlines = lines(caption, CW, 9.5) if caption else []
    bottom = H - 48 - 13.8 * len(captionlines) - (17 if status else 0) - (16 if spec.get('models') else 0)
    if bottom - y < 140:
        raise ValueError(('Figure text leaves insufficient area', page.number + 1, spec['title']))
    page.draw_rect(fitz.Rect(M, y, W - M, bottom), fill=PALE, color=LINE, width=.5)
    rec = image(page, spec['image'], [M + 3, y + 3, W - M - 3, bottom - 3])
    if 'same_scale' in spec:
        rec['same_scale_statement'] = spec['same_scale']
    cy = bottom + 8
    if caption:
        cy = paragraph(page, M, cy, caption, CW, 9.5, False, INK, 13.8)
    if status:
        cy = paragraph(page, M, cy + 2, status, CW, 9.2, True, RED, 13.5)
    models = spec.get('models', [])
    if models:
        paths = [resolve(x) for x in models]
        for path in paths:
            if not path.is_file():
                raise FileNotFoundError(path)
        PAGE_RECORDS[-1]['model_sha256'] = {rel(p): sha(p) for p in paths}
        label = '対応原本・判定表'
        link_label(page, M, H - 47, label, spec.get('ledger', 'data/review-register.csv'))
        # The full, clickable exact source paths are also recorded in page-map.


def draw_text(page, spec, y):
    for block in spec.get('paragraphs', []):
        if isinstance(block, str):
            block = {'text': block}
        heading = block.get('heading')
        if heading:
            y = paragraph(page, M, y, heading, CW, 13, True, TEAL, 18) + 4
        y = paragraph(page, M, y, block.get('text', ''), CW, block.get('font_size', 11.3), False, INK, 17) + 14
    if y > H - 42:
        raise ValueError(('Text page overflows', page.number + 1, spec['title'], y))


def draw_page_links(page, spec):
    if not spec.get('links'):
        return
    x = M
    for item in spec['links']:
        if x > M:
            text(page, x, H - 47, ' / ', 8.5, False, MUTED)
            x += FONTS['regular'].text_length(' / ', fontsize=8.5)
        x = link_label(page, x, H - 47, item['label'], item['path'], 8.5)


def draw_cover(page, spec, y):
    bullets = spec.get('summary', [])
    if bullets:
        for index, item in enumerate(bullets, 1):
            y = paragraph(page, M + 10, y, f'{index:02d}  {item}', CW - 20, 12.2, index == 1, INK, 18) + 11
    if spec.get('image'):
        image(page, spec['image'], [M, y + 2, W - M, H - 74])
    else:
        y = paragraph(page, M, y + 18, spec.get('note', '比較・原本・判定を同版で保存。形の正式採用はまだ行わない。'), CW, 12.2, False, TEAL, 20)
    if spec.get('source'):
        link_label(page, M, H - 48, '継承した R2 と後続記録', spec['source'], 8.8)


def compose(report_path, output_path):
    global SOURCE_REF, EDITION
    report = read(report_path)
    for records in [TEXT_RECORDS, IMAGE_RECORDS, PAGE_RECORDS, LINK_RECORDS]:
        records.clear()
    SOURCE_REF = os.environ.get('LIFERP_R3_SOURCE_REF', report.get('source_ref', SOURCE_REF))
    EDITION = report.get('edition', EDITION)
    init_fonts(report)
    plan = paginate(report)
    if not plan:
        raise ValueError('report.json contains no pages')
    document = fitz.open()
    for number, spec in enumerate(plan, 1):
        page, y = page_header(document, spec, number, len(plan))
        kind = spec['kind']
        if kind == 'figure':
            draw_figure(page, spec, y)
        elif kind == 'table':
            draw_table(page, spec, y)
        elif kind == 'text':
            draw_text(page, spec, y)
        elif kind == 'cover':
            draw_cover(page, spec, y)
        else:
            raise ValueError(('Unknown report page kind', kind))
        if kind != 'figure':
            draw_page_links(page, spec)
    document.set_metadata({'title': report.get('title', 'LifeRP 01-01 バスト共通ルール R3'),
        'author': 'LifeRP design review', 'subject': '承認された小さめR3-D134を基準に原本・入力・判定を同版で保存。全体の正式採用なし。Blockbench再読込は別枠・未実施。',
        'keywords': 'LifeRP, 01-01, R3, approved small visual reference, not formally adopted, Blockbench unexecuted'})
    document.set_toc([[1, p['title'], i + 1] for i, p in enumerate(plan)])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(output_path, garbage=4, deflate=True)
    document.close()
    save(HERE / 'data' / 'pdf-page-map.json', {'edition': EDITION, 'source_ref': SOURCE_REF,
        'pdf_path': rel(output_path), 'pdf_sha256': sha(output_path), 'report_sha256': sha(report_path),
        'page_count': len(plan), 'pages': PAGE_RECORDS, 'images': IMAGE_RECORDS,
        'text': TEXT_RECORDS, 'links': LINK_RECORDS, 'all_images_whole': True,
        'font_policy': 'NotoSansCJK original Regular/Bold, subset retains glyph IDs',
        'approved_small_visual_reference': report.get('approved_small_visual_reference'),
        'formal_adoption': False, 'blockbench_reload_status': 'UNEXECUTED'})
    return len(plan)


def proof(pdf_path, scale=1.25):
    out = TMP / 'pages'
    out.mkdir(parents=True, exist_ok=True)
    document = fitz.open(pdf_path)
    records = []
    for i, page in enumerate(document):
        target = out / f'page-{i + 1:03d}.png'
        pixmap = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
        pixmap.save(target)
        body = page.get_text()
        if not body.strip():
            raise ValueError(('Empty PDF text page', i + 1))
        if '\ufffd' in body:
            raise ValueError(('Replacement glyph in PDF extraction', i + 1))
        images = page.get_images(full=True)
        records.append({'page': i + 1, 'render': str(target), 'render_sha256': sha(target),
                        'text_char_count': len(body), 'image_count': len(images),
                        'rendered': True, 'visual_inspection': 'PENDING'})
    document.close()
    contact_paths = []
    font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 18)
    for start in range(0, len(records), 6):
        group = records[start:start + 6]
        width, height = 1500, 3 * 370
        sheet = Image.new('RGB', (width, height), '#dce5e8')
        draw = ImageDraw.Draw(sheet)
        for index, row in enumerate(group):
            im = Image.open(row['render']).convert('RGB')
            im.thumbnail((734, 330), Image.Resampling.LANCZOS)
            x, y = 8 + (index % 2) * 750, 8 + (index // 2) * 370
            sheet.paste(im, (x + (734 - im.width) // 2, y + 28))
            draw.text((x + 8, y), f"p{row['page']:02d}", fill='#183840', font=font)
        target = TMP / f'contact-{start + 1:03d}-{start + len(group):03d}.png'
        sheet.save(target)
        contact_paths.append(str(target))
    save(HERE / 'data' / 'pdf-proof.json', {'edition': EDITION, 'pdf_path': rel(pdf_path),
        'pdf_sha256': sha(pdf_path), 'page_count': len(records), 'pages': records,
        'contact_sheets': contact_paths, 'all_pages_rendered': True,
        'visual_inspection_status': 'PENDING', 'font_visual_check': 'PENDING',
        'blockbench_reload_status': 'UNEXECUTED'})
    return contact_paths


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--report', type=Path, default=HERE / 'data' / 'report.json')
    parser.add_argument('--output', type=Path, default=HERE / 'review.pdf')
    parser.add_argument('--proof', action='store_true')
    args = parser.parse_args()
    pages = compose(args.report, args.output)
    contacts = proof(args.output) if args.proof else []
    print(json.dumps({'pdf': str(args.output), 'pages': pages, 'sha256': sha(args.output), 'contacts': contacts}, ensure_ascii=False))


if __name__ == '__main__':
    main()
