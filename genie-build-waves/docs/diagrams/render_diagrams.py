"""Render genie-build-waves Mermaid diagrams to SVG and standalone HTML, and the level 5 L100 to HTML.

Mermaid sources in docs/diagrams/mermaid/ are authoritative. Outputs:
  docs/diagrams/svg/NN_name.svg, docs/diagrams/html/NN_name.html,
  docs/design/level5-monitor/L100_level5-monitor.html

Run (Genie sandbox recipe): pip install playwright markdown; python -m playwright install chromium;
download mermaid.min.js and pass its path in MERMAID_JS; set LD_LIBRARY_PATH if Chromium needs
libatk / libatk-bridge / libatspi / libxdamage.
"""
import asyncio, glob, html, os, re, sys

import markdown
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
MERMAID_JS = os.environ.get("MERMAID_JS", "/tmp/mm/mermaid.min.js")
THEME = {"primaryColor": "#E8F4F8", "primaryBorderColor": "#077A9D", "lineColor": "#1B3139",
         "fontFamily": "DM Sans, Arial, sans-serif", "primaryTextColor": "#1B3139"}

CSS = """
:root{--navy:#1B3139;--lava:#FF3621;--oat:#F9F7F4;--teal:#077A9D;--grey:#5F7281;--line:#E5E1DA}
*{box-sizing:border-box}body{margin:0;background:var(--oat);color:var(--navy);font:15px/1.55 'DM Sans',Arial,sans-serif}
header{background:var(--navy);color:#fff;padding:28px 40px;border-bottom:4px solid var(--lava)}
header .kicker{color:var(--lava);font-size:12px;letter-spacing:1.5px;text-transform:uppercase;font-weight:700}
header h1{margin:6px 0 4px;font-size:28px}header .meta{color:#C9D3D8;font-size:13px}
main{max-width:1100px;margin:0 auto;padding:28px 40px 60px}
h1{font-size:26px}h2{font-size:21px;margin-top:34px;border-bottom:2px solid var(--line);padding-bottom:6px}h3{font-size:17px;margin-top:22px}
code{background:#EEF1F4;border-radius:4px;padding:1px 5px;font-size:13px}
table{border-collapse:collapse;width:100%;margin:12px 0;background:#fff;font-size:13.5px}
th{background:var(--navy);color:#fff;text-align:left;padding:8px 10px}td{border-top:1px solid var(--line);padding:8px 10px;vertical-align:top}
blockquote{margin:14px 0;padding:0;border:0}
figure.diagram{background:#fff;border:1px solid var(--line);border-radius:10px;padding:16px;margin:16px 0;overflow-x:auto}
figure.diagram figcaption{font-size:12.5px;color:var(--grey);margin-top:8px}
figure.diagram svg{max-width:100%;height:auto}
a{color:var(--teal)}
footer{color:var(--grey);font-size:12px;text-align:center;padding:20px}
"""

def page(title, kicker, meta, body):
    return (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>{html.escape(title)}</title>"
            f"<style>{CSS}</style></head><body><header><div class='kicker'>{html.escape(kicker)}</div>"
            f"<h1>{html.escape(title)}</h1><div class='meta'>{html.escape(meta)}</div></header>"
            f"<main>{body}</main><footer>Matthew Giglia | Databricks Field Engineering · generated from Mermaid and Markdown sources; edit those, not this file</footer></body></html>")

def parse_src(path):
    text = open(path, encoding="utf-8").read()
    title = re.search(r"^# (.+)$", text, re.M).group(1).strip()
    code = re.search(r"```mermaid\n(.*?)```", text, re.S).group(1)
    desc = text.split("```mermaid")[0].split("\n", 1)[1].strip()
    return title, desc, code

async def render_all():
    js = open(MERMAID_JS, encoding="utf-8").read()
    srcs = sorted(glob.glob(os.path.join(HERE, "mermaid", "[0-9][0-9]_*.md")))
    svgs = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        await pg.set_content("<html><body></body></html>")
        await pg.add_script_tag(content=js)
        await pg.evaluate("t => mermaid.initialize({startOnLoad:false, theme:'base', themeVariables:t, securityLevel:'strict'})", THEME)
        for i, s in enumerate(srcs):
            title, desc, code = parse_src(s)
            svg = await pg.evaluate("async ([id,c]) => (await mermaid.render(id, c)).svg", [f"d{i}", code])
            stem = os.path.basename(s)[:-3]
            svgs[stem] = (title, desc, svg)
        await b.close()
    os.makedirs(os.path.join(HERE, "svg"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "html"), exist_ok=True)
    for stem, (title, desc, svg) in svgs.items():
        open(os.path.join(HERE, "svg", stem + ".svg"), "w", encoding="utf-8").write(svg)
        body = (f"<p>{markdown.markdown(desc)}</p><figure class='diagram'>{svg}"
                f"<figcaption>Source: docs/diagrams/mermaid/{stem}.md</figcaption></figure>")
        open(os.path.join(HERE, "html", stem + ".html"), "w", encoding="utf-8").write(
            page(title, "Genie Build Waves · diagram " + stem[:2], "Level 5 monitor (track A)", body))
    return svgs

def render_l100(svgs):
    md_path = os.path.join(DOCS, "design", "level5-monitor", "L100_level5-monitor.md")
    text = open(md_path, encoding="utf-8").read()
    title = re.search(r"^# (.+)$", text, re.M).group(1).strip()
    text = re.sub(r"^# .+\n", "", text, count=1)
    placeholders = {}
    def sub(m):
        stem = m.group(1)
        key = f"@@DIAGRAM_{stem}@@"
        t, _, svg = svgs[stem]
        placeholders[key] = f"<figure class='diagram'>{svg}<figcaption>{html.escape(t)} (source: docs/diagrams/mermaid/{stem}.md)</figcaption></figure>"
        return "\n" + key + "\n"
    text = re.sub(r"^> See \[docs/diagrams/mermaid/([0-9]{2}_[^\]]+)\.md\]\([^)]*\)$", sub, text, flags=re.M)
    body = markdown.markdown(text, extensions=["tables", "fenced_code"])
    for k, v in placeholders.items():
        body = body.replace(f"<p>{k}</p>", v).replace(k, v)
    out = md_path[:-3] + ".html"
    open(out, "w", encoding="utf-8").write(page(title, "Genie Build Waves · Level 5 monitor · L100", "Matthew Giglia | Databricks Field Engineering · v0.1 draft · 2026-12-23", body))
    return out

if __name__ == "__main__":
    svgs = asyncio.run(render_all())
    print("diagrams:", ", ".join(svgs))
    print("L100:", render_l100(svgs))
