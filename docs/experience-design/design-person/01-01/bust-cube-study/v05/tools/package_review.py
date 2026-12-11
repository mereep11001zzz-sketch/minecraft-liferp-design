#!/usr/bin/env python3
"""Package the rejected v05 comparison originals and hash stable deliverables."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    readme = """# LifeRP 01-01 BUST-DEFORMATION v05 編集原本

全25点外観不合格・正式採用なし。比較用の25体です。

models/ の .bbmodel は個別に開ける編集原本です。
design.md は独立入力と配置式、data/cases.json は入力と原本ハッシュ、
data/measurements.csv は入力と実測、data/ranges.json は成立範囲です。
models/README.md で25点の対応を確認できます。

16頁PDFと図版は同じGitHubコミットのv05ディレクトリにあります。
生成コードの再実行には、同じコミットのリポジトリ全体とdesign.mdの依存環境が必要です。
過去版やソース原本はこのZIPに重複収録していません。

このZIPは不合格理由の再確認と編集原本の保全用で、正式採用や派生制作の許可を意味しません。
""".encode("utf-8")
    names = ["design.md", "request.md", "sources.md"]
    names += [str(p.relative_to(ROOT)) for p in sorted((ROOT / "models").glob("*")) if p.is_file()]
    names += ["data/" + n for n in ["cases.json", "measurements.csv", "independent-geometry.json", "ranges.json", "appearance-review.json", "appearance-independent.json"]]
    names += [str(p.relative_to(ROOT)) for p in sorted((ROOT / "tools").glob("*.py"))]
    hashes = {}
    with zipfile.ZipFile(ROOT / "editable-models.zip", "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in [("README.md", readme)] + [(n, (ROOT / n).read_bytes()) for n in names]:
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 12, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compresslevel=9)
            hashes[name] = sha(data)
        info = zipfile.ZipInfo("SHA256.json", date_time=(2026, 12, 12, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o100644 << 16
        archive.writestr(info, json.dumps(hashes, ensure_ascii=False, indent=2) + "\n")
    with zipfile.ZipFile(ROOT / "editable-models.zip") as archive:
        assert archive.testzip() is None
        for name, digest in hashes.items():
            assert sha(archive.read(name)) == digest
        assert sum(n.endswith(".bbmodel") for n in archive.namelist()) == 25
    excluded = {"data/artifact-manifest.json", "publication-audit.md", "data/fixed-commit-verification.json"}
    files = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
            continue
        name = str(path.relative_to(ROOT))
        if name in excluded:
            continue
        data = path.read_bytes()
        files.append({"path": name, "bytes": len(data), "sha256": sha(data), "git_blob_sha1": hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()})
    manifest = {"edition": "BUST-DEFORMATION-v05", "date_jst": "2026-12-12", "status_ja": "全25点外観不合格・正式採用なし", "excludes": sorted(excluded), "file_count": len(files), "files": files}
    (ROOT / "data/artifact-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"file_count": len(files), "total_bytes": sum(f["bytes"] for f in files), "models": 25, "zip_bytes": (ROOT / "editable-models.zip").stat().st_size, "zip_sha256": sha((ROOT / "editable-models.zip").read_bytes())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
