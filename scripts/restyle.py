"""Puts Support, Privacy, Terms and Refunds into the homepage's look (page.css, page.js) without changing a word.
Takes the pages made by plan/website/source/build.py; any of the four that is missing from the folder is left alone.
Run from the repo root:  python3 -I scripts/restyle.py <folder of built pages>"""
import html, os, re, sys
folder = sys.argv[1]
home = open("index.html").read()
AST = re.search(r'<svg id="ast".*?</svg>', home).group(0)
BUTTON = re.search(r'<button id="pt".*?</button>', home).group(0).replace("<button ", "<button hidden ", 1)
CSP = "default-src 'none'; style-src 'self'; script-src 'self'; font-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'"
CURRENT = ' aria-current="page"'
NONE = ''
TITLES = {"Privacy Policy": "Privacy<br>Policy", "Terms of Use": "Terms<br>of Use", "Refund and Cancellation Policy": "Refund and<br>Cancellation<br>Policy"}
def words(h): return "".join(html.unescape(re.sub(r"<[^>]+>", "", h)).split())
def find(pattern, text):
    m = re.search(pattern, text, re.S)
    if not m: sys.exit("not a page from build.py (already restyled?): nothing written for it")
    return m
def label_cells(table):
    """On phones a table's heading row is hidden, so each cell carries its own heading."""
    heads = [html.escape(html.unescape(re.sub(r"<[^>]+>", "", x)), quote=True) for x in re.findall(r"<th[^>]*>(.*?)</th>", table, re.S)]
    def row(r):
        n = iter(heads)
        return re.sub(r"<td>", lambda _: '<td data-l="%s">' % next(n, ""), r.group(0))
    return '<div class="table">' + re.sub(r"<tr>.*?</tr>", row, table, flags=re.S) + "</div>"
def page(slug, src):
    title = find(r"<title>(.*?)</title>", src).group(1)
    draft = re.search(r'<div class="draft">.*?</div>', src, re.S)
    main = find(r"<main>(.*?)</main>", src).group(1)
    label, h1, lede, rest = find(r'^\s*<section class="row first"><div class="lab"><span class="m">(.*?)</span></div><div class="body"><h1>(.*?)</h1><div class="lede">(.*?)</div></div></section>(.*)$', main).groups()
    if slug == "support": big, under, before = f'<p class="big">{label}</p>', f"<h1>{h1}</h1>{lede}", label + h1 + lede + rest
    else: big, under, before = f'<h1 class="big">{TITLES.get(h1, h1)}</h1>', lede, h1 + lede + rest
    rest = re.sub(r"<table>.*?</table>", lambda t: label_cells(t.group(0)), rest, flags=re.S)
    size = " long" if h1.count(" ") > 2 and slug != "support" else ""
    body = f'<section class="first"><div class="lock{size}">{big}{AST}</div><div class="under">{under}</div></section>{rest}'
    if words(body) != words(before): sys.exit(slug + ": words changed, nothing written")
    links = "".join(f'<a href="/{s}.html"{CURRENT if s == slug else NONE}>{s.title()}</a>' for s in ("privacy", "terms", "refunds"))
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>{title}</title>
<link rel="stylesheet" href="/page.css">
</head>
<body>
{draft.group(0) if draft else ""}
<main>
{body}
</main>
<footer id="foot"><span>© 2026 ACW STUDIOS LLC</span><span class="w">Made for movement, art and culture</span><div>{links}<noscript><a href="/">Home</a><a href="/support.html">Support</a></noscript></div></footer>
<div id="veil" hidden></div>
{BUTTON}
<nav id="discs" aria-label="Menu"><a href="/#home">Home</a><a href="/#about">About</a><a href="/#contact">Contact</a><a href="/support.html">Support</a></nav>
<script src="/page.js"></script>
</body>
</html>
'''
done = {}
for slug in ("support", "privacy", "terms", "refunds"):
    f = os.path.join(folder, slug + ".html")
    if os.path.exists(f): done[slug] = page(slug, open(f).read())
if not done: sys.exit("no pages found in " + folder)
for slug, text in done.items(): open(slug + ".html", "w").write(text)
print("restyled", ", ".join(done))
