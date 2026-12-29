#!/usr/bin/env python3
"""data/db.json と template.html から index.html を作る。使い方: python3 build.py"""
import json, re, statistics, sys
from pathlib import Path

HERE = Path(__file__).parent
db = json.loads((HERE / "data/db.json").read_text(encoding="utf-8"))

# 全店共通の「種類」。上から順に判定し、最初に当たったものにする。
TYPES = ["ごはん・丼・カレー", "定食・弁当・セット", "麺類", "パン・バーガー", "パスタ・ピザ・グラタン",
         "肉・魚・揚げ物", "サラダ・副菜・スープ", "デザート", "ドリンク", "アルコール", "調味料・トッピング"]
MEAL, DISH, NOODLE, BREAD, PASTA, MAIN, SIDE, SWEET, DRINK, ALC, ADD = range(11)

def rx(p): return re.compile(p)
ALC_RE = rx(r"ビール|ワイン|サワー|ハイボール|日本酒|焼酎|ウイスキー|カクテル|獺祭|一番搾り|スーパードライ|ラガー|生中|梅酒|モルツ|ザドラフト|紹興酒|黒霧島|鍛高譚|ジムビーム|翠ジン|ホッピー|マッコリ|角瓶|冷酒|熱燗|ハイ\b")
DRINK_RE = rx(r"コーヒー|珈琲|ラテ|カフェ|ティー|紅茶|緑茶|烏龍|ウーロン|ジュース|コーラ|ソーダ|ミルク$|牛乳|シェイク|スムージー|フロート|ドリンク|メロンソーダ|ジンジャーエール|ココア|エスプレッソ|カルピス|Qoo|ファンタ|スプライト|爽健美茶|麦茶|ミニッツメイド|ノンアル|オールフリー")
ADD_RE = rx(r"ドレッシング|ソース$|ソース\(|タレ$|たれ$|醤油|しょうゆ|マヨネーズ|ケチャップ|マスタード|シロップ|ガムシロ|コーヒーフレッシュ|ポーション|紅生姜|福神漬|七味|わさび|ジャム|バター$|はちみつ|メープル|ふりかけ|砂糖|シュガー")

def kind(cat, name, kcal):
    if "ドリンクバー(シュガー" in cat or cat in ("調味料", "調味料・トッピング", "コンディメント", "追加増量ソース等", "ソース・選べるメニュー") : return ADD
    if cat == "アルコール" or (ALC_RE.search(name) and not rx(r"定食|丼|ソース|煮|カレー|漬|蒸し|ゼリー|ケーキ|バーガー|ジュレ|風味").search(name)):
        if "ノンアル" in name or "オールフリー" in name: return DRINK
        return ALC
    if re.search(r"ドリンク(?!セット)|マックカフェ|ソフトドリンク", cat) or (DRINK_RE.search(name) and not rx(r"セット|バーガー|パン|サンド|ケーキ|ゼリー|プリン|アイス|パフェ|定食").search(name)): return DRINK
    if re.search(r"トッピング(?!カレー)", cat) or name.startswith("トッピング") or "追加トッピング" in name: return ADD
    if ADD_RE.search(name) and (kcal is None or kcal < 200) and not rx(r"定食|丼|カレー|ライス|パン|肉|焼|弁当|ハンバーグ|チキン|サラダ|麺|そば|うどん").search(name): return ADD
    if "グラコロ" in name and "バーガー" not in name: name = "グラコロバーガー"
    if re.search(r"デザート|パンケーキ", cat) and not re.search(r"ランチ|うどん", name) or rx(r"パフェ|アイス|ジェラート|ケーキ|プリン|ゼリー|ソフトクリーム|サンデー|マックフルーリー|パンケーキ|ぜんざい|大福|団子|杏仁").search(name): return SWEET
    if rx(r"定食|弁当|膳|御膳|プレート").search(name) or re.search(r"定食|弁当|御膳|セット|朝食|朝定食|日替わり", cat) and not re.search(r"キッズ|デザート", cat):
        if "単品" in name: return MAIN
        return DISH
    if rx(r"ラーメン|らーめん|うどん|そば(?!ろ)|ちゃんぽん|皿うどん|つけ麺|冷麺|担々|担担|まぜそば|焼そば|焼きそば|フォー\b").search(name) or re.search(r"うどん|麺類|ラーメン|ちゃんぽん|麺\(", cat): return NOODLE
    if rx(r"パスタ|スパゲ|ピザ|ピッツァ|ドリア|グラタン|ペペロン|カルボナーラ|ボロネーゼ|ペンネ|ニョッキ|リゾット|ラザニア").search(name) or cat in ("パスタ", "ピザ", "グランドメニュー", "お子様パスタ", "リンガーパスタ", "ハーフ＆ハーフセット"): return PASTA
    if rx(r"バーガー|グラコロ|マック(?!シェイク|フルーリー|フロート|フライ|ポテト|ナゲット|カフェ|ウィング)|サンド(?!イッチ伯)|トースト|マフィン|ホットドッグ|ドッグ\b|ツイスター|ロール|パン$|ブレッド|コッペ|バンズ|ベーグル|フォカッチャ|グリドル|マックグリドル").search(name) or cat in ("バーガー", "ハンバーガー", "バーガー・ツイスター", "サンドイッチ", "パン", "モグベジコッペ", "バンズ"): return BREAD
    if rx(r"丼|重$|カレー|チャーハン|炒飯|オムライス|ライス|ごはん|ご飯|おむすび|おにぎり|寿司|雑炊|ピラフ|ビビンバ").search(name) or re.search(r"丼|カレー|ご飯物|おむすび|牛丼", cat): return MEAL
    if rx(r"ステーキ|ハンバーグ|ケンタッキー|グリルチキン").search(name) and "サラダ" not in name: return MAIN
    if rx(r"サラダ|スープ|みそ汁|味噌汁|豚汁|とん汁|お新香|漬物|冷奴|ひややっこ|キムチ|枝豆|コーン|ポテト|フライドポテト|小鉢|ナムル|おひたし|お浸し|納豆|温泉卵|温玉|生卵").search(name) or re.search(r"サラダ|スープ|サイド|副菜|副食|前菜", cat): return SIDE
    return MAIN

# 数値の確認が要る行。アルコールは、4-9-4の式に合わないのが正常なので対象外。
def suspicious(r, t):
    kcal, p, f, c = r[3:7]
    if t == ALC or None in (kcal, p, f, c): return 0
    est = 4 * p + 9 * f + 4 * c
    return 1 if abs(est - kcal) > max(40, 0.25 * max(kcal, est)) else 0

rows = []
for r in db["rows"]:
    cat = db["cats"][r[1]]
    t = kind(cat, r[2], r[3])
    if cat == "未分類":  # 資料から分類が読めない店は、種類を分類として出す
        if TYPES[t] not in db["cats"]:
            db["cats"].append(TYPES[t])
        r = [r[0], db["cats"].index(TYPES[t])] + r[2:]
    rows.append(r[:11] + [t, suspicious(r, t)])

out = {**db, "rows": rows, "types": TYPES}
payload = json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
html = (HERE / "template.html").read_text(encoding="utf-8").replace("__DATA__", payload)
(HERE / "index.html").write_text(html, encoding="utf-8")

if "-v" in sys.argv:
    import collections
    for i, n in enumerate(TYPES):
        s = [f"{x[2]}({db['cats'][x[1]]})" for x in rows if x[11] == i]
        print(n, len(s), "|", " / ".join(s[:: max(1, len(s) // 25)]))
    print("suspicious", sum(x[12] for x in rows))
print("rows", len(rows), "->", (HERE / "index.html").stat().st_size, "bytes")
