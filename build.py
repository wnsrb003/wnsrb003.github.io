#!/usr/bin/env python3
"""Static site generator for wnsrb003.github.io

No third-party dependencies: plain Python 3 (3.8+) only.

Usage
-----
    python3 build.py            # rebuild index, post pages, sitemap, feed, llms.txt

Add a post by creating posts/<slug>.md with this front matter:

    ---
    title: 글 제목
    description: 한 줄 요약 (검색 결과와 llms.txt에 쓰입니다)
    date: 2026-12-04
    tags: static site, python
    ---

    ## 첫 번째 소제목
    본문 ...

Then run `python3 build.py` and commit. Files in posts/ starting with "_"
are ignored (that is what _template.md is for).
"""

from __future__ import annotations

import html
import json
import pathlib
import re
import sys
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent
POSTS_DIR = ROOT / "posts"

SITE_URL = "https://wnsrb003.github.io"
SITE_TITLE = "wnsrb003 — 개발 노트"
SITE_DESC = "백엔드 개발과 자동화에 관한 짧은 기록"
AUTHOR = "박준규"
AUTHOR_URL = "https://github.com/wnsrb003"
LANG = "ko"

# --------------------------------------------------------------------------
# Markdown (small subset: headings, paragraphs, lists, code, tables,
# blockquotes, links, emphasis, rules). Deliberately predictable.
# --------------------------------------------------------------------------


def esc(text: str) -> str:
    return html.escape(text, quote=False)


def inline(text: str) -> str:
    """Inline markdown -> HTML. Input is raw text, output is escaped HTML."""
    out = esc(text)
    placeholders: list[str] = []

    def stash(value: str) -> str:
        placeholders.append(value)
        return f"\x00{len(placeholders) - 1}\x00"

    # inline code first so nothing inside it gets re-processed
    out = re.sub(r"`([^`]+)`", lambda m: stash(f"<code>{m.group(1)}</code>"), out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", out)
    out = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', out)

    for index, value in enumerate(placeholders):
        out = out.replace(f"\x00{index}\x00", value)
    return out


def _is_rule(line: str) -> bool:
    return bool(re.match(r"^\s*(-{3,}|\*{3,}|_{3,})\s*$", line))


def _is_table_start(lines: list[str], i: int) -> bool:
    if i + 1 >= len(lines) or "|" not in lines[i]:
        return False
    sep = lines[i + 1].strip()
    if "|" not in sep:
        return False
    return bool(re.match(r"^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?$", sep))


def _split_row(row: str) -> list[str]:
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|"):
        row = row[:-1]
    return [cell.strip() for cell in row.split("|")]


def md_to_html(text: str, heading_shift: int = 0, min_level: int = 2) -> str:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = []
    i, n = 0, len(lines)

    while i < n:
        line = lines[i]

        if not line.strip():
            i += 1
            continue

        # fenced code block
        fence = re.match(r"^\s*```(\S*)\s*$", line)
        if fence:
            lang = fence.group(1)
            i += 1
            buf: list[str] = []
            while i < n and not re.match(r"^\s*```\s*$", lines[i]):
                buf.append(lines[i])
                i += 1
            i += 1  # closing fence
            cls = f' class="language-{esc(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>{html.escape(chr(10).join(buf))}</code></pre>")
            continue

        # heading
        heading = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if heading:
            level = max(min_level, min(len(heading.group(1)) + heading_shift, 6))
            out.append(f"<h{level}>{inline(heading.group(2))}</h{level}>")
            i += 1
            continue

        if _is_rule(line):
            out.append("<hr>")
            i += 1
            continue

        # blockquote
        if line.lstrip().startswith(">"):
            buf = []
            while i < n and lines[i].lstrip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append(f"<blockquote><p>{inline(' '.join(buf).strip())}</p></blockquote>")
            continue

        # table
        if _is_table_start(lines, i):
            header = _split_row(lines[i])
            i += 2
            rows = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append(_split_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{inline(c)}</th>" for c in header)
            tbody = "".join(
                "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>"
                for row in rows
            )
            out.append(
                '<div class="table-wrap"><table>'
                f"<thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table></div>"
            )
            continue

        # lists (flat, with indented continuation lines)
        bullet = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", line)
        if bullet:
            ordered = bullet.group(2).endswith(".") and bullet.group(2)[0].isdigit()
            tag = "ol" if ordered else "ul"
            items: list[str] = []
            current = bullet.group(3)
            start_indent = len(bullet.group(1))
            i += 1
            while i < n:
                nxt = lines[i]
                nxt_bullet = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", nxt)
                if nxt_bullet and len(nxt_bullet.group(1)) <= start_indent:
                    items.append(current)
                    current = nxt_bullet.group(3)
                    i += 1
                elif nxt.strip() and nxt.startswith(" " * (start_indent + 2)):
                    current += " " + nxt.strip()
                    i += 1
                elif not nxt.strip():
                    # blank line: list continues only if next line is another item
                    look = i + 1
                    if look < n and re.match(
                        r"^(\s*)([-*+]|\d+\.)\s+", lines[look]
                    ):
                        i += 1
                        continue
                    break
                else:
                    break
            items.append(current)
            body = "".join(f"<li>{inline(item)}</li>" for item in items)
            out.append(f"<{tag}>{body}</{tag}>")
            continue

        # paragraph
        buf = [line.strip()]
        i += 1
        while (
            i < n
            and lines[i].strip()
            and not re.match(r"^\s*(#{1,6}\s|```|>|[-*+]\s|\d+\.\s)", lines[i])
            and not _is_rule(lines[i])
            and not _is_table_start(lines, i)
        ):
            buf.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(buf))}</p>")

    return "\n".join(out)


# --------------------------------------------------------------------------
# Front matter / posts
# --------------------------------------------------------------------------


def parse_post(path: pathlib.Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    meta: dict[str, str] = {}
    body = raw
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) >= 3:
            head, body = parts[1], parts[2]
            for line in head.splitlines():
                if ":" in line:
                    key, value = line.split(":", 1)
                    meta[key.strip().lower()] = value.strip()

    slug = meta.get("slug") or path.stem
    title = meta.get("title") or slug.replace("-", " ").title()
    description = meta.get("description", "")
    date_str = meta.get("date", "")
    try:
        date = datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        date = datetime.fromtimestamp(path.stat().st_mtime)
    tags = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    image = meta.get("image", "").strip()

    return {
        "slug": slug,
        "title": title,
        "description": description,
        "date": date,
        "date_str": date.strftime("%Y-%m-%d"),
        "tags": tags,
        "image": image,
        "image_alt": meta.get("image_alt", "").strip() or title,
        "body": body.strip(),
        "html": md_to_html(body.strip(), heading_shift=0, min_level=2),
        "path": path,
        "url": f"{SITE_URL}/posts/{slug}.html",
    }


def load_posts() -> list[dict]:
    posts = []
    for path in sorted(POSTS_DIR.glob("*.md")):
        if path.name.startswith("_"):
            continue
        posts.append(parse_post(path))
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


# --------------------------------------------------------------------------
# HTML shells
# --------------------------------------------------------------------------

ADSENSE_BLOCK = """<!-- Google AdSense -->
<meta name="google-adsense-account" content="ca-pub-1261995965050048">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1261995965050048" crossorigin="anonymous"></script>"""


def page(
    *,
    title: str,
    description: str,
    canonical: str,
    content: str,
    head_extra: str = "",
    lang: str = LANG,
    depth: int = 0,
) -> str:
    full_title = title if title == SITE_TITLE else f"{title} · {SITE_TITLE}"
    up = "../" * depth  # relative links keep working under any base path
    home = up + "index.html"
    css = up + "style.css"
    about = up + "about.html"
    privacy = up + "privacy.html"
    feed = up + "feed.xml"
    llms = up + "llms.txt"
    sitemap = up + "sitemap.xml"
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="author" content="{esc(AUTHOR)}">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#16181d" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(SITE_TITLE)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary">
<link rel="alternate" type="application/rss+xml" title="{esc(SITE_TITLE)}" href="{SITE_URL}/feed.xml">
<link rel="stylesheet" href="{css}">
{ADSENSE_BLOCK}
{head_extra}
</head>
<body>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{home}">wnsrb003<span class="dim">/notes</span></a>
    <nav>
      <a href="{home}">글</a>
      <a href="{about}">소개</a>
      <a href="{privacy}">개인정보</a>
      <a href="{feed}">RSS</a>
    </nav>
  </div>
</header>
<main class="wrap">
{content}
</main>
<footer class="site-footer">
  <div class="wrap">
    <p>© {datetime.now().year} {esc(AUTHOR)} · <a href="https://github.com/wnsrb003">GitHub</a> · <a href="{privacy}">개인정보처리방침</a> · <a href="{llms}">llms.txt</a> · <a href="{sitemap}">Sitemap</a></p>
  </div>
</footer>
</body>
</html>
"""


def render_index(posts: list[dict]) -> str:
    items = []
    for post in posts:
        tags = (
            '<span class="tags">'
            + "".join(f'<span class="tag">{esc(t)}</span>' for t in post["tags"])
            + "</span>"
            if post["tags"]
            else ""
        )
        items.append(
            f"""    <li class="post-item">
      <a class="post-link" href="posts/{post['slug']}.html">{esc(post['title'])}</a>
      <p class="post-desc">{esc(post['description'])}</p>
      <div class="meta"><time datetime="{post['date_str']}">{post['date_str']}</time>{tags}</div>
    </li>"""
        )
    listing = "\n".join(items) if items else '<li class="post-item muted">아직 글이 없습니다.</li>'

    ld = {
        "@context": "https://schema.org",
        "@type": "Blog",
        "@id": f"{SITE_URL}/#blog",
        "url": f"{SITE_URL}/",
        "name": SITE_TITLE,
        "description": SITE_DESC,
        "inLanguage": "ko-KR",
        "author": {
            "@type": "Person",
            "name": AUTHOR,
            "url": AUTHOR_URL,
        },
        "publisher": {"@type": "Person", "name": AUTHOR, "url": AUTHOR_URL},
        "blogPost": [
            {
                "@type": "BlogPosting",
                "headline": p["title"],
                "description": p["description"],
                "url": p["url"],
                "datePublished": p["date_str"],
                "inLanguage": "ko-KR",
                "author": {"@type": "Person", "name": AUTHOR, "url": AUTHOR_URL},
            }
            for p in posts
        ],
    }

    content = f"""<section class="intro">
  <h1>{esc(SITE_TITLE)}</h1>
  <p>{esc(SITE_DESC)}</p>
</section>

<section>
  <h2 class="section-title">글</h2>
  <ul class="post-list">
{listing}
  </ul>
</section>

<section class="about-box">
  <h2 class="section-title">이 사이트에 대해</h2>
  <p>정적 HTML로 만든 개인 기술 노트입니다. 자바스크립트 없이도 모든 글을 읽을 수 있고, 사람과 AI 크롤러가 모두 읽기 쉬운 구조를 목표로 합니다. 사이트 운영을 위해 Google AdSense 광고가 표시될 수 있으며, 광고와 쿠키에 대한 내용은 <a href="privacy.html">개인정보처리방침</a>에 적어 두었습니다. 글 목록은 <a href="llms.txt">llms.txt</a>에서 마크다운으로도 볼 수 있습니다.</p>
</section>"""

    return page(
        title=SITE_TITLE,
        description=SITE_DESC,
        canonical=f"{SITE_URL}/",
        content=content,
        head_extra='<script type="application/ld+json">\n'
        + json.dumps(ld, ensure_ascii=False, indent=2)
        + "\n</script>",
    )


def post_cover(post: dict) -> tuple[str, str]:
    """Return (cover HTML, absolute image URL). Empty strings when no cover."""
    if not post.get("image"):
        return "", ""

    path = pathlib.Path(post["image"])
    alt = esc(post["image_alt"])
    webp_rel = "../" + path.as_posix()
    jpg = path.with_suffix(".jpg")

    if jpg.exists():
        img_rel = "../" + jpg.as_posix()
        markup = (
            "<picture>\n"
            f'        <source srcset="{webp_rel}" type="image/webp">\n'
            f'        <img src="{img_rel}" alt="{alt}" width="1672" height="941" '
            'loading="eager" decoding="async">\n'
            "      </picture>"
        )
        absolute = f"{SITE_URL}/{jpg.as_posix()}"
    else:
        markup = (
            f'<img src="{webp_rel}" alt="{alt}" width="1672" height="941" '
            'loading="eager" decoding="async">'
        )
        absolute = f"{SITE_URL}/{path.as_posix()}"

    return f'    <figure class="post-cover">\n      {markup}\n    </figure>\n', absolute


def render_post(post: dict) -> str:
    ld = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": post["title"],
        "description": post["description"],
        "url": post["url"],
        "mainEntityOfPage": post["url"],
        "datePublished": post["date_str"],
        "dateModified": post["date_str"],
        "inLanguage": "ko-KR",
        "keywords": ", ".join(post["tags"]),
        "author": {"@type": "Person", "name": AUTHOR, "url": AUTHOR_URL},
    }

    cover, cover_url = post_cover(post)
    if cover_url:
        ld["image"] = cover_url

    image_meta = ""
    if cover_url:
        image_meta = (
            f'<meta property="og:image" content="{cover_url}">\n'
            '<meta property="og:image:width" content="1672">\n'
            '<meta property="og:image:height" content="941">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
        )

    article = f"""  <article>
    <header class="post-header">
      <h1>{esc(post['title'])}</h1>
      <p class="post-lead">{esc(post['description'])}</p>
      <div class="meta"><time datetime="{post['date_str']}">{post['date_str']}</time></div>
    </header>
{cover}    <div class="prose">
{post['html']}
    </div>
  </article>

  <nav class="post-nav">
    <a href="../index.html">← 글 목록</a>
  </nav>"""

    return page(
        title=post["title"],
        description=post["description"] or SITE_DESC,
        canonical=post["url"],
        content=article,
        depth=1,
        head_extra='<meta property="og:type" content="article">\n'
        + image_meta
        + '<script type="application/ld+json">\n'
        + json.dumps(ld, ensure_ascii=False, indent=2)
        + "\n</script>",
    )


# --------------------------------------------------------------------------
# feeds / maps / llms.txt
# --------------------------------------------------------------------------


def _rfc822(dt: datetime) -> str:
    return dt.strftime("%a, %d %b %Y 00:00:00 +0900")


def render_feed(posts: list[dict]) -> str:
    build_date = _rfc822(posts[0]["date"] if posts else datetime.now())
    items = []
    for post in posts:
        items.append(
            f"""    <item>
      <title>{html.escape(post['title'])}</title>
      <link>{post['url']}</link>
      <guid isPermaLink="true">{post['url']}</guid>
      <pubDate>{_rfc822(post['date'])}</pubDate>
      <description>{html.escape(post['description'])}</description>
    </item>"""
        )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{html.escape(SITE_TITLE)}</title>
    <link>{SITE_URL}/</link>
    <description>{html.escape(SITE_DESC)}</description>
    <language>ko</language>
    <lastBuildDate>{build_date}</lastBuildDate>
    <atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml"/>
{chr(10).join(items)}
  </channel>
</rss>
"""


def render_sitemap(posts: list[dict]) -> str:
    entries = [
        (f"{SITE_URL}/", posts[0]["date_str"] if posts else datetime.now().strftime("%Y-%m-%d")),
        (f"{SITE_URL}/about.html", posts[-1]["date_str"] if posts else datetime.now().strftime("%Y-%m-%d")),
        (f"{SITE_URL}/privacy.html", datetime.now().strftime("%Y-%m-%d")),
    ]
    entries += [(p["url"], p["date_str"]) for p in posts]
    body = "\n".join(
        f"""  <url>
    <loc>{url}</loc>
    <lastmod>{lastmod}</lastmod>
    <changefreq>{'daily' if url == SITE_URL + '/' else 'monthly'}</changefreq>
  </url>"""
        for url, lastmod in entries
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{body}
</urlset>
"""


def render_llms(posts: list[dict]) -> str:
    lines = [
        f"# {SITE_TITLE}",
        "",
        f"> {SITE_DESC}. 정적 HTML 사이트이며, 이 파일은 AI 에이전트와 LLM이 사이트 구조를 빠르게 파악하도록 만든 마크다운 인덱스입니다.",
        "",
        "모든 글은 한국어 본문으로 작성되며, 일부 글에는 영어 요약이 포함됩니다. 글은 연 1~2회 이상 추가됩니다.",
        "",
        "## 글",
        "",
    ]
    for post in posts:
        note = post["description"]
        if post["tags"]:
            note += f" (태그: {', '.join(post['tags'])})"
        lines.append(f"- [{post['title']}]({post['url']}): {note} — {post['date_str']}")
    lines += [
        "",
        "## 사이트 정보",
        "",
        f"- [소개]({SITE_URL}/about.html): 사이트 운영자와 이 노트에 대한 짧은 설명",
        f"- [개인정보처리방침]({SITE_URL}/privacy.html): 쿠키·제3자 광고(Google AdSense)와 문의처 안내",
        f"- [RSS 피드]({SITE_URL}/feed.xml): 새 글 알림 (RSS 2.0)",
        f"- [Sitemap]({SITE_URL}/sitemap.xml): 전체 URL 목록",
        "",
        "## 사용 규칙",
        "",
        f"- 인용 시 출처로 {SITE_URL} 를 표기해 주세요.",
        "- 본문 전체를 재배포하는 것은 허락하지 않습니다. 요약과 인용은 환영합니다.",
        "",
    ]
    return "\n".join(lines)


# --------------------------------------------------------------------------


def main() -> int:
    if not POSTS_DIR.is_dir():
        print("posts/ directory is missing", file=sys.stderr)
        return 1

    posts = load_posts()
    if not posts:
        print("warning: no posts found", file=sys.stderr)

    (ROOT / "index.html").write_text(render_index(posts), encoding="utf-8")
    for post in posts:
        (POSTS_DIR / f"{post['slug']}.html").write_text(render_post(post), encoding="utf-8")
    (ROOT / "feed.xml").write_text(render_feed(posts), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(render_sitemap(posts), encoding="utf-8")
    (ROOT / "llms.txt").write_text(render_llms(posts), encoding="utf-8")

    print(f"built {len(posts)} post(s):")
    for post in posts:
        print(f"  - posts/{post['slug']}.html  ({post['date_str']})")
    print("  - index.html, feed.xml, sitemap.xml, llms.txt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
