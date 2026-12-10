#!/usr/bin/env python3
"""Build standalone paste pages for Blogger and Tistory from a post's markdown."""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build  # noqa: E402

SLUG = "silson-4th-generation-switch-pros-cons-2026"
IMAGE = "https://wnsrb003.github.io/assets/silson-4th-vs-5th-cover.jpg"
ALT = "네 장의 보험 증권과 청진기, 동전, 오르는 보험료 그래프를 그린 일러스트"

post = build.parse_post(pathlib.Path("posts") / f"{SLUG}.md")
body = build.md_to_html(post["body"])

# Inline styles so a copy-paste into a CMS keeps the look.
body = body.replace(
    "<table>",
    '<table style="border-collapse:collapse;width:100%;margin:18px 0;font-size:15px;line-height:1.5;">',
)
body = body.replace(
    "<th>",
    '<th style="border:1px solid #d8dde5;background:#eef2f7;padding:8px 10px;text-align:left;font-weight:700;vertical-align:top;">',
)
body = body.replace(
    "<td>",
    '<td style="border:1px solid #d8dde5;padding:8px 10px;vertical-align:top;">',
)
body = body.replace(
    "<h2>",
    '<h2 style="font-size:22px;line-height:1.4;margin:34px 0 12px;font-weight:700;">',
)
body = body.replace(
    "<h3>",
    '<h3 style="font-size:18px;line-height:1.4;margin:22px 0 8px;font-weight:700;">',
)
body = body.replace("<p>", '<p style="margin:0 0 14px;line-height:1.75;font-size:16px;">')
body = body.replace(
    "<li>",
    '<li style="margin:0 0 6px;line-height:1.7;font-size:16px;">',
)
body = body.replace("<ul>", "<ul>")
body = body.replace(
    "<blockquote>", '<blockquote style="margin:16px 0;padding:12px 16px;border-left:4px solid #b9c6d8;background:#f6f8fb;">'
)
body = body.replace(
    '<div class="table-wrap">', '<div style="overflow-x:auto;">'
)

BLOGGER = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><title>paste</title></head>
<body style="font-family:-apple-system,'Malgun Gothic',sans-serif;color:#1f2430;max-width:820px;margin:0 auto;padding:24px;">
<figure style="margin:0 0 24px;"><img src="{IMAGE}" alt="{ALT}" style="width:100%;height:auto;border-radius:8px;"></figure>
{body}
</body></html>
"""

# Tistory renders worse with <thead>; convert each table header row to a bold <td> row.
def flatten_thead(html: str) -> str:
    def repl(match: re.Match) -> str:
        cells = re.findall(r"<th[^>]*>(.*?)</th>", match.group(1), re.S)
        row = "".join(
            f'<td style="border:1px solid #d8dde5;background:#eef2f7;padding:8px 10px;font-weight:700;vertical-align:top;">{c}</td>'
            for c in cells
        )
        return "<tbody><tr>" + row + "</tr>"
    return re.sub(r"<thead><tr>(.*?)</tr></thead>\s*<tbody>", repl, html, flags=re.S)

TISTORY = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><title>paste</title></head>
<body style="font-family:-apple-system,'Malgun Gothic',sans-serif;color:#1f2430;max-width:820px;margin:0 auto;padding:24px;">
{flatten_thead(body)}
</body></html>
"""

pathlib.Path("temp-silson-blogger.html").write_text(BLOGGER, encoding="utf-8")
pathlib.Path("temp-silson-tistory.html").write_text(TISTORY, encoding="utf-8")
# plain-text HTML fragment for pasting into a source editor
pathlib.Path("temp-silson-tistory.txt").write_text(TISTORY.split("<body", 1)[1].split(">", 1)[1].rsplit("</body></html>", 1)[0].strip(), encoding="utf-8")
print("wrote temp-silson-blogger.html, temp-silson-tistory.html, temp-silson-tistory.txt")
print("title:", post["title"])
