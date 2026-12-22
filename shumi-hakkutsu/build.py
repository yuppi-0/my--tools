"""趣味発掘メーカーを作り直す。data/hobbies.txt を読み、index.html を書き出す。
使い方：python3 shumi-hakkutsu/build.py（どこから実行してもよい）"""
import json, pathlib, datetime

HERE = pathlib.Path(__file__).parent
KEYS = ['ic', 'name', 'one', 'fun', 'first', 'joy', 'place', 'people', 'cost', 'body', 'rare']

items, cats = [], []
for n, line in enumerate((HERE / 'data' / 'hobbies.txt').read_text(encoding='utf-8').splitlines(), 1):
    if line.startswith('## '):
        cid, name = line[3:].split(' ', 1)
        cats.append({'id': cid, 'name': name})
    elif line and not line.startswith('#'):
        v = line.split('|')
        assert len(v) in (11, 12) and all(v), f'{n}行目: 項目の数が違うか、空がある'
        d = dict(zip(KEYS, v), cat=cats[-1]['id'], note=v[11] if len(v) == 12 else '')
        for k, hi in (('cost', 3), ('body', 3), ('rare', 3)):
            d[k] = int(d[k])
            assert (0 if k == 'cost' else 1) <= d[k] <= hi, f'{n}行目: {k} の値'
        assert set(d['joy']) <= set('mcgkrapf') and len(d['joy']) <= 4, f'{n}行目: 喜び'
        assert d['place'] in 'iob' and d['people'] in 'sgb', f'{n}行目: 場所か人数'
        items.append(d)
names = [d['name'] for d in items]
assert len(names) == len(set(names)), '名前が重複している'
assert len(cats) <= 9, '分野の色は9つまで'

t = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
js = lambda x: json.dumps(x, ensure_ascii=False).replace('</', '<\\/')
html = (HERE / 'template.html').read_text(encoding='utf-8')
for mark, val in (('/*ITEMS*/[]', js(items)), ('/*CATS*/[]', js(cats)), ('/*COUNT*/', f'{len(items)}個'),
                  ('/*UPDATED*/', f'{t.year}年{t.month}月{t.day}日')):
    assert mark in html, mark
    html = html.replace(mark, val)
(HERE / 'index.html').write_text(html, encoding='utf-8')
print(f'OK {len(items)}件・{len(cats)}分野')
