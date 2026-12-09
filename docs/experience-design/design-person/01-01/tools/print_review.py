#!/usr/bin/env python3
"""Print the same editable HTML with WeasyPrint and embedded Noto CJK fonts."""
from pathlib import Path
import json
from weasyprint import HTML
from weasyprint.text.fonts import FontConfiguration

root=Path(__file__).resolve().parents[1]
document=HTML(filename=str(root/'review.html')).render(font_config=FontConfiguration())
expected=json.loads((root/'page-map.json').read_text())['pages']
if len(document.pages)!=len(expected):
    raise RuntimeError(f'Expected {len(expected)} pages, got {len(document.pages)}')
document.write_pdf(str(root/'review.pdf'))
result={'engine':'WeasyPrint','page_count':len(document.pages),'expected_pages':len(expected),
        'page_count_matches':True,'note':'Full saved-PDF visual inspection and numeric checks are recorded separately.'}
(root/'layout-check.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
