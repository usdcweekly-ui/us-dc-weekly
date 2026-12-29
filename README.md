# us-dc-weekly

米国データセンター市場の週次まとめサイト「US DC Weekly」（日本語）のソースです。
毎週5本のトピックを「何が起きたか」と「なぜ重要か」に分けて載せます。

## ファイル

| ファイル | 役割 |
|---|---|
| `index.html` | サイト本体。見た目と動きはすべてこの1ファイル（HTML・CSS・JavaScript） |
| `weekly.json` | 記事のデータ。週ごとのトピックと用語集 |
| `build.py` | `weekly.json` から静的ページとサイトマップを作る |
| `w/` `archive/` `glossary/` `assets/` `sitemap.xml` | `build.py` の生成物。手で編集しない |
| `CLAUDE.md` | Claude Code に守ってほしいルール |

## 手元で見る

`index.html` は `weekly.json` を読み込むので、ファイルを直接開くのではなく、簡易サーバーを立てます。

```bash
python3 -m http.server 8000
# ブラウザで http://localhost:8000 を開く
```

## 静的ページ

検索エンジンに拾われ、記事ごとのアドレスで共有できるように、`build.py` が次のページを作ります。

- `w/2026-12-25/`：その週のまとめ
- `w/2026-12-25/3/`：その週の3本目の記事
- `archive/`：記事一覧
- `glossary/`：用語集
- `sitemap.xml`：検索エンジン向けの一覧

```bash
python3 build.py   # weekly.json を変えたら必ず実行
```

## トップページの構成

アドレスの `#` 以降でページが切り替わります。

- `#latest`：最新号
- `#week-YYYYMMDD`：その週の号（例 `#week-20261225`）。末尾に `-3` を付けると3本目のトピックから表示
- `#theme-power` `#theme-finance` `#theme-deals` `#theme-build` `#theme-rules`：テーマ別
- `#states`：州別の件数（`place` が「州」で終わるものを州として数える）
- `#state-州名`：その州の記事一覧（例 `#state-テキサス州`）
- `#archive`：バックナンバー
- `#month-YYYYMM`：月ごとのまとめ（例 `#month-202612`）。週の最終日（`id`）の月に入れる
- `#glossary`：用語集
- `#about`：このサイトについて

最新号・各週の号・バックナンバーには検索ボックスがあり、全号の見出しと本文を探せます（ブラウザの中だけで動き、入力した言葉は外に送りません）。

## weekly.json の形

```json
{
  "updated": "2026-12-25",
  "weeks": [
    {
      "id": "2026-12-25",
      "label": "2026年12月25日週",
      "range": "12/19〜12/25",
      "outlook": ["今週の見立て（3行）"],
      "topics": [
        {
          "title": "見出し",
          "key": "16.3GW",
          "keyLabel": "供給力の不足",
          "place": "米東部（PJM）",
          "tags": ["電力"],
          "what": ["何が起きたか"],
          "why": ["なぜ重要か"],
          "sources": [{ "t": "出典のタイトル", "u": "https://..." }]
        }
      ]
    }
  ],
  "glossary": [{ "term": "PPA", "group": "電力", "def": "電力購入契約。" }]
}
```

- `weeks` は古い週が先、新しい週が後。
- `tags` は「電力」「資金調達」「取引・賃貸」「開発・建設」「規制・地元」の5つだけ。
- `glossary` の `group` は「事業者」「電力」「不動産」「規制」「資金」のどれか。

## 公開と更新

- GitHub Pages で `main` ブランチのルートを公開する。`main` に入った変更がそのままサイトに出る。
- 記事データ（`weekly.json`）は毎週金曜の夕方（米国東部時間）に新しい週を追加する。
- アクセスの集計は GoatCounter。公開サイトのアドレスで開いたときだけ数える（手元では数えない）。
