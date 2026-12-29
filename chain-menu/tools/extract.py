#!/usr/bin/env python3
"""公式資料（HTML/PDF）から栄養成分の行を読み取る。
使い方: python3 extract.py <資料を置いたフォルダ> <出力.json>
資料のファイル名は data/sources.json の "file"。読み取りの決まりは資料の形ごとに違うので、下に1つずつ書く。
必要なもの: pdfplumber, beautifulsoup4
"""
import json, re, sys, unicodedata
from pathlib import Path

NUM = re.compile(r"^\d+(\.\d+)?$")
DASH = {"-", "－", "—", "―", "ー", "‐"}
JP = re.compile(r"[ぁ-んァ-ヶ一-龠]")

def clean(s):
    s = unicodedata.normalize("NFKC", s or "").replace("\n", "")
    return re.sub(r"\s+", " ", s).replace("®", "").replace("™", "").strip()

def num(s):
    """数値なら float、「-」は None、それ以外は False。"""
    t = unicodedata.normalize("NFKC", s or "").replace(",", "").replace("\n", "")
    t = re.sub(r"(kcal|g)$", "", t.replace(" ", ""))
    if NUM.match(t):
        return float(t)
    return None if t in DASH else False

def item(cat, name, v, order):
    d = dict(zip(order.split(), v))
    return {"cat": cat, "name": name, **{k: d.get(k) for k in "kcal p f c salt sugar fiber".split()}}

def number_run(cells, k):
    """左から見て、数値（か「-」）が k 個続く最初の位置。"""
    vals = [num(c) for c in cells]
    for i in range(len(cells) - k + 1):
        run = vals[i:i + k]
        if all(x is not False for x in run) and any(x is not None for x in run):
            return i, run
    return None, None

def tables(path, pages=None):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        for n, page in enumerate(pdf.pages):
            if pages and n not in pages:
                continue
            for t in page.extract_tables():
                yield t

# ---------- PDF ----------
def pdf_simple(path, order, namecol=None, pages=None, header_cat=False, cat_mark=None):
    """名前の列の右に数値が並ぶ表。"""
    out, cat = [], ""
    k = len(order.split())
    for t in tables(path, pages):
        for r in t:
            cells = [clean(c) for c in r]
            filled = [c for c in cells if c]
            if not filled:
                continue
            i, run = number_run(cells, k)
            if i is None:
                if header_cat and re.search(r"kcal|エネルギー", " ".join(filled)) and cells[0]:
                    cat = cells[0]
                elif len(filled) == 1 and JP.search(filled[0]) and len(filled[0]) < 30 and (not cat_mark or re.match(cat_mark, filled[0])):
                    cat = filled[0]
                continue
            names = [c for c in cells[:i] if c and num(c) is False]
            if not names:
                continue
            name = cells[namecol] if namecol is not None else names[-1]
            if name and JP.search(name):
                out.append(item(cat.strip("◆★●【】■ "), name, run, order))
    return out

def pdf_sized(path, order, cols, pages=None, fmt="{name}({size})"):
    """カテゴリ・料理名・サイズの列があり、同じ料理の欄がまとめて結合されている表。
    cols = (分類の列一覧, 名前の列一覧, サイズの列)"""
    out = []
    k = len(order.split())
    ccols, ncols, scol = cols
    for t in tables(path, pages):
        rows = []
        for r in t:
            cells = [clean(c) for c in r]
            vals = [num(c) for c in cells[scol + 1:scol + 1 + k]]
            ok = len(vals) == k and all(x is not False for x in vals) and any(x is not None for x in vals)
            rows.append((cells, vals if ok else None))
        # 結合セル: 文字は結合範囲の先頭行にある。空欄は上から引き継ぐ。
        cat = name = ""
        for cells, vals in rows:
            if vals is None:
                continue
            c = "".join(cells[i] for i in ccols if cells[i])
            n = "".join(cells[i] for i in ncols if cells[i])
            if c:
                cat = c
            if n:
                name = re.sub(r"※.*", "", n).strip()
            size = cells[scol]
            if name and JP.search(name):
                out.append(item(cat, fmt.format(name=name, size=size) if size else name, vals, order))
    return out

def donkey(path):
    out, cat = [], ""
    order = "kcal p f c salt"
    for t in tables(path):
        size = ""
        for r in t:
            cells = [clean(c) for c in r]
            i, run = number_run(cells, 5)
            if i is None:
                f = [c for c in cells if c]
                if len(f) == 1 and f[0].startswith(("★", "●", "■")):
                    cat = f[0].strip("★●■ ")
                continue
            sized = len(cells) == 7 and i == 2
            if sized and cells[0]:
                size = cells[0]
            name = cells[i - 1]
            if name in ("中", "小") and out:  # 直前の「〇〇 大」の続き
                name = re.sub(r" [大中小]$", "", out[-1]["name"]) + " " + name
            if name and JP.search(name):
                out.append(item(cat, f"{name}({size})" if sized and size else name, run, order))
    return out

def freshness(path):
    """pdfplumber では欄がずれるため、pdftotext -layout の文字の並びを読む。"""
    import subprocess
    text = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, check=True).stdout
    out, cat = [], ""
    for line in text.splitlines():
        line = clean(re.sub(r" {2,}", "  ", line))
        m = re.match(r"^\s*【(.+?)】", line)
        if m:
            cat = m[1]
            continue
        m = re.match(r"^(.*?\S) ((?:[\d,]+(?:\.\d+)?)(?: [\d.]+){5,6})$", line)
        if m and JP.search(m[1]) and JP.search(cat):
            v = [num(x) for x in m[2].split()]
            out.append(item(cat, m[1].strip(), v, "kcal p f c sugar fiber salt" if len(v) == 7 else "kcal p f c fiber salt"))
    return out

def hamakatsu(path):
    """表として読める分に加え、罫線がなく読み落とす行（ご飯・汁・調味料）を文字の並びから拾う。"""
    import subprocess
    rows = pdf_simple(path, "kcal salt p f c", namecol=2)
    have = {r["name"].replace(" ", "") for r in rows}
    text = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, check=True).stdout
    for line in text.splitlines():
        parts = [clean(x) for x in re.split(r" {2,}", re.sub(r"[●△]", " ", line).strip())]
        i, run = number_run(parts, 5)
        if i and i + 5 == len(parts) and JP.search(parts[i - 1]) and len(parts[i - 1]) > 1 and parts[i - 1].replace(" ", "") not in have:
            have.add(parts[i - 1].replace(" ", ""))
            rows.append(item("", parts[i - 1], run, "kcal salt p f c"))
    return rows

def mos(path):
    """列が固定。食塩は右端。多くのページは食物繊維が右から2番目。"""
    out, cat = [], ""
    for t in tables(path):
        for r in t:
            cells = [clean(c) for c in r]
            m = re.match(r"^【(.+?)】", cells[0])
            if m:
                cat = m[1]
                continue
            if len(cells) < 8 or not JP.search(cells[0]):
                continue
            v = [num(x) for x in cells[2:6]] + [num(cells[-1]), num(cells[-2]) if len(cells) > 8 else None]
            if all(x is not False for x in v) and v[0] is not None:
                out.append(item(cat, cells[0], v, "kcal p f c salt fiber"))
    return out

# ---------- HTML ----------
def soup(path):
    from bs4 import BeautifulSoup
    return BeautifulSoup(Path(path).read_bytes(), "html.parser")

def cells_of(tr):
    return [clean(c.get_text(" ", strip=True)) for c in tr.find_all(["th", "td"])]

def mcdonalds(path):
    out = []
    for t in soup(path).find_all("table"):
        for tr in t.find_all("tr"):
            c = cells_of(tr)
            if len(c) == 9 and num(c[1]) is not False:
                v = [num(c[i]) for i in (1, 2, 3, 5, 7)]
                if all(x is not False for x in v):
                    out.append(item("", c[0], v, "kcal p f c salt"))
    return out

def plenus(path):
    """ほっともっと・やよい軒。同じ料理はごはんの量ごとに行があるので、並盛（普通盛）の行を使う。"""
    out = []
    for t in soup(path).find_all("table"):
        rows = t.find_all("tr")
        if not rows or "熱量" not in "".join(cells_of(rows[0])):
            continue
        h = t.find_previous(["h2", "h3", "h4", "h5"])
        cat = clean(h.get_text(" ", strip=True)) if h else ""
        groups = []
        for tr in rows[1:]:
            c = cells_of(tr)
            if len(c) >= 11:       # 料理名 + ごはんの量
                groups.append((c[0], [(c[1], c[2:])]))
            elif len(c) == 10 and num(c[1]) is not False and num(c[0]) is False and groups and re.search("ごはん|白米|もち|盛", c[0]):
                groups[-1][1].append((c[0], c[1:]))
            elif len(c) == 10:     # 量の区別がない料理
                groups.append((c[0], [("", c[1:])]))
        for name, variants in groups:
            pick = next((v for s, v in variants if re.fullmatch(r"(ごはん)?(並盛|普通盛)|白米|ごはん普通盛", s)), variants[0][1])
            v = [num(x) for x in pick[:7]]
            if all(x is not False for x in v):
                out.append(item(cat, name, v, "kcal p f c sugar fiber salt"))
    return out

def ringerhut(path):
    out = []
    for t in soup(path).find_all("table"):
        h = t.find_previous(["h2", "h3", "h4", "h5"])
        cat = clean(h.get_text(" ", strip=True)) if h else ""
        for tr in t.find_all("tr"):
            c = cells_of(tr)
            if len(c) > 6:
                v = [num(x) for x in c[1:6]]
                if all(x is not False for x in v):
                    out.append(item(cat, c[0], v, "kcal salt p f c"))
    return out

def ootoya(path):
    out = []
    tabs = ["定食", "サイド", "麺セット", "キッズ・デザート", "弁当"]  # ページのタブの順
    for n, t in enumerate(soup(path).find_all("table")):
        cat = tabs[n] if n < len(tabs) else ""
        for tr in t.find_all("tr"):
            c = cells_of(tr)
            if len(c) == 7:
                v = [num(x) for x in c[1:7]]
                if all(x is not False and x is not None for x in v):
                    d = item(cat, c[0], v, "kcal p f sugar fiber salt")
                    d["c"] = round(d["sugar"] + d["fiber"], 1)
                    out.append(d)
    return out

def hidakaya(path):
    out = []
    for tr in soup(path).find_all("tr"):
        c = cells_of(tr)
        if len(c) == 2:
            m = re.match(r"^(.*?)\s*([\d,.]+)\s*\(kcal\)\s*[,、]\s*([\d.]+)\s*\(g\)$", c[1])
            if m:
                cat = re.sub(r"\s*\((.*)\)", r"(\1)", c[0])
                out.append(item(cat, m[1], [num(m[2]), num(m[3])], "kcal salt"))
    return out

PARSERS = {
    "mcdonalds": mcdonalds, "plenus": plenus, "ringerhut": ringerhut, "ootoya": ootoya, "hidakaya": hidakaya, "donkey": donkey,
    "hanamaru": lambda p: pdf_sized(p, "kcal p f c salt", ([0], [1], 2)),
    "freshness": freshness,
    "kamakura": lambda p: pdf_simple(p, "kcal p f c salt", namecol=0),
    "coco": lambda p: pdf_simple(p, "kcal p f c salt", namecol=0, header_cat=True),
    "dennys": lambda p: pdf_simple(p, "kcal p f c fiber sugar salt", cat_mark=r"◆"),
    "royalhost": lambda p: pdf_simple(p, "kcal p f c salt", namecol=0, header_cat=True),
    "yoshinoya": lambda p: pdf_sized(p, "kcal p f c salt", ([1], [2, 3], 4), pages={3, 4, 5}, fmt="{name} {size}"),
    "sukiya": lambda p: pdf_sized(p, "kcal p f c salt", ([], [1], 2)),  # 分類は縦書きで読めないので使わない
    "hamakatsu": hamakatsu, "mos": mos,
    "matsuya": lambda p: pdf_simple(p, "kcal p f c salt", namecol=1),
    "nakau": lambda p: pdf_sized(p, "kcal p f c salt", ([], [1], 2)),
}

if __name__ == "__main__":
    src_dir, out_path = Path(sys.argv[1]), Path(sys.argv[2])
    sources = json.loads((Path(__file__).parent.parent / "data/sources.json").read_text(encoding="utf-8"))
    result = {}
    for s in sources:
        if not s.get("parser"):
            continue
        f = src_dir / s["file"]
        if not f.exists():
            print("skip", s["store"])
            continue
        rows = PARSERS[s["parser"]](f)
        seen, uniq = set(), []
        for r in rows:
            r["name"] = re.sub(r"\*(ポークソース|ライス量|「芳醇).*", "", r["name"]).strip()
            key = (r["name"], r["kcal"], r["p"], r["f"], r["salt"])  # 同じ料理が複数の表に載る場合は1つにする
            if r["name"] and r["kcal"] is not None and key not in seen:
                seen.add(key)
                uniq.append(r)
        rows = uniq
        result[s["store"]] = rows
        print(s["store"], len(rows))
    out_path.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
