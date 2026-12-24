#!/bin/sh
# Self-check for the link site. Usage: scripts/check.sh [--allow-placeholder] [https://host]
set -eu
ALLOW=; if [ "${1:-}" = "--allow-placeholder" ]; then ALLOW=1; shift; fi
cd "$(dirname "$0")/.."
F=.well-known/apple-app-site-association
fail() { echo "FAIL: $*"; exit 1; }
[ -f .nojekyll ] || fail ".nojekyll missing"
[ "$(cat CNAME)" = "links.acw.studio" ] || fail "CNAME is not links.acw.studio"
python3 - "$F" <<'PY' || fail "association file is wrong"
import json, re, sys
d = json.load(open(sys.argv[1]))
det = d["applinks"]["details"]
assert len(det) == 1
ids = det[0]["appIDs"]
assert all(re.fullmatch(r"(TEAMID|[A-Z0-9]{10})\.studio\.acw\.publicspirit", i) for i in ids), ids
paths = sorted(c["/"] for c in det[0]["components"])
assert paths == ["/coach/*", "/invite/*"], paths
PY
if grep -q TEAMID "$F"; then
  [ -n "$ALLOW" ] || fail "Team ID still a placeholder"
  echo "note: Team ID still a placeholder"
fi
grep -Eq "<(link|img|iframe|script)[^>]+(src|href)=[\"']?(https?:)?//" *.html && fail "outside file loaded" || true
grep -q innerHTML 404.html && fail "page writes HTML from the address" || true
python3 - <<'PY2' || fail "a page links to a file that isn't here"
import glob, re, os
bad = []
for f in glob.glob("*.html"):
    t = open(f).read()
    for u in re.findall(r'(?:href|src)="([^"#:]+)"', t) + re.findall(r'url\("([^"]+)"\)', t):
        if u != "/" and not os.path.exists(u.lstrip("/")): bad.append(f + " -> " + u)
    if f == "404.html":
        bad += [f + " -> relative " + u for u in re.findall(r'(?:href|src)="([^"/#:][^":]*)"', t)]
        bad += [f + " -> relative font" for u in re.findall(r'url\("([^"/][^"]*)"\)', t)]
print("\n".join(bad)); assert not bad
PY2
G=$(mktemp -d); cp index.html "$G/"; ( cd "$G" && python3 -I "$OLDPWD/scripts/make_fallback.py" >/dev/null )
cmp -s "$G/404.html" 404.html || fail "404.html edited by hand: run scripts/make_fallback.py"
cmp -s "$G/index.html" index.html || fail "make_fallback.py must not write index.html, that is the homepage"
python3 -I scripts/seal_home.py --check || fail "homepage security line is out of date"
rm -rf "$G"
if [ $# -ge 1 ]; then
  H="$1"; T=$(mktemp)
  R=$(curl -sS -o "$T" -w '%{http_code} %{content_type}' "$H/$F")
  echo "apple file: $R (content type shown for information; Apple doesn't require one)"
  [ "${R%% *}" = 200 ] || fail "apple file must answer 200 with no redirect"
  python3 -c 'import json,sys; json.load(open(sys.argv[1]))' "$T" || fail "apple file served is not JSON"
  C=$(curl -sS -o "$T" -w '%{http_code}' "$H/invite/abc")
  grep -q "opens in the Public Spirit app" "$T" || fail "invite page missing (status $C)"
  echo "invite page: status $C, fallback shown"
  for P in index support privacy terms refunds; do
    U="$H/$P.html"; [ "$P" = index ] && U="$H/"
    C=$(curl -sS -o "$T" -w '%{http_code}' "$U")
    [ "$C" = 200 ] || fail "$U answered $C"
    cmp -s "$T" "$P.html" || fail "$U is not the copy in this folder"
    echo "$U: 200, same as this folder"
  done
fi
echo "OK"
