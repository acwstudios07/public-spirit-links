"""Builds 404.html and index.html in the approved look, taking the style, header and footer from support.html.
GitHub Pages shows 404.html for every /coach/... and /invite/... address, so its links and font use paths from the root.
Run: python3 -I scripts/make_fallback.py   (from the repo root)"""
import base64, hashlib, re
src = open("support.html").read()
css = re.search(r"<style>(.*?)</style>", src, re.S).group(1).replace('url("fonts/', 'url("/fonts/')
header = re.search(r'<header class="row top">.*?</header>', src, re.S).group(0)
footer = re.search(r'<footer class="row foot">.*?</footer>', src, re.S).group(0)
def rooted(h):
    h = re.sub(r'href="(support|privacy|terms|refunds)\.html"', r'href="/\1.html"', h)
    return h.replace(' class="m on" aria-current="page"', ' class="m"')
header, footer = rooted(header), rooted(footer)
def sha(s): return base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
JS = """
// Shows nothing from the link. It only turns /coach/<slug> or /invite/<token> into the app's own
// link, with the app's rules.
(function () {
  var p = location.pathname, m;
  var a = document.getElementById("open");
  if ((m = p.match(/^\\/coach\\/([A-Za-z0-9_-]{1,100})\\/?$/))) a.href = "publicspirit://coach/" + m[1];
  else if ((m = p.match(/^\\/invite\\/([A-Za-z0-9_-]{1,200})\\/?$/))) a.href = "publicspirit://invite/" + m[1];
  else { document.getElementById("what").textContent = "This page doesn't exist."; document.getElementById("app").hidden = true; }
})();
"""
def page(title, label, h1, lede, js=""):
    csp = "default-src 'none'; style-src 'sha256-%s'; font-src 'self'; img-src 'self' data:" % sha(css)
    if js: csp += "; script-src 'sha256-%s'" % sha(js)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta name="robots" content="noindex">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<title>{title}</title>
<style>{css}</style>
</head>
<body>
<div class="page">
{header}
<main>
<section class="row first"><div class="lab"><span class="m">{label}</span></div><div class="body">{h1}<div class="lede">{lede}</div></div></section>
</main>
{footer}
</div>
{"<script>"+js+"</script>" if js else ""}
</body>
</html>
'''
open("404.html", "w").write(page("Public Spirit", "Link",
    '<h1 id="what">This link opens in the Public Spirit app on iPhone.</h1>',
    '<div id="app"><p>Have the app? <a id="open" href="publicspirit://">Open it in the app</a>.</p><p>Public Spirit is coming soon to the App Store.</p></div>', JS))
open("index.html", "w").write(page("Public Spirit", "Public Spirit",
    '<h1>Public Spirit is coming soon to the App Store.</h1>',
    '<p>Questions? See <a href="/support.html">Support</a>.</p>'))
print("built 404.html, index.html")
