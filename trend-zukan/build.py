"""トレンド図鑑を作り直す。data/*.json を読み、index.html と README.md を書き出す。
使い方：python3 trend-zukan/build.py（どこから実行してもよい）"""
import json, pathlib, datetime

HERE = pathlib.Path(__file__).parent
FW_NAME = {'news': '毎朝の新着', 'kotoba': '今年の言葉', 'hit': '今年売れたもの',
           'yosoku': '来年来そうなもの', 'gijutsu': 'これからの技術'}
KEYS = ['id', 'fw', 'date', 'ic', 'name', 'one', 'what', 'why', 'q']

items = []
for f in sorted((HERE / 'data').glob('*.json')):
    for d in json.loads(f.read_text(encoding='utf-8')):
        miss = [k for k in KEYS if not d.get(k)]
        assert not miss, f'{f.name} {d.get("id")}: {miss} がない'
        assert d['fw'] in FW_NAME, f'{d["id"]}: 分類 {d["fw"]} が不明'
        items.append(d)
ids = [d['id'] for d in items]
assert len(ids) == len(set(ids)), 'id が重複している'

latest = max(d['date'] for d in items)
y, m, dd = latest.split('-')
html = (HERE / 'template.html').read_text(encoding='utf-8')
html = html.replace('/*ITEMS*/[]', json.dumps(items, ensure_ascii=False))
html = html.replace('/*UPDATED*/', f'{y}年{int(m)}月{int(dd)}日')
(HERE / 'index.html').write_text(html, encoding='utf-8')

# スマホのGitHubアプリでそのまま読めるように、最新日の分をMarkdownにも出す
today = [d for d in items if d['date'] == latest]
lines = [f'# トレンド図鑑', '', f'最終更新：{latest}（{len(items)}件）', '',
         'くわしくは `index.html` を開く。', '', f'## {latest} の新着', '']
for d in today:
    lines += [f'### {d["ic"]} {d["name"]}', f'*{FW_NAME[d["fw"]]}*　{d["one"]}', '',
              f'- **ざっくり**：{d["what"]}', f'- **なぜ話題？**：{d["why"]}', f'- **問い**：{d["q"]}', '']
(HERE / 'README.md').write_text('\n'.join(lines), encoding='utf-8')
print(f'OK {len(items)}件 最新 {latest}（{len(today)}件）')
