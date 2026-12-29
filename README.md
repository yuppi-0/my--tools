# my-tools

ユーの個人開発。小さなツールを1つずつフォルダに分けて置く。

| フォルダ | 中身 |
|---|---|
| [trend-zukan](trend-zukan/) | トレンド図鑑。2015年からの流行を、技術・アプリ・言葉・ヒット・エンタメ・暮らしで見る。毎朝Claudeが3件書き足す。 [開く](https://yuppi-0.github.io/my--tools/trend-zukan/) |
| [chiiki](chiiki/) | 地域いいところ集。都道府県をタッチすると、名産・名物・観光地・街並みが出る。 |
| [jirei-matome](jirei-matome/) | サービス事例まとめ集。アプリ・Webサービス・実店舗30件を、仕組みと工夫で読む。 |
| [app-zukan](app-zukan/) | アプリとUIの図鑑。App Storeのランキングと注目アプリの「いい所・まねしたい点」。`build/` から作る。 |
| [owari-zukan](owari-zukan/) | 終わったサービス図鑑。続かなかった理由を読む。毎朝1件増える。 |
| [ui-kufu](ui-kufu/) | 今日のUIの工夫。使いやすさの工夫を1つずつ読む。毎朝1件増える。 |
| [taiketsu](taiketsu/) | サービス対決。似た2つを並べて違いを読む。毎朝1件増える。 |
| [fan-matome](fan-matome/) | ピクミンとハンタのファンまとめ。 |
| [furikaeri](furikaeri/) | 1年の振り返りシート。書き込んで、ファイルに保存して使う編集型。 |
| [chain-menu](chain-menu/) | 外食チェーン 栄養ダッシュボード。メニューを横断して探し、食塩などを合計する。 [開く](https://yuppi-0.github.io/my--tools/chain-menu/) |
| [shishitsu](shishitsu/) | 人間の資質図鑑。資質の読み物と、2人の相性。 |
| [shumi-hakkutsu](shumi-hakkutsu/) | 趣味発掘メーカー。8つの質問から趣味を4つ出す。`build.py` で作る。 |

## 決まりごと

- ツールは1つ1フォルダ。フォルダの README.md に使い方を書く。
- データ（`data/`）と見た目（`template.html`）を分け、`build.py` で `index.html` を作る。
