# このリポジトリのルール

米国データセンター市場の週次まとめサイト（日本語）です。読者は日本の投資家・事業者。

## つくり

- トップページは `index.html` 1ファイル（HTML・CSS・JavaScript）。フレームワークは足さない。
- 検索エンジンと共有リンク用の静的ページ（`w/`、`archive/`、`glossary/`、`assets/site.css`、`sitemap.xml`）は `build.py` が `weekly.json` から作る。生成物は手で編集しない。
- `weekly.json`、`index.html` の `<style>`、`build.py` のどれかを変えたら、必ず `python3 build.py` を実行し、生成物も同じコミットに入れる。
- 記事のデータは `weekly.json` に置き、`index.html` が読み込む。データをHTMLに直接書かない。
- 色・フォントは `index.html` 冒頭の `:root` のトークンを使う。ライトとダークの両方で読めること。
- スマホ幅（約390px）で横スクロールが出ないこと。
- 画面に出す文字列は `textContent` で入れる（`innerHTML` を使わない）。

## 記事データの扱い

- `weekly.json` の既存の文面は、頼まれない限り書き換えない。
- 公開情報だけを使い、各トピックに出典のURLを付ける。数字・日付・社名を推測で補わない。
- 「何が起きたか」は出典にある事実、「なぜ重要か」と「今週の見立て」は解釈。混ぜない。
- 形式は README.md の「weekly.json の形」に合わせる。タグは決まった5つだけ。

## 匿名性（必ず守る）

- 運営者個人が特定できる情報を、コード・コメント・コミットメッセージ・README に書かない。本名、勤務先、居住地、ほかのSNSやブログのアカウント名など。
- コミットの作者は `usdcweekly-ui` と GitHub の noreply アドレスにする。
- アクセスの集計は GoatCounter（`index.html` の「アクセスの集計」の部分と、`build.py` が静的ページに入れるタグ）だけ。Cookieは使わない。ほかの解析タグ、外部への送信、フォームの送信先を勝手に足さない。

## 確認

変更したら `python3 build.py` が「ok」で終わることを確かめ、`python3 -m http.server 8000` で開き、最新号・テーマ別・バックナンバー・用語集が表示されること、`python3 -c "import json;json.load(open('weekly.json'))"` が通ることを確かめる。

## してはいけないこと

- リポジトリの公開設定を変える、GitHub Pages などで公開する（運営者が自分で行う）。
- `main` への force push。
