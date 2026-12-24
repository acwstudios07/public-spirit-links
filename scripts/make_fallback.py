"""Builds 404.html, the page GitHub Pages shows for every /coach/... and /invite/... address (and any wrong one).
It opens like the app: the name, the asterisk, one line, one button. Look: page.css and page.js. Words and link rules: here.
It never touches index.html: that is the homepage, written by hand (see scripts/seal_home.py).
Run: python3 -I scripts/make_fallback.py   (from the repo root)"""
import base64, hashlib, re
home = open("index.html").read()
AST = re.search(r'<svg id="ast".*?</svg>', home).group(0)
BUTTON = re.search(r'<button id="pt".*?</button>', home).group(0).replace("<button ", "<button hidden ", 1)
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
CSP = "default-src 'none'; style-src 'self'; script-src 'self' 'sha256-%s'; font-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'" % base64.b64encode(hashlib.sha256(JS.encode()).digest()).decode()
open("404.html", "w").write(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta name="robots" content="noindex">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>Public Spirit</title>
<link rel="stylesheet" href="/page.css">
</head>
<body class="entry">
<main>
<div class="lock"><p class="big">Public<br>Spirit</p>{AST}</div>
<div class="say">
<h1 id="what">This link opens in the Public Spirit app on iPhone.</h1>
<div id="app"><p>Have the app? <a id="open" class="pill" href="publicspirit://">Open it in the app</a></p><p>Public Spirit is coming soon to the App Store.</p></div>
</div>
</main>
<footer id="foot"><span>© 2026 ACW STUDIOS LLC</span><span class="w">Made for movement, art and culture</span><div><a href="/privacy.html">Privacy</a><a href="/terms.html">Terms</a><a href="/refunds.html">Refunds</a><noscript><a href="/">Home</a><a href="/support.html">Support</a></noscript></div></footer>
<div id="veil" hidden></div>
{BUTTON}
<nav id="discs" aria-label="Menu"><a href="/#home">Home</a><a href="/#about">About</a><a href="/#contact">Contact</a><a href="/support.html">Support</a></nav>
<script>{JS}</script>
<script src="/page.js"></script>
</body>
</html>
''')
print("built 404.html")
