#!/usr/bin/env python3
"""weekly.json から、検索エンジンと共有リンク用の静的ページを作る。

使い方:  python3 build.py
作るもの: assets/site.css, w/<週>/index.html, w/<週>/<番号>/index.html,
          archive/index.html, glossary/index.html, sitemap.xml
これらは生成物なので手で編集しない。見た目のトークンは index.html の <style> から写す。
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = "https://usdcweekly-ui.github.io/us-dc-weekly/"
NAME = "US DC Weekly"
TAGLINE = "米国データセンター市場を、毎週5本で"
COUNTER = "https://usdcweekly.goatcounter.com/count"
TAG_CLASS = {"電力": "tag-power", "資金調達": "tag-fin", "取引・賃貸": "tag-deal",
             "開発・建設": "tag-build", "規制・地元": "tag-rule"}
FONTS = ("https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600"
         "&family=IBM+Plex+Sans+JP:wght@400;500;700&display=swap")

EXTRA_CSS = """
/* ここから下は静的ページ用（build.py が足す） */
.crumbs{font-size:.82rem;color:var(--muted);display:flex;flex-wrap:wrap;gap:4px 8px;margin-bottom:14px}
.crumbs a{color:var(--muted)}
.article h1{font-size:clamp(1.4rem,3.8vw,1.9rem);font-weight:700}
.article .cols{margin-top:22px}
.digest{border-top:1px solid var(--line);padding:22px 0}
.digest h2{font-size:1.12rem;font-weight:700}
.digest h2 a{color:var(--ink);text-decoration:none}
.digest h2 a:hover{color:var(--accent)}
.digest p{margin:10px 0 0;max-width:42em}
.digest .more{font-size:.9rem}
.others{margin-top:34px;border-top:1px solid var(--line);padding-top:20px}
.others h2{font-size:.86rem;font-weight:700;color:var(--muted);letter-spacing:.06em}
.others ol,.others ul{margin:8px 0 0;padding-left:1.4em}
.others li{margin:4px 0}
.prevnext{display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px 20px;margin-top:26px;font-size:.92rem}
.toapp{margin-top:26px;font-size:.92rem}
"""

e = html.escape


def cut(text, n):
    """説明文用に、n 文字までで切る。"""
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 1].rstrip("、。 ") + "…"


def jsonld(obj):
    return ('<script type="application/ld+json">'
            + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>")


def page(path, depth, title, desc, body, extra_head="", og_type="website"):
    """共通の枠に入れて書き出す。path はサイトのルートからの相対パス（末尾は /）。"""
    up = "../" * depth
    url = SITE + path
    doc = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(url)}">
<meta name="twitter:card" content="summary">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{e(FONTS)}" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/site.css">
{extra_head}
</head>
<body>
<header class="site">
  <div class="wrap">
    <a class="brand" href="{up}"><b>{NAME}</b><span>{TAGLINE}</span></a>
    <nav aria-label="メニュー">
      <a href="{up}">最新号</a>
      <a href="{up}archive/">記事一覧</a>
      <a href="{up}glossary/">用語集</a>
      <a href="{up}#about">このサイトについて</a>
    </nav>
  </div>
</header>
<main><div class="wrap">
{body}
</div></main>
<footer><div class="wrap">公開情報をもとにしたまとめです。投資の助言ではありません。</div></footer>
<script data-goatcounter="{COUNTER}" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
"""
    out = ROOT / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    return url


def chips(t, up):
    parts = [f'<span class="chip">{e(t["place"])}</span>']
    for tag in t["tags"]:
        parts.append(f'<span class="chip tag {TAG_CLASS.get(tag, "")}">{e(tag)}</span>')
    return '<div class="meta">' + "".join(parts) + "</div>"


def ul(items):
    return "<ul>" + "".join(f"<li>{e(s)}</li>" for s in items) + "</ul>"


def crumbs(items):
    """items: [(名前, リンクまたは None)]"""
    html_parts, ld = [], []
    for i, (name, href_abs, href_rel) in enumerate(items, 1):
        html_parts.append(f'<a href="{e(href_rel)}">{e(name)}</a>' if href_rel else f"<span>{e(name)}</span>")
        ld.append({"@type": "ListItem", "position": i, "name": name, "item": href_abs})
    return ('<div class="crumbs">' + "<span>›</span>".join(html_parts) + "</div>",
            jsonld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": ld}))


def build():
    data = json.loads((ROOT / "weekly.json").read_text(encoding="utf-8"))
    weeks = sorted(data["weeks"], key=lambda w: w["id"])
    if not weeks:
        sys.exit("weekly.json に週がありません")

    # 見た目は index.html の <style> を写す（トークンの置き場所を1つにするため）
    src = (ROOT / "index.html").read_text(encoding="utf-8")
    m = re.search(r"<style>(.*?)</style>", src, re.S)
    if not m:
        sys.exit("index.html に <style> が見つかりません")
    (ROOT / "assets").mkdir(exist_ok=True)
    (ROOT / "assets" / "site.css").write_text(m.group(1).strip() + "\n" + EXTRA_CSS, encoding="utf-8")

    # 生成物を作り直す（消えた週のページが残らないように）
    for d in ("w", "archive", "glossary"):
        shutil.rmtree(ROOT / d, ignore_errors=True)

    urls = [(SITE, data.get("updated", weeks[-1]["id"]))]
    org = {"@type": "Organization", "name": NAME, "url": SITE}

    for wi, w in enumerate(weeks):
        wpath = f"w/{w['id']}/"
        wurl = SITE + wpath
        wtitle = f"{w['label']}の米国データセンター市場まとめ"

        # 記事ごとのページ
        for k, t in enumerate(w["topics"], 1):
            tpath = f"{wpath}{k}/"
            turl = SITE + tpath
            cr_html, cr_ld = crumbs([(NAME, SITE, "../../../"), (w["label"], wurl, "../"), (cut(t["title"], 40), turl, None)])
            others = "".join(
                f'<li><a href="../{j}/">{e(o["title"])}</a></li>'
                for j, o in enumerate(w["topics"], 1) if j != k)
            prev_ = f'<a href="../{k - 1}/">← 前の記事</a>' if k > 1 else "<span></span>"
            next_ = f'<a href="../{k + 1}/">次の記事 →</a>' if k < len(w["topics"]) else "<span></span>"
            srcs = "".join(f'<li><a href="{e(s["u"])}" rel="noopener">{e(s["t"])}</a></li>' for s in t["sources"])
            body = f"""{cr_html}
<article class="article">
  <div class="eyebrow">{e(w["label"])}（{e(w["range"])}）</div>
  <h1>{e(t["title"])}</h1>
  {chips(t, "../../../")}
  <div class="fig"><span class="v">{e(t["key"])}</span><span class="l">{e(t["keyLabel"])}</span></div>
  <div class="cols">
    <div class="what"><h4>何が起きたか</h4>{ul(t["what"])}</div>
    <div class="why"><h4>なぜ重要か（日本の読者向け）</h4>{ul(t["why"])}</div>
  </div>
  <div class="src">出典<ul>{srcs}</ul></div>
</article>
<div class="prevnext">{prev_}{next_}</div>
<section class="others"><h2>この週のほかの記事</h2><ul>{others}</ul></section>
<p class="toapp"><a href="../">{e(w["label"])}のまとめに戻る</a>　<a href="../../../">テーマ別・州別・検索はトップページから</a></p>"""
            ld = jsonld({
                "@context": "https://schema.org", "@type": "Article",
                "headline": cut(t["title"], 110), "description": cut(t["what"][0], 150),
                "datePublished": w["id"], "dateModified": w["id"], "inLanguage": "ja",
                "mainEntityOfPage": turl, "author": org, "publisher": org,
                "isPartOf": {"@type": "WebSite", "name": NAME, "url": SITE},
                "keywords": ["米国データセンター", t["place"]] + t["tags"],
                "citation": [s["u"] for s in t["sources"]],
            })
            page(tpath, 3, f"{t['title']}｜{NAME}", cut(t["what"][0], 120), body, ld + cr_ld, "article")
            urls.append((turl, w["id"]))

        # 週のページ（各記事は要点とリンクだけ。全文は記事ページ）
        cr_html, cr_ld = crumbs([(NAME, SITE, "../../"), (w["label"], wurl, None)])
        digests = ""
        for k, t in enumerate(w["topics"], 1):
            digests += f"""<section class="digest">
  <h2><a href="{k}/">{e(t["title"])}</a></h2>
  {chips(t, "../../")}
  <div class="fig"><span class="v">{e(t["key"])}</span><span class="l">{e(t["keyLabel"])}</span></div>
  <p>{e(t["what"][0])}</p>
  <p class="more"><a href="{k}/">なぜ重要かを読む →</a></p>
</section>"""
        prev_ = f'<a href="../{weeks[wi - 1]["id"]}/">← 前の週（{e(weeks[wi - 1]["range"])}）</a>' if wi > 0 else "<span></span>"
        next_ = f'<a href="../{weeks[wi + 1]["id"]}/">次の週（{e(weeks[wi + 1]["range"])}） →</a>' if wi < len(weeks) - 1 else "<span></span>"
        outlook = "".join(f"<li>{e(s)}</li>" for s in w["outlook"])
        body = f"""{cr_html}
<section class="issue">
  <div class="eyebrow">週次まとめ</div>
  <h1>{e(wtitle)}</h1>
  <div class="range mono">{e(w["range"])}　トピック{len(w["topics"])}本</div>
</section>
<section class="outlook"><h2>今週の見立て<span class="note">筆者の読み方です</span></h2><ol>{outlook}</ol></section>
{digests}
<div class="prevnext">{prev_}{next_}</div>
<p class="toapp"><a href="../../archive/">すべての週を見る</a>　<a href="../../">テーマ別・州別・検索はトップページから</a></p>"""
        ld = jsonld({
            "@context": "https://schema.org", "@type": "CollectionPage",
            "name": wtitle, "url": wurl, "inLanguage": "ja", "datePublished": w["id"],
            "isPartOf": {"@type": "WebSite", "name": NAME, "url": SITE},
            "hasPart": [{"@type": "Article", "headline": cut(t["title"], 110), "url": f"{wurl}{k}/"}
                        for k, t in enumerate(w["topics"], 1)],
        })
        page(wpath, 2, f"{wtitle}（{w['range']}）｜{NAME}", cut(w["outlook"][0], 120), body, ld + cr_ld)
        urls.append((wurl, w["id"]))

    # 記事一覧
    blocks = ""
    for w in reversed(weeks):
        items = "".join(f'<li><a href="../w/{w["id"]}/{k}/">{e(t["title"])}</a></li>'
                        for k, t in enumerate(w["topics"], 1))
        blocks += (f'<section class="wk"><h2><a href="../w/{w["id"]}/">{e(w["label"])}</a>'
                   f'<span class="range mono">{e(w["range"])}</span></h2><ol>{items}</ol></section>')
    n_topics = sum(len(w["topics"]) for w in weeks)
    body = f"""<div class="page">
  <h1>記事一覧</h1>
  <p class="lead">米国データセンター市場の週次まとめを、新しい順に並べています。全{len(weeks)}週・{n_topics}本。</p>
  <div class="list">{blocks}</div>
</div>"""
    urls.append((page("archive/", 1, f"記事一覧｜米国データセンター市場の週次まとめ｜{NAME}",
                      "米国データセンター市場の週次まとめの全記事一覧。電力、資金調達、取引、開発、規制の動きを週ごとに5本ずつ、日本語で解説しています。",
                      body), weeks[-1]["id"]))

    # 用語集
    groups = []
    for g in data.get("glossary", []):
        if g["group"] not in groups:
            groups.append(g["group"])
    gl = ""
    for name in groups:
        rows = "".join(f'<dt id="{e(g["term"])}">{e(g["term"])}</dt><dd>{e(g["def"])}</dd>'
                       for g in data["glossary"] if g["group"] == name)
        gl += f"<h2>{e(name)}</h2><dl>{rows}</dl>"
    terms = "、".join(g["term"] for g in data.get("glossary", [])[:8])
    body = f"""<div class="page gloss">
  <h1>米国データセンター用語集</h1>
  <p class="lead">米国のデータセンター投資・開発のニュースに出てくる言葉を、短く説明します。</p>
  {gl}
</div>"""
    ld = jsonld({
        "@context": "https://schema.org", "@type": "DefinedTermSet",
        "name": "米国データセンター用語集", "url": SITE + "glossary/", "inLanguage": "ja",
        "hasDefinedTerm": [{"@type": "DefinedTerm", "name": g["term"], "description": g["def"]}
                           for g in data.get("glossary", [])],
    })
    urls.append((page("glossary/", 1, f"米国データセンター用語集｜{NAME}",
                      cut(f"{terms}など、米国データセンターの投資・開発ニュースに出てくる用語を日本語で短く解説します。", 120),
                      body, ld), weeks[-1]["id"]))

    # サイトマップ
    rows = "".join(f"  <url><loc>{e(u)}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + "</urlset>\n",
        encoding="utf-8")
    print(f"ok: {len(weeks)} weeks, {n_topics} topics, {len(urls)} urls")


if __name__ == "__main__":
    build()
