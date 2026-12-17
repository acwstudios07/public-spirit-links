#!/bin/sh
# Self-check for the link site. Usage: scripts/check.sh [--allow-placeholder] [https://host]
set -eu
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
  [ "${1:-}" = "--allow-placeholder" ] || fail "Team ID still a placeholder"
  echo "note: Team ID still a placeholder"
  shift || true
fi
grep -Eq '<(link|img|iframe)[^>]+(src|href)="https?:' 404.html index.html && fail "outside file loaded" || true
grep -q innerHTML 404.html && fail "page writes HTML from the address" || true
if [ $# -ge 1 ]; then
  H="$1"
  curl -sS -o /dev/null -w '%{http_code} %{content_type} redirects=%{num_redirects}\n' "$H/$F"
  curl -sS -o /dev/null -w 'invite page: %{http_code}\n' "$H/invite/abc"
fi
echo "OK"
