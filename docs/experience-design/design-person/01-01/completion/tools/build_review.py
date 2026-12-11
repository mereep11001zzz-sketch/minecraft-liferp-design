#!/usr/bin/env python3
"""Build the 10-page inventory report; reuse existing figures without model generation."""
from pathlib import Path
import argparse
import csv
import hashlib
import importlib.util
import json
import math
import tempfile

import fitz
from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parents[1]
BASE = HERE.parent
REPO = BASE.parents[3]
SOURCE = "6aca0dd13cce3ab33e78db01f42ec98c4db11be8"
URL = "https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/" + SOURCE + "/"
EDITION = "P01-01-COMP-R1"
spec = importlib.util.spec_from_file_location(
    "saved_v17_pdf_layout", BASE / "roughs/b-m2-b-f2/v17/tools/build_review.py")
style = importlib.util.module_from_spec(spec)
spec.loader.exec_module(style)
W, H, M = style.PAGE_W, style.PAGE_H, style.MARGIN
CW = W - 2 * M
INK, SECOND, ACCENT, LINE, PALE = style.INK, style.SECOND, style.ACCENT, style.LINE, style.PALE


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def num(v):
    return f"{float(v):.6f}".rstrip("0").rstrip(".")


def wrapped(d, value, width, size=13.2, bold=False):
    font = d.fonts["bold" if bold else "regular"]
    lines = []
    for paragraph in str(value).split("\n"):
        line = ""
        for ch in paragraph:
            if line and font.text_length(line + ch, fontsize=size) > width:
                lines.append(line)
                line = ch
            else:
                line += ch
        lines.append(line)
    return lines


def table(d, y, widths, rows, size=13.2, minimum=39, leading=1.5):
    assert abs(sum(widths) - CW) < 0.1
    for ri, row in enumerate(rows):
        cells = [wrapped(d, value, width - 18, size, ri == 0)
                 for value, width in zip(row, widths)]
        height = max(minimum, max(map(len, cells)) * size * leading + 18)
        assert y + height <= 1125, (d.titles[-1], row, y, height)
        d.rect((M, y, W - M, y + height),
               PALE if ri == 0 else ((1, 1, 1) if ri % 2 else (.95, .965, .975)),
               LINE, .6)
        x = M
        for lines, width in zip(cells, widths):
            for li, line in enumerate(lines):
                d.text(x + 9, y + 9 + li * size * leading, line, size, ri == 0)
            x += width
        y += height
    return y


def start(d, title, subtitle):
    d.start(title, "LifeRP 01-01 | " + EDITION + " | 2026-12-11 JST")
    return d.wrap(M, 105, subtitle, CW, 14, leading=1.55)


def note(d, y, title, body):
    lines = wrapped(d, body, CW - 30, 13.6)
    height = 58 + len(lines) * 20
    assert y + height < 1130
    d.rect((M, y, W - M, y + height), PALE)
    d.text(M + 15, y + 13, title, 17, True, ACCENT)
    for i, line in enumerate(lines):
        d.text(M + 15, y + 45 + 20 * i, line, 13.6)
    return y + height


def source_link(d, y, label, path):
    d.text(M, y, label, 12.5, True, ACCENT)
    d.link((M, y, W-M, y+22), uri=URL + str(path.relative_to(REPO)))


def gallery(d, ids, y=175, views=("front", "side")):
    cell = CW / 5
    iw = cell - 8
    ih = iw * 800 / 700
    for row, view in enumerate(views):
        top = y + row * (ih + 38)
        for i, cid in enumerate(ids):
            x = M + i * cell + 4
            d.text(x + 3, top, cid + " / " + ("正面" if view == "front" else "真横"),
                   12.5, True, ACCENT)
            d.image(BASE / f"figures/{cid}-{view}-plain.png",
                    (x, top+25, x+iw, top+25+ih))
    return y + 2*(ih+38) + 8


def build():
    adults = json.loads((HERE/"adult-inventory.json").read_text())
    by = {row["candidate_id"]: row for row in adults["candidates"]}
    baseline = json.loads((HERE/"baseline-measurements.json").read_text())
    boxes = list(csv.DictReader((HERE/"baseline-box-dimensions.csv").open()))
    d = style.Layout()

    y = start(d, "01-01の完成条件と、今ある証拠",
              "標準男女2体に加え、年齢・身長・体格を同じ規則で扱い、後工程が寸法を使えるところまで。"
              "本冊は既存資料の棚卸し。新モデルの制作・採用確定はしていない。")
    y = note(d, y+18, "現在地：棚卸しを完了し、01-01全体は未完",
             "最新標準候補：男性B-M2 v16／女性B-F2 v17。旧成人15案は別系列。"
             "比較資料の保存、数値検査、けーくんの形の採用、MOD実機合格を別に管理する。")
    rows = [["完成条件", "完成までに揃えるもの", "現時点"]]
    entries = [
        ("1 成人基準", "全箱寸法・標準採否・測定直立・T姿勢・床と原点", "2候補あり／採否と測定姿勢は未判定"),
        ("2 年齢と成長", "必要区分・代表・比率・成長と個人差", "成人以外の代表は未制作"),
        ("3 身長と骨格", "年齢別範囲・伸縮配分・独立比率・統一測定", "旧H/A差分あり／最新範囲なし"),
        ("4 筋肉と肉付き", "部位別差分・上下限・連動・組合せ限界", "旧V/Xあり／合成後の制約未整備"),
        ("5 保持と引渡し", "接続・床・左右・空顔8×8・整数UV・外寸と基準点", "現行2体の数値確認／目線・座高等は未登録"),
        ("6 代表と限界", "同条件の無地四方向・プレイ距離・端と補間", "最新規則での年齢・体格全域は未確認"),
        ("7 採否と再現", "原本・表・PDF・採否・入口を同じ保存点へ", "本冊は棚卸し版／全体採否は未了"),
    ]
    rows.extend(entries)
    y = table(d, y+20, [127, 374, CW-501], rows, 13.1)
    d.wrap(M, y+22, "次：標準候補と測定方法の採否 → 変形軸と許容範囲 → 年齢代表・未確認の端だけを比較。"
           "関節軸・可動域・動作中の接触は01-02、肌・顔立ち・髪・服は02。", CW, 14)
    source_link(d, 1090, "根拠：開始時点6aca0ddの01正本と、成人15案の当時の設計",
                REPO/"docs/experience-design/phase-01-person.md")

    y = start(d, "成人15案の分類：11案の差分、4案の参考",
              "「引き継げる」は比較軸・固定条件・差分の考え方を指す。旧メッシュ、絶対寸法、"
              "UVをそのまま最新原本へ移さない。足りない項目は既存案と別に管理する。")
    concise = [
        ("N0", "28uの旧基準", "参考", "最新標準・採用身長にはしない"),
        ("A1", "肩中心7.2→8.4", "差分", "狭める側・腕取付と接合"),
        ("A2", "胸奥行3.6→4.8", "差分", "薄くする側・胸パーツとの関係"),
        ("A3", "腰外幅5.6→6.8", "差分", "脚中心固定時の接合・狭める側"),
        ("A4", "全高固定・股+1.5／膝+0.75", "差分", "長胴側・部位への配分"),
        ("E1", "肩優位の複合輪郭", "参考", "性別の必須骨格にしない"),
        ("E2", "腰優位の複合輪郭", "参考", "複合変更を単独差の証拠にしない"),
        ("E3", "肩・腰が広い複合輪郭", "参考", "同時最大の成立を示してはいない"),
        ("V1", "骨長固定の細身", "差分", "最新の部位別差分と下限"),
        ("V2", "骨長固定の筋肉の張り", "差分", "太腿接触0u／上限未判定"),
        ("V3", "骨長固定の肉付き", "差分", "太腿重なり0.5u／限界再確認"),
        ("X1", "E2＋（V2−N0）", "差分", "加算後の最新接合とUV"),
        ("X2", "E1＋（V3−N0）", "差分", "太腿重なり0.5u／合成上限"),
        ("H1", "成人26u", "差分", "子ども代表・採用下限ではない"),
        ("H2", "成人30u", "差分", "採用上限ではない／複合端なし"),
    ]
    y = table(d, y+18, [56, 260, 70, CW-386],
              [["案", "旧比較の内容（u）", "分類", "残る確認"]]+concise, 12.8, 43)
    d.wrap(M, y+18, "旧15案は全て成人。年齢代表、各軸の上下限、最新2体への変形、"
           "高身長＋細身などの組合せ、目線・座高の正式基準が不足している。", CW, 13.8)
    source_link(d, 1090, "数値原本：candidates.json（固定版）", BASE/"candidates.json")

    y = start(d, "旧比較の画像 1：基準と独立した寸法差",
              "保存済みの無地画像を再利用。各原画像700×800pxを同率で配置している。"
              "この旧系列内の比較であり、最新標準2体との同条件比較はまだない。")
    y = gallery(d, ["N0", "A1", "A2", "A3", "A4"])
    y = table(d, y+8, [60, 330, CW-390], [
        ["案", "変更した値", "固定・注意"],
        ["N0", "旧比較基準。全高28、肩中心7.2", "最新の標準寸法として採用しない"],
        ["A1", "肩中心間隔+1.2", "腕の基準位置は左右各0.6移動する従属量"],
        ["A2", "胸郭奥行+1.2", "幅・身長・腰・四肢の入力は固定"],
        ["A3", "腰外幅+1.2", "股の仮中心間隔2.9と太腿寸法は固定"],
        ["A4", "股高+1.5、膝高+0.75", "全高・頭・手足固定。最新の胴短縮操作とは別"],
    ], 13, 47)
    source_link(d, 1090, "画像の元資料：成人15案・30頁PDF（固定版）", BASE/"review.pdf")

    start(d, "旧比較の画像 2：複合輪郭と量感の重ね方",
          "E1～E3は複数の寸法が同時に変わる輪郭の参考。X1/X2は輪郭へ量感差分を加える例。"
          "男性・女性というラベルから筋肉・肉付き・身長を固定する規則にはしない。")
    y = gallery(d, ["E1", "E2", "E3", "X1", "X2"])
    y = table(d, y+8, [60, 330, CW-390], [
        ["案", "旧入力の概要（u）", "今回の扱い"],
        ["E1", "肩8.2／胸6.4×4.0／腰幅5.2", "肩優位の参考。単独軸試験にはしない"],
        ["E2", "肩6.6／胸5.8×4.2／腰幅6.4", "腰優位の参考。現行B-F2とは別原本"],
        ["E3", "肩8.2／胸幅6.4／腰幅6.8", "同時変更の参考。上限合格ではない"],
        ["X1", "E2＋（V2−N0）", "筋肉差分を加える規則を再検証。太腿接触0u"],
        ["X2", "E1＋（V3−N0）", "肉付き差分を加える規則を再検証。太腿重なり0.5u"],
    ], 13, 47)
    source_link(d, 1090, "差分と従属変化：旧生成器 model_build.py（固定版）", BASE/"tools/model_build.py")

    start(d, "旧比較の画像 3：成人身長と量感の単独差",
          "H1/H2は成人の26/30u比較。子どもや年齢別上下限の代わりにはならない。"
          "V群は関節基準点と骨長を保つが、内部の骨・胸郭容積を固定したモデルではない。")
    y = gallery(d, ["H1", "H2", "V1", "V2", "V3"])
    y = table(d, y+8, [60, 330, CW-390], [
        ["案", "旧入力の概要（u）", "今回の扱い"],
        ["H1", "全高26／股高12／膝6", "頭・手足の寸法はN0固定。採用下限ではない"],
        ["H2", "全高30／股高14／膝7", "部位長に配分。高身長と量感の交差は未制作"],
        ["V1", "上腕1.8×2.0／太腿2.1×2.6", "幅×奥行。部位別に細くする旧差分"],
        ["V2", "上腕2.9×3.0／太腿2.9×3.5", "胴・腰の入力はN0。筋肉差分として再検証"],
        ["V3", "腹6.3×4.6／太腿3.4×3.8", "肉付き差分。接触と合成後の限界が必要"],
    ], 13, 47)
    source_link(d, 1090, "原本と旧検査の範囲：numeric-audit.md（固定版）", BASE/"numeric-audit.md")

    y = start(d, "限界を決める具体例：太腿の重なり",
              "旧V3/X2の実頂点から、Y=12.5u断面を読む。左太腿X=[−3.15,+0.25]、"
              "右太腿X=[−0.25,+3.15]。共通範囲は0.5u。見た目の採否はまだ決めていない。")
    d.text(M, y+24, "断面のX範囲（同じY・Zの断面）", 18, True, ACCENT)
    scale, cx, top = 98, W/2, y+75
    for name, lo, hi, yy, col in [
        ("左太腿", -3.15, .25, top, (.66,.82,.87)),
        ("右太腿", -.25, 3.15, top+72, (.77,.85,.66)),
    ]:
        d.rect((cx+lo*scale, yy, cx+hi*scale, yy+52), col, LINE)
        label_x = cx + (.25 * scale + 10 if name == "右太腿" else lo * scale + 10)
        d.text(label_x, yy+14, name, 14, True)
        d.text(cx+lo*scale, yy+56, num(lo), 12)
        d.text(cx+hi*scale-36, yy+56, "+"+num(hi), 12)
    d.rect((cx-.25*scale, top-8, cx+.25*scale, top+128), None, (.76,.28,.22), 1.6)
    d.text(cx-70, top+154, "重なり 0.5u", 17, True, (.67,.22,.18))
    y = table(d, top+214, [160, 195, 195, CW-550], [
        ["旧案", "股中心間隔", "太腿最大幅", "左右間隔"],
        ["N0", "2.9u", "2.5u", "+0.4u"],
        ["V1", "2.9u", "2.1u", "+0.8u"],
        ["V2 / X1", "2.9u", "2.9u", "0u・接触"],
        ["V3 / X2", "2.9u", "3.4u", "−0.5u・重なり"],
    ], 14, 43)
    y = note(d, y+24, "個別の最大値だけでは、組合せの限界を決められない",
             "脚中心を固定して太腿だけを太くすると、内側面の間隔が減る。"
             "どこまで接触を許すか、どこを食い込みとして差し戻すかを決める。"
             "指定外の脚間隔を黙って広げ、別の形で合格させない。")
    d.wrap(M, y+24, "また、旧A2の骨格奥行とV群の量感は、最終的に同じ胸の外寸へ合成される。"
           "新しい身体定義では骨格入力・筋肉差分・肉付き差分を分け、"
           "合成後の外寸と接合条件を服・家具へ渡す。", CW, 14)
    source_link(d, 1090, "断面の根拠：旧V3の数値原本（固定版）", BASE/"models/V3.json")

    y = start(d, "最新標準候補2体：原本から読んだ寸法",
              "男性B-M2 v16、女性B-F2 v17を変更せず測定した。27＋29箱、2姿勢の112行をCSVに保存。"
              "以下は局所X×Y×Zの観測値。標準採用や全員の固定寸法を意味しない。")
    measures = [
        ("全高", "29.6u = 1.85m", "28.4u = 1.775m"),
        ("頭", "6 × 6 × 6", "5.8 × 5.8 × 5.8"),
        ("首", "2.3 × 0.8 × 2.3", "2.3 × 0.8 × 2.3"),
        ("胸郭", "7.2 × 3.8 × 3.6", "6.2 × 3.6 × 3.2"),
        ("胴", "5.3 × 3.2 × 2.2", "4.9 × 3.0 × 2.0"),
        ("腰", "5.5 × 1.5 × 2.4", "5.3 × 1.5 × 2.2"),
        ("胸パーツ各箱", "なし", "3.1 × 3.1 × 3.1"),
        ("上腕", "2.1 × 4.55 × 2.1", "2.0 × 4.3 × 2.0"),
        ("前腕", "2.0 × 4.25 × 1.9", "1.904762 × 4.0 × 1.809524"),
        ("掌", "1.25 × 2.0 × 1.9", "1.15 × 1.55 × 1.45"),
        ("4指それぞれ", "2.25 × 0.42 × 0.6", "2.15 × 0.38 × 0.55"),
        ("親指", "1.6 × 0.49 × 0.6", "1.5 × 0.45 × 0.55"),
        ("太腿", "2.75 × 6.808 × 2.8", "2.65 × 6.568 × 2.6"),
        ("すね", "2.3 × 6.292 × 2.5", "2.1 × 6.032 × 2.3"),
        ("足", "2.6 × 1.2 × 4.5", "2.4 × 1.1 × 4.2"),
    ]
    y = table(d, y+16, [160, 294, CW-454],
              [["部位", "男性B-M2 v16（u）", "女性B-F2 v17（u）"]]+measures, 13, 39)
    y = note(d, y+18, "箱長、測定高、関節間距離を分ける",
             "掌・指はX＝長さ、Y＝幅、Z＝厚み。上腕箱は肩側の0.3u重なりを含む。"
             "腰箱下端は男性14.3／女性13.7uだが、正式な股下や座高へ自動変換しない。")
    source_link(d, 1036, "男性の形状比較：v16 PDF 2頁・4頁（上段が男性）", BASE/"roughs/b-m2-b-f2/v16/review.pdf")
    source_link(d, 1072, "女性の形状比較：v17 PDF 2～5頁", BASE/"roughs/b-m2-b-f2/v17/review.pdf")

    y = start(d, "年齢差：ある資料と、必要な代表",
              "成人15案は全年齢見本ではない。学校区分だけで寸法境界を決めず、"
              "本編に必要な年齢層と、身体形状の独立代表を分けて判断する。")
    y = table(d, y+18, [100, 250, CW-350], [
        ["対象", "現在の証拠", "次の判断・比較"],
        ["小学生", "必要比較の記載／代表未制作", "頭身・胴脚・肩腰・手足を成人の縮小以外で作る"],
        ["高校生", "必要比較の記載／代表未制作", "小学生・成人との比率のつながりを確認"],
        ["成人", "旧15案と最新標準候補2体", "標準採否と年齢区分内の許容範囲"],
        ["高齢者", "比較方針のみ／代表未制作", "一律の小柄・猫背にせず、体格と姿勢を区別"],
        ["中学生", "独立代表の要否未決", "小学生→高校生の補間と本編の必要性で判断"],
        ["乳幼児", "本編対象と独立代表が未決", "必要なら乳児・歩行幼児の支持と比率を別に検討"],
    ], 13.5, 52)
    d.text(M, y+28, "各年齢で「成長」と「個人差」を別の欄にする", 18, True, ACCENT)
    y = table(d, y+69, [130, 315, CW-445], [
        ["寸法群", "成長として比較", "同年齢の個人差"],
        ["全高と頭", "頭身・頭幅高奥行・全高", "低め／基準／高めと比率の許容幅"],
        ["胴と四肢", "肩腰・胴脚・上腕前腕・太腿すね", "同身長で脚長／胴長、独立した骨格幅"],
        ["量感と手足", "年齢別の比率と扱える範囲", "筋肉・肉付き・掌足の許容差"],
        ["静的基準", "目線・座高・支持と手位置", "同じ測定姿勢で値を比較"],
    ], 13.2, 47)
    d.wrap(M, y+22, "この段階で追加モデル数や年齢別のcm範囲は確定していない。"
           "対象・比率・許容範囲を定義し、必要な代表と未確認の境界だけを作る。", CW, 14)
    source_link(d, 1090, "年齢代表未制作の根拠：成人15案設計書（固定版）", BASE/"design.md")

    y = start(d, "寸法の引渡しとUV：未設定を明示する",
              "静的な目線・座高・手の位置は01-01で定める。原本にあるoriginを"
              "01-02の採用回転軸と呼ばず、目線を描き込みやカメラ設定と同一視しない。")
    y = table(d, y+16, [178, 304, CW-482], [
        ["項目", "観測・定義の状態", "完成までに必要"],
        ["床と全高", "両足裏Y=0、頭頂まで29.6／28.4u", "測定姿勢IDと原本版を明示"],
        ["T／腕下ろし", "openはT。relaxed_downは腕が約10度外開き", "正式測定直立の採否"],
        ["目線", "最新2体の正式点なし：null", "空顔枠に幾何上の測定点を置く"],
        ["座高", "最新2体の支持基準なし：null", "静的上体方向・支持面と頭頂差"],
        ["腰高と股下", "腰箱境界は実測。正式な項目定義は未採用", "上端・中心・下端と股下点を区別"],
        ["手と全外寸", "掌の回転後中心・全身外接範囲を抽出", "採用する掌面・代表指先・姿勢"],
    ], 13.3, 50)
    y = note(d, y+20, "静的座高が未設定の間は、01-01条件5は未達",
             "測定基準と値を01-01内で決める。01-02へ渡すのは動作中の接触や関節の確認。"
             "旧の膝～足裏長や、床からの座位目線高を座高へ代用しない。")
    d.text(M, y+25, "UVの現状と、サイズ差で必要な確認", 18, True, ACCENT)
    y = d.wrap(M, y+63, "現在2体の336面は整数・画像内・非重複・最小1px余白。顔正面は空の8×8。"
               "箱の小数寸法を整数へ丸めない。48×96pxは現在の結果で、全体格への強制上限ではない。", CW, 14)
    d.wrap(M, y+14, "新しい体格では実寸・割当px・密度・面ID・有効マスクを更新し、"
           "UV割当の切替境界を診断する。現在2体の数値確認から、将来のサイズ差や"
           "Minecraftの縮小フィルターまで合格したとは言わない。", CW, 14)
    source_link(d, 1090, "引き継ぐUV規則：v14共通UVルール（固定版）", BASE/"roughs/b-m2-b-f2/v14/common-uv-rules.md")

    y = start(d, "次に必要な比較と、完成までの判断",
              "全組合せを作る必要はない。どの不足と制約を検証するかを先に対応付け、"
              "必要な代表、単独差、組合せ端と補間境界に絞る。")
    y = table(d, y+16, [182, 340, CW-522], [
        ["ケース群", "何を確認するか", "前提"],
        ["標準と測定", "B-M2 v16／B-F2 v17、直立、目線、座高、手の点", "原本・測定方法の採否"],
        ["年齢代表", "小学生・高校生・高齢者。追加年齢は必要条件で判断", "対象年齢と基準比率"],
        ["単独差", "身長・肩腰・胸郭・胴脚・筋肉・肉付きの未確認側", "軸・固定部位・両端"],
        ["高身長＋細身", "接合の細さ、手足比率、小さいUV面", "単独軸と許容領域"],
        ["低身長＋がっしり", "腕胴・腰太腿の納まり。骨格／筋肉／肉付きの内訳", "がっしりの入力を明記"],
        ["骨格＋量感の端", "旧X群の意図を最新原本で確認、接触限界", "条件付き上限"],
        ["補間・UV境界", "代表間、px丸め、予約枠、接合の最小幅", "生成式と版管理"],
    ], 13.2, 51)
    y = note(d, y+22, "合格条件",
             "無地で差が読める／指定外の寸法が変わらない／隙間・目立つ食い込み・浮きがない／"
             "UVが壊れない。同縮尺・床・光の正面・真横・背面・斜めとプレイ距離を残す。")
    y = d.wrap(M, y+24, "採否は対象ID・原本版・部位・適用範囲・PDF頁・判定者・理由とともに記録。"
               "標準原本、年齢代表、寸法表、上下限と組合せ規則、比較PDF、編集原本、"
               "採否と入口が揃ってから01-01完了を判定する。", CW, 14)
    d.wrap(M, y+16, "今回の確認：旧15案の30原本、現在2体の4無地原本、寸法・UVの数値、"
           "既存画像の参照。今回の未実施：新モデル、形の採用、関節動作、Blockbench GUI、MOD実機。", CW, 13.8)
    d.text(M, 1090, "詳細：completion/README.md・acceptance-checklist.csv・decision-register.md", 11.8, True, ACCENT)

    assert len(d.pages) == 10
    for i, ops in enumerate(d.pages, 1):
        ops.append({"kind":"line", "start":(M,1140), "end":(W-M,1140), "color":LINE, "width":.7})
        footer = f"LifeRP 01-01 / {EDITION} / inventory, not adoption / {i:02d} / 10"
        ops.append({"kind":"text", "x":M, "y":1154, "text":footer,
                    "size":10, "font":"regular", "color":SECOND})
        d.texts.append(footer)
    return d


def publish(layout, proof):
    proof.mkdir(parents=True, exist_ok=True)
    doc = fitz.open()
    images = []
    with tempfile.TemporaryDirectory() as td:
        fonts = {}
        for name, path in [("regular", style.REGULAR), ("bold", style.BOLD)]:
            face = TTFont(path, fontNumber=0)
            sub = subset.Subsetter(options=subset.Options(retain_gids=True))
            sub.populate(text="\n".join(layout.texts))
            sub.subset(face)
            target = Path(td)/(name+".otf")
            face.save(target)
            face.close()
            fonts[name] = target
        for i, ops in enumerate(layout.pages, 1):
            page = doc.new_page(width=W, height=H)
            for name, path in fonts.items():
                page.insert_font(fontname="CJK"+name, fontfile=str(path))
            for op in ops:
                kind = op["kind"]
                if kind == "rect":
                    page.draw_rect(fitz.Rect(op["box"]), color=op["stroke"],
                                   fill=op["fill"], width=op["width"])
                elif kind == "line":
                    page.draw_line(op["start"], op["end"], color=op["color"], width=op["width"])
                elif kind == "text":
                    page.insert_text((op["x"], op["y"]+op["size"]*.92), op["text"],
                                     fontname="CJK"+op["font"], fontsize=op["size"], color=op["color"])
                elif kind == "image":
                    path = Path(op["path"])
                    page.insert_image(fitz.Rect(op["box"]), filename=str(path), keep_proportion=True)
                    images.append({"page":i, "source_path":str(path.relative_to(REPO)), "sha256":sha(path)})
        for page, ops in zip(doc, layout.pages):
            for op in ops:
                if op["kind"] == "link":
                    page.insert_link({"kind":fitz.LINK_URI, "from":fitz.Rect(op["box"]), "uri":op["uri"]})
        doc.set_metadata({"title":"LifeRP 01-01 完成条件と成人15案の棚卸し",
                          "author":"LifeRP design", "subject":EDITION+" / 7 completion gates and legacy inventory"})
        doc.set_toc([[1, t, i+1] for i,t in enumerate(layout.titles)])
        output = HERE/"review.pdf"
        doc.save(output, garbage=4, deflate=True, use_objstms=1)
        doc.close()
    bounds_failures, coverage = [], []
    with fitz.open(output) as doc:
        for i, page in enumerate(doc, 1):
            filename = proof/f"page-{i:02d}.png"
            page.get_pixmap(matrix=fitz.Matrix(1.25,1.25), alpha=False).save(filename)
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    for span in line["spans"]:
                        rect = fitz.Rect(span["bbox"])
                        if not (0 <= rect.x0 and 0 <= rect.y0 and rect.x1 <= W and rect.y1 <= H):
                            bounds_failures.append({"page":i, "text":span["text"], "bbox":list(rect)})
            coverage.append({"page":i, "title":layout.titles[i-1],
                             "images":len(page.get_images()), "text_chars":len(page.get_text()),
                             "render_sha256":sha(filename)})
    assert not bounds_failures, bounds_failures
    for start_page in (1,5,9):
        sheet = Image.new("RGB",(1000,1414),"#cbd5dc")
        for j in range(min(4, 11-start_page)):
            im = Image.open(proof/f"page-{start_page+j:02d}.png").convert("RGB")
            im.thumbnail((500,707),Image.Resampling.LANCZOS)
            sheet.paste(im,((j%2)*500,(j//2)*707))
        sheet.save(proof/f"contact-{start_page:02d}.png")
    result = {"edition":EDITION, "source_commit":SOURCE, "pages":10,
              "page_format":"A3 portrait", "pdf_sha256":sha(output),
              "size_bytes":output.stat().st_size, "text_bounds_failures":bounds_failures,
              "all_pages_rendered":True, "visual_review":"pending",
              "images_reused_without_changes":images, "page_coverage":coverage,
              "new_body_models":0, "first_review_pages":[1,2]}
    (HERE/"proof/pdf-generation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({"pages":10,"size_bytes":result["size_bytes"],"pdf_sha256":result["pdf_sha256"]}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--proof-dir", required=True, type=Path)
    args = parser.parse_args()
    publish(build(), args.proof_dir)
