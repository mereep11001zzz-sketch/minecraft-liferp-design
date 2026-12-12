#!/usr/bin/env python3
"""Write the immutable publication inventory after PDF proofing and packaging."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib,json

HERE=Path(__file__).resolve().parents[1]
EXCLUDE={'data/artifact-manifest.json','publication-audit.md','data/fixed-commit-verification.json','data/fixed-commit-tree-verification.json'}

def main():
    files=[]
    for p in sorted(HERE.rglob('*')):
        if not p.is_file() or '__pycache__' in p.parts:continue
        relative=p.relative_to(HERE).as_posix()
        if relative in EXCLUDE:continue
        data=p.read_bytes()
        files.append({'path':relative,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),
            'git_blob_sha1':hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()})
    assert len([r for r in files if r['path'].startswith('models/') and r['path'].endswith('.bbmodel')])==12
    manifest={'edition':'P01-01-BUST-SIZE-SHAPE-v06','created_at_jst':datetime.now(ZoneInfo('Asia/Tokyo')).isoformat(timespec='seconds'),
        'repository':'mereep11001zzz-sketch/minecraft-liferp-design','branch':'work/bust-deformation-v05',
        'base_commit':'2464ec789f7f8e29516c972f2070544ecb0b00c7','paths_relative_to':'docs/experience-design/design-person/01-01/bust-cube-study/v06',
        'status':'全12例外観不合格・正式採用なし','file_count':len(files),'total_bytes':sum(r['bytes'] for r in files),
        'exclusions':sorted(EXCLUDE),'exclusion_reason':'Avoid self-reference and allow the post-save retrieval record to be appended without changing proofed artifacts.',
        'files':files}
    (HERE/'data/artifact-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'files':len(files),'bytes':manifest['total_bytes']},ensure_ascii=False))

if __name__=='__main__':main()
