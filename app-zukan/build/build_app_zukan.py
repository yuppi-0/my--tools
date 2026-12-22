"""アプリとUIの図鑑を作り直す。

使い方：
  python3 build_app_zukan.py ranking_YYYYMMDD.json
入力：ranking_*.json（App Storeのランキング）、notes.py（一言など）、featured.json（注目アプリ）
出力：../index.html
"""
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from notes import NOTES

CAT_ICON = {'6000':'💼','6001':'☀️','6002':'🔧','6003':'✈️','6004':'⚽','6005':'💬','6006':'📖','6007':'✅','6008':'📷',
            '6009':'📰','6010':'🗺️','6011':'🎵','6012':'🏠','6013':'💪','6014':'🎮','6015':'💴','6016':'🎬','6017':'🎓',
            '6018':'📚','6020':'🏥','6023':'🍣','6024':'🛍️','6026':'🛠️','6027':'🎨'}
# ランキングに入っていない注目アプリのカテゴリ（Claudeが決めた）と、ランキングのIDとの対応
FEAT_CAT = {'notboring':'6008','bevel':'6013','hearing':'6020','mockup':'6027','things':'6007','letterboxd':'6016',
            'notion':'6007','linear':'6007','moonlitt':'6001','tideguide':'6001','guitarwiz':'6011','grug':'6012'}
FEAT_ID = {'setlog':'6587576438','chatgpt':'6448311069','duolingo':'570060128'}

def main(ranking_path):
    rk = json.load(open(ranking_path, encoding='utf-8'))
    feat = json.load(open(os.path.join(HERE, 'featured.json'), encoding='utf-8'))
    rows = []
    for r in rk['rows']:
        n = NOTES[r['id']]
        rows.append({'id': r['id'], 'cat': r['cat'], 'rank': r['rank'], 'name': n[0], 'one': n[1], 'dev': r['dev'],
                     'good': [n[2]], 'bad': [n[3]], 'link': f"https://apps.apple.com/jp/app/id{r['id']}", 'feat': False})
    by_id = {r['id']: r for r in rows}
    for f in feat:
        rid = FEAT_ID.get(f['id'])
        if rid and rid in by_id:          # ランキングに入っている注目アプリは、詳しい中身で上書き
            r = by_id[rid]
            r.update({'one': f['one'], 'good': f['good'], 'bad': f['bad']})
        else:
            r = {'id': f['id'], 'cat': FEAT_CAT.get(f['id']) or f['catid'], 'rank': None, 'name': f['name'], 'one': f['one'],
                 'dev': f['tags'][-1], 'good': f['good'], 'bad': f['bad'], 'link': ''}
            rows.append(r)
        r.update({'feat': True, 'take': f['take'], 'src': f['src'], 'mock': f['id']})
    cats = [{'id': k, 'label': v, 'icon': CAT_ICON[k]} for k, v in rk['cats'].items()]
    order = {c['id']: i for i, c in enumerate(cats)}
    rows.sort(key=lambda r: (order[r['cat']], r['rank'] or 99))
    data = {'updated': rk['fetched'], 'period': rk['fetched'][:4] + '年12月時点',
            'source': 'App Store（日本）無料ランキング カテゴリ別、App Store Awards 2026、Apple Design Awards 2026',
            'cats': cats, 'rows': rows}
    js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    tpl = open(os.path.join(HERE, 'app_zukan_template.html'), encoding='utf-8').read()
    out = os.path.join(HERE, '..', 'index.html')
    open(out, 'w', encoding='utf-8').write(tpl.replace('__DATA_ROWS__', js))
    print('書き出し', out, len(rows), '件')

if __name__ == '__main__':
    main(sys.argv[1])
