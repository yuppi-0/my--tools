"""終わったサービス図鑑 を作り直す。data/cases.txt を読み、index.html を書き出す。
使い方：python3 owari-zukan/build.py（どこから実行してもよい）"""
import json, pathlib, datetime

HERE = pathlib.Path(__file__).parent
KEYS = ['ic', 'name', 'kind', 'money', 'one', 'how', 'tricks', 'bad', 'take', 'added']

items, cats = [], []
LINES = [l for f in sorted((HERE / 'data').glob('*.txt')) for l in f.read_text(encoding='utf-8').splitlines()]
for n, line in enumerate(LINES, 1):
    if line.startswith('## '):
        cid, name = line[3:].split(' ', 1)
        if cid not in [c['id'] for c in cats]:
            cats.append({'id': cid, 'name': name})
        cur = cid
    elif line and not line.startswith('#'):
        v = line.split('|')
        assert len(v) in (9, 10) and all(v), f'{n}行目: 項目の数が違うか、空がある'
        d = dict(zip(KEYS, v), cat=cur)
        d.setdefault('added', '')
        assert not d['added'] or datetime.date.fromisoformat(d['added']), f'{n}行目: 追加日'
        assert d['kind'] in 'awsb' and len(d['kind']) == 1, f'{n}行目: 種類'
        d['tricks'] = d['tricks'].split(';')
        d['bad'] = d['bad'].split(';')
        items.append(d)
names = [d['name'] for d in items]
assert len(names) == len(set(names)), '名前が重複している'
assert len(cats) <= 8, '分野は8つまで'

t = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
js = lambda x: json.dumps(x, ensure_ascii=False).replace('</', '<\\/')
html = (HERE / 'template.html').read_text(encoding='utf-8')
for mark, val in (('/*ITEMS*/[]', js(items)), ('/*CATS*/[]', js(cats)),
                  ('/*UPDATED*/', f'{t.year}年{t.month}月{t.day}日')):
    assert mark in html, mark
    html = html.replace(mark, val)
(HERE / 'index.html').write_text(html, encoding='utf-8')
print(f'OK {len(items)}件・{len(cats)}分野')
