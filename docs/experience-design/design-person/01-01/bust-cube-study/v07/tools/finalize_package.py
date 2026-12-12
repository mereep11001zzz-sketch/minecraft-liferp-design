#!/usr/bin/env python3
"""Package the single edited model and unchanged comparison originals."""
from pathlib import Path
import hashlib,json,zipfile
HERE=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def main():
    pairs=[('D-standard-v07.bbmodel',HERE/'models/D-standard.bbmodel'),
           ('comparison/D-standard-v06.bbmodel',HERE/'references/D-standard-v06.bbmodel'),
           ('comparison/U-standard-v06.bbmodel',HERE/'references/U-standard-v06.bbmodel')]
    note='''LifeRP 01-01 v07 / one edited standard candidate\n\nD-standard-v07: full north-face exposure passed; attachment failed.\nComparison D/U v06: byte-identical originals. U is the positive appearance reference.\nNo sizes/angles/Lean/thin derivatives were generated. No formal adoption.\nSee README.md, design.md and review.pdf in the v07 repository directory.\n'''
    target=HERE/'editable-models.zip'
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,path in pairs:
            info=zipfile.ZipInfo(name,date_time=(2026,12,12,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,path.read_bytes())
        info=zipfile.ZipInfo('README.txt',date_time=(2026,12,12,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(info,note.encode())
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        records=[]
        for name,path in pairs:
            data=z.read(name);assert data==path.read_bytes()
            records.append({'zip_path':name,'source_path':str(path.relative_to(HERE)),
                            'sha256':sha(path),'bytes':len(data),'byte_identical':True})
    dump(HERE/'data/zip-audit.json',{'archive':'editable-models.zip','sha256':sha(target),
       'edited_models':1,'unchanged_comparison_models':2,'model_records':records})
    dump(HERE/'data/stage-gate.json',{'standard_case':'D-standard-v07','full_face_exposure':True,
        'connection_pass':False,'front_slanted_tip_readable':True,'overall_pass':False,
        'new_edited_model_count':1,'size_angle_and_body_expansion_performed':False,
        'upward_models_unchanged':True,'upward_all_size_connections_certified':False,'formal_adoption':False,
        'reason_ja':'トップ面は全面露出したが付け根の空きが残る。標準の段階で止め、大小・中間角度・Lean・薄い胸郭へ展開しない。'})
    excluded={'data/artifact-manifest.json','data/fixed-commit-verification.json','publication-audit.md'}
    files=[]
    for p in sorted(HERE.rglob('*')):
        if not p.is_file() or '__pycache__' in p.parts:continue
        rel=str(p.relative_to(HERE))
        if rel in excluded:continue
        files.append({'path':rel,'bytes':p.stat().st_size,'sha256':sha(p)})
    dump(HERE/'data/artifact-manifest.json',{'edition':'v07','source_commit':'02c1a698b8fe58d67ee79fdfc08a5811d5a0f416',
       'excluded_mutable_audits':sorted(excluded),'files':files,'file_count':len(files),
       'total_bytes':sum(f['bytes'] for f in files)})
    print(json.dumps({'files':len(files),'bytes':sum(f['bytes'] for f in files),'zip_sha256':sha(target)}))
if __name__=='__main__':main()
