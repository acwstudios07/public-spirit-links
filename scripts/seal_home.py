"""The homepage (index.html) is written by hand. Its security line only allows the exact style and script in the file,
so run this after every edit:  python3 -I scripts/seal_home.py   (--check only reports, changes nothing)"""
import base64, hashlib, re, sys
src = open("index.html").read()
def sha(s): return "'sha256-%s'" % base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
def all_of(tag): return " ".join(sha(s) for s in re.findall(r"<%s>(.*?)</%s>" % (tag, tag), src, re.S))
csp = "default-src 'none'; style-src %s; font-src 'self'; img-src 'self' data:; script-src %s; base-uri 'none'; form-action 'none'" % (all_of("style"), all_of("script"))
new, n = re.subn(r'(http-equiv="Content-Security-Policy" content=")[^"]*', lambda m: m.group(1) + csp, src)
assert n == 1, "security line not found"
if "--check" in sys.argv: sys.exit(new != src and "index.html changed: run scripts/seal_home.py")
open("index.html", "w").write(new)
print("sealed index.html")
