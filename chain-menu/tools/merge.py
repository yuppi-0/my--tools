#!/usr/bin/env python3
"""extract.py の結果で data/db.json の行を置き換える。使い方: python3 merge.py <抽出.json>
読み取れた店は、その店の行をすべて公式資料の内容に入れ替える（終売した料理は外れる）。"""
import json, re, sys, unicodedata
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"
db = json.loads((DATA / "db.json").read_text(encoding="utf-8"))
sources = {s["store"]: s for s in json.loads((DATA / "sources.json").read_text(encoding="utf-8"))}
new = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))

def key(n):
    return re.sub(r"[\s()（）・~〜\[\]【】「」\"”“®]", "", unicodedata.normalize("NFKC", n)).lower()

def cat_id(name):
    if name not in db["cats"]:
        db["cats"].append(name)
    return db["cats"].index(name)

for store, rows in new.items():
    old_rows = [r for r in db["rows"] if r[0] == db["stores"].index(store)] if store in db["stores"] else []
    if store not in db["stores"]:
        db["stores"].append(store)
    si = db["stores"].index(store)
    if old_rows and len(rows) < len(old_rows) * 0.5:
        print(f"!! {store}: {len(old_rows)}件 -> {len(rows)}件。読み取り失敗の疑いがあるので置き換えない")
        continue
    s = sources[store]
    db["src"].append({"t": s["title"], "u": s["url"], "d": s["date"], "v": s["checked"]})
    src = len(db["src"]) - 1
    old_cat = {key(r[2]): db["cats"][r[1]] for r in old_rows}
    same = changed = added = 0
    old_vals = {key(r[2]): (r[3], r[7]) for r in old_rows}
    out = []
    for x in rows:
        k = key(x["name"])
        if k not in old_vals:
            added += 1
        elif old_vals[k] == (x["kcal"], x["salt"]):
            same += 1
        else:
            changed += 1
        cat = old_cat.get(k) or x["cat"] or "未分類"
        num = lambda v: int(v) if v is not None and v == int(v) else v
        out.append([si, cat_id(cat), x["name"], *[num(x[n]) for n in ("kcal", "p", "f", "c", "salt")], src, num(x["sugar"]), num(x["fiber"])])
    gone = len(set(old_vals) - {key(x["name"]) for x in rows})
    print(f"{store}: {len(old_rows)} -> {len(out)}件（同じ {same}・値が変化 {changed}・追加 {added}・掲載なし {gone}）")
    db["rows"] = [r for r in db["rows"] if r[0] != si] + out
    chain = next((c for c in db["chains"] if c["n"] == store), None)
    if chain is None:
        chain = {"n": store, "d": "", "note": ""}
        db["chains"].append(chain)
    chain.update(c=len(out), k="公式", note=s.get("note", chain.get("note", "")))

# 使われなくなった分類と出典を詰める
used_c = sorted({r[1] for r in db["rows"]})
used_s = sorted({r[8] for r in db["rows"]})
cm, sm = {o: n for n, o in enumerate(used_c)}, {o: n for n, o in enumerate(used_s)}
for r in db["rows"]:
    r[1], r[8] = cm[r[1]], sm[r[8]]
db["cats"] = [db["cats"][i] for i in used_c]
db["src"] = [db["src"][i] for i in used_s]
db["rows"].sort(key=lambda r: r[0])  # 店の順（店の中は資料の順のまま）
db["updated"] = "公式資料の確認日は " + max(s["checked"] for s in sources.values()) + "。出典ごとの日付は「店舗と出典」にあります。"

J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
body = [f'"updated":{J(db["updated"])}'] + [f'"{k}":[\n' + ",\n".join(J(x) for x in db[k]) + "\n]" for k in ["stores", "cats", "src", "chains", "rows"]]
(DATA / "db.json").write_text("{\n" + ",\n".join(body) + "\n}\n", encoding="utf-8")
print("合計", len(db["rows"]))
