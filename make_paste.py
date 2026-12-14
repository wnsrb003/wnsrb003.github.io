#!/usr/bin/env python3
"""Build temporary paste buffers for Blogger / Tistory from a post markdown file."""
import importlib.util
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("build", ROOT / "build.py")
build = importlib.util.module_from_spec(spec)
sys.modules["build"] = build
spec.loader.exec_module(build)

slug = sys.argv[1]
post = build.parse_post(ROOT / "posts" / f"{slug}.md")
html = post["html"]

TABLE = 'border-collapse:collapse;width:100%;margin:18px 0;font-size:15px;line-height:1.5'
TH = ('border:1px solid #d5d5d5;background:#f3f4f6;padding:8px 10px;'
      'text-align:left;font-weight:700;color:#111')
TD = 'border:1px solid #d5d5d5;padding:8px 10px;vertical-align:top'

html = html.replace('<div class="table-wrap"><table>', f'<div style="overflow-x:auto"><table style="{TABLE}">')
html = html.replace("<th>", f'<th style="{TH}">')
html = html.replace("<td>", f'<td style="{TD}">')

image = f'https://wnsrb003.github.io/{post["image"].replace(".webp", ".jpg")}'
cover = (f'<p><img src="{image}" alt="{post["image_alt"]}" '
         'style="max-width:100%;height:auto;display:block;margin:0 auto 20px"></p>')
html = cover + html

page = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<title>{post['title']}</title>
<style>body{{font-family:-apple-system,'Malgun Gothic',sans-serif;max-width:760px;margin:0 auto;padding:24px;line-height:1.75;color:#1a1a1a}}h2{{font-size:21px;margin:32px 0 10px}}h3{{font-size:18px;margin:24px 0 8px}}</style>
</head><body>
{html}
</body></html>
"""

(ROOT / "paste-blogger.html").write_text(page, encoding="utf-8")

# Tistory variant: table headers must be bold <td> rows inside <tbody>, no <thead>/<th>
def tistory(match):
    block = match.group(0)
    block = re.sub(r"<thead><tr>(.*?)</tr></thead>", lambda m: "<tbody>" + m.group(1), block, flags=re.S)
    block = block.replace("<th ", "<td ").replace("</th>", "</td>")
    block = block.replace("<tbody><td ", '<tbody><tr><td ').replace("</td><tbody>", "</td></tr><tbody>")
    return block

t_html = post["html"]
t_html = t_html.replace('<div class="table-wrap"><table>', f'<div style="overflow-x:auto"><table style="{TABLE}">')
t_html = t_html.replace("<th>", f'<td style="{TH}">').replace("</th>", "</td>")
t_html = t_html.replace("<td>", f'<td style="{TD}">')
t_html = t_html.replace("<thead><tr>", "<tbody><tr>")
# convert the header row close so the first data row starts correctly
t_html = re.sub(r"(<td style=\"[^\"]*font-weight:700[^\"]*\">[^<]*</td>(?:\s*<td style=\"[^\"]*font-weight:700[^\"]*\">[^<]*</td>)*)</tr></thead><tbody>",
                r"\1</tr>", t_html)
t_html = cover + t_html

tpage = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<title>{post['title']}</title>
<style>body{{font-family:-apple-system,'Malgun Gothic',sans-serif;max-width:760px;margin:0 auto;padding:24px;line-height:1.75;color:#1a1a1a}}h2{{font-size:21px;margin:32px 0 10px}}h3{{font-size:18px;margin:24px 0 8px}}</style>
</head><body>
{t_html}
</body></html>
"""
(ROOT / "paste-tistory.html").write_text(tpage, encoding="utf-8")
print("blogger tables:", (ROOT / "paste-blogger.html").read_text(encoding="utf-8").count("<table"))
print("tistory thead:", t_html.count("<thead"), "th:", t_html.count("<th"))
print("size blogger:", len(page), "tistory:", len(tpage))
