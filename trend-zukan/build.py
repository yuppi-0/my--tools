"""トレンド図鑑を作り直す。data/*.json を読み、index.html と README.md を書き出す。
使い方：python3 trend-zukan/build.py（どこから実行してもよい）"""
import json, pathlib, datetime

HERE = pathlib.Path(__file__).parent
FW_NAME = {'news': '毎朝の話題', 'tech': '技術', 'app': 'アプリ', 'kotoba': '言葉', 'hit': 'ヒット',
           'ent': 'エンタメ', 'life': '暮らし', 'yosoku': '次に来そう'}
KEYS = ['id', 'fw', 'date', 'ic', 'name', 'one', 'what', 'why']  # q（問い）は任意

items = []
years = json.loads((HERE / 'data' / 'years.json').read_text(encoding='utf-8'))
for f in sorted((HERE / 'data').glob('[0-9]*.json')):
    for d in json.loads(f.read_text(encoding='utf-8')):
        miss = [k for k in KEYS if not d.get(k)]
        assert not miss, f'{f.name} {d.get("id")}: {miss} がない'
        assert d['fw'] in FW_NAME, f'{d["id"]}: 分類 {d["fw"]} が不明'
        items.append(d)
LIM = {'name': 12, 'one': 14, 'what': 45, 'why': 45, 'q': 22}  # 最新日の新着(news)だけ字数を検査（過去分は直さない）
_nl = max((d['date'] for d in items if d['fw'] == 'news'), default='')
for d in items:
    if d['fw'] == 'news' and d['date'] == _nl:
        for k, n in LIM.items():
            assert len(d.get(k, '')) <= n, f'{d["id"]}: {k} が{len(d[k])}字（上限{n}）'
_cnt = {'w': 0, 'l': 0}
for d in items:
    if d['fw'] == 'news' and d['date'] == _nl:
        assert d.get('g') in _cnt, f'{d["id"]}: g は w（仕事・技術）か l（暮らし・文化）'
        _cnt[d['g']] += 1
        assert _cnt[d['g']] <= 3, f'{_nl}: g={d["g"]} が4件以上'
        same = [o['id'] for o in items if o is not d and o['name'] == d['name']]
        assert not same, f'{d["id"]}: name「{d["name"]}」が {same} と重複'
ids = [d['id'] for d in items]
assert len(ids) == len(set(ids)), 'id が重複している'

latest = max(d['date'] for d in items)
y, m, dd = latest.split('-')
html = (HERE / 'template.html').read_text(encoding='utf-8')
html = html.replace('/*ITEMS*/[]', json.dumps(items, ensure_ascii=False))
html = html.replace('/*YEARS*/[]', json.dumps(years, ensure_ascii=False))
html = html.replace('/*UPDATED*/', f'{y}年{int(m)}月{int(dd)}日')
(HERE / 'index.html').write_text(html, encoding='utf-8')

# スマホのGitHubアプリでそのまま読めるように、最新日の分をMarkdownにも出す
news = [d for d in items if d['fw'] == 'news']
day = max((d['date'] for d in news), default='')
today = [d for d in news if d['date'] == day]
lines = [f'# トレンド図鑑', '', f'最終更新：{latest}（{len(items)}件）', '',
         'くわしくは https://yuppi-0.github.io/my--tools/trend-zukan/ を開く。', '',
         f'## {day} の新着' if day else '## 毎朝の新着（まだありません）', '']
def _g(d):
    return d.get('g') or ('w' if d['one'].startswith(('技術', 'アプリ', '仕事')) else 'l')
today.sort(key=lambda d: _g(d) != 'w')
_gh = ''
for d in today:
    if _g(d) != _gh:
        _gh = _g(d)
        lines += ['## ' + ('仕事・技術' if _gh == 'w' else '暮らし・文化'), '']
    lines += [f'#### {d["ic"]} {d["name"]}', f'*{FW_NAME[d["fw"]]}*　{d["one"]}', '',
              f'- **ざっくり**：{d["what"]}', f'- **なぜ話題？**：{d["why"]}', f'- **問い**：{d.get("q", "")}', '']
(HERE / 'README.md').write_text('\n'.join(lines), encoding='utf-8')
print(f'OK {len(items)}件 最新 {latest}（{len(today)}件）')
