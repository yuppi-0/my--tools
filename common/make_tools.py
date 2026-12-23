"""事例型ツール4つ（jirei-matome・owari-zukan・ui-kufu・taiketsu）の template.html を、共通の型から作り直す。
見た目や動きを直すときは、case_template.html と base.css を直して、このスクリプトを実行する。
使い方：python3 common/make_tools.py（どこから実行してもよい）"""
import pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
tpl = (ROOT / 'common' / 'case_template.html').read_text(encoding='utf-8')
css = (ROOT / 'common' / 'base.css').read_text(encoding='utf-8').rstrip() + '\n'

TOOLS = {
  'jirei-matome': dict(
    TITLE='サービス事例まとめ集', LAB_CAT='分野', LAB_TAG='お金の流れ', PLACEHOLDER='名前や中身で探す（例：定額、評価）',
    CALLOUT='アプリ、Webサービス、実店舗の事例を、仕組みと工夫で読む。新しい順に並ぶ',
    SOURCE='広く知られた情報をもとにClaudeがまとめたもの',
    KINDS="{a:'アプリ',w:'Webサービス',s:'実店舗・ビジネス',b:'その他'}",
    SEC1='お金の流れと仕組み', SEC2='面白い工夫', SEC3='気になる点', SEC4='持ち帰るヒント',
    DEFS=['お金の流れ|そのサービスが、主に誰から、どんな形でお金を得ているか。',
          '分け方|定額、会費、手数料、販売、広告、寄付、前払い、無料+課金、高価格。「無料+課金」は、基本は無料で、一部だけ有料のもの。',
          '工夫|なぜ使われ続けるのかを説明できる、設計上の特徴。',
          '新着|追加してから7日以内のもの。'],
    NOTE='内容は、広く知られている情報をもとにまとめた読み物。数字や時期は載せず、最新の情報は各公式を見る。'),
  'owari-zukan': dict(
    TITLE='終わったサービス図鑑', LAB_CAT='分野', LAB_TAG='つまずき', PLACEHOLDER='名前や中身で探す（例：競争、時代）',
    CALLOUT='終わったサービスや製品から、なぜ続かなかったのかを読む。理由には諸説ある',
    SOURCE='広く知られた情報をもとにClaudeがまとめたもの',
    KINDS="{a:'アプリ',w:'Webサービス',s:'実店舗・ビジネス',b:'機器など'}",
    SEC1='どんなサービスだったか', SEC2='良かった点', SEC3='終わった理由', SEC4='学び',
    DEFS=['つまずきの型|競争、時代、見立て、技術など、続かなかった主な理由の分け方。',
          '分野|終わり方の大きな分け方（競争に押された、時代が変わった、見立てが外れた）。',
          '学び|自分のツールや仕事に持ち帰れる考え方。',
          '新着|追加してから7日以内のもの。'],
    NOTE='内容は、広く知られている情報をもとにまとめた読み物。終わった理由には諸説あり、断定しない。数字や時期は載せない。'),
  'ui-kufu': dict(
    TITLE='今日のUIの工夫', LAB_CAT='場面', LAB_TAG='ねらい', PLACEHOLDER='名前や中身で探す（例：入力、通知）',
    CALLOUT='使いやすい画面の工夫を、1つずつ読む。自分のツールで試すヒント付き',
    SOURCE='広く知られたUIの考え方をもとにClaudeがまとめたもの',
    KINDS="{a:'アプリ',w:'Webサービス',b:'どちらにも'}",
    SEC1='どんな工夫か', SEC2='使われている例', SEC3='気をつける点', SEC4='自分のツールで試すなら',
    DEFS=['ねらい|その工夫で、使う人の何が楽になるか。',
          '場面|入力、ボタン、お知らせなど、工夫が使われる画面の場所。',
          '試すなら|自分で作るHTMLツールに、すぐ取り入れられる使い方。',
          '新着|追加してから7日以内のもの。'],
    NOTE='内容は、広く知られているUIの考え方をもとにまとめた読み物。効果の大きさは載せない。'),
  'taiketsu': dict(
    TITLE='サービス対決', LAB_CAT='分野', LAB_TAG='分かれ目', PLACEHOLDER='名前や中身で探す（例：音楽、決済）',
    CALLOUT='似た2つのサービスを並べて、違いと選び方を読む。優劣はつけない',
    SOURCE='広く知られた情報をもとにClaudeがまとめたもの',
    KINDS="{a:'アプリ',w:'Webサービス',s:'実店舗・ビジネス',b:'その他'}",
    SEC1='一番の違い', SEC2='それぞれの持ち味', SEC3='向く人', SEC4='比べて学べること',
    DEFS=['分かれ目|2つの違いが一番出る点（使い心地、経済圏、売り方など）。',
          '向く人|どちらかが良い悪いではなく、使い方による向き不向き。',
          '新着|追加してから7日以内のもの。'],
    NOTE='内容は、広く知られている情報をもとにまとめた読み物。優劣はつけない。数字や時期は載せない。'),
}

for d, p in TOOLS.items():
    s = tpl.replace('%%BASECSS%%', css)
    s = s.replace('%%DEFS%%', '\n'.join(f'      <dt>{a}</dt><dd>{b}</dd>' for a, b in (x.split('|') for x in p['DEFS'])))
    for k, v in p.items():
        if k != 'DEFS':
            s = s.replace(f'%%{k}%%', v)
    assert '%%' not in s, d
    (ROOT / d / 'template.html').write_text(s, encoding='utf-8')

    subprocess.run([sys.executable, str(ROOT / d / 'build.py')], check=True)
