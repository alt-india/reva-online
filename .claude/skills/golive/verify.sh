#!/usr/bin/env bash
# Check that production serves exactly what this checkout contains.
# Usage: verify.sh public | verify.sh holding
# Read-only GET requests. Never submits an enquiry. Exits 0 only when every
# check passed in one round. Network errors, empty pages and stale pages fail.
set -uo pipefail
die() { echo "STOP: $*" >&2; exit 2; }

want=${1:-}
prod=https://onlinereva.in
base=${BASE_URL:-$prod}        # BASE_URL is for testing this script only
tries=${TRIES:-20}; pause=${PAUSE:-15}
case "$want" in
  public)  flag=True ;;
  holding) flag=False ;;
  *) die "usage: verify.sh public|holding" ;;
esac

cd "$(git rev-parse --show-toplevel)" || die "not in a checkout"
git fetch -q origin || die "could not fetch origin"
[ -z "$(git status --porcelain)" ] || die "checkout is not clean"
[ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)" ] || die "HEAD is not origin/main"
grep -qx "APPROVED_FOR_PUBLIC = $flag" build.py || die "main is not in the $want state"
[ "$base" = "$prod" ] || echo "NOTE: testing $base, not production"

tmp=$(mktemp) || die "no temporary file"
trap 'rm -f "$tmp"' EXIT
failed=0
fail() { echo "  FAIL $*"; failed=1; }

get() {  # path, expected status; no redirect is followed
  local code
  code=$(curl -sS -m 20 -o "$tmp" -w '%{http_code}' "$base$1") || { fail "$1 request failed"; return 1; }
  [ "$code" = "$2" ] || { fail "$1 returned $code, expected $2"; return 1; }
}
same() {  # path, expected status, file whose bytes must be served
  get "$1" "$2" || return
  [ -s "$3" ] && cmp -s "$tmp" "$3" || fail "$1 does not match $3"
}
canonical() {  # reads the page the last get fetched
  grep -qF "<link rel=\"canonical\" href=\"$prod/$1\"" "$tmp" || fail "/$1 canonical is wrong or missing"
}
redirect() {  # host: any redirect status, but it must land on the primary domain
  local got
  got=$(curl -sS -m 20 -o /dev/null -w '%{http_code} %{redirect_url}' "https://$1/mba.html") || { fail "$1 request failed"; return; }
  case "$got" in
    "301 $prod/mba.html"|"302 $prod/mba.html"|"307 $prod/mba.html"|"308 $prod/mba.html") ;;
    *) fail "$1 returned $got" ;;
  esac
}

round() {
  failed=0
  same /robots.txt 200 robots.txt
  if [ "$want" = holding ]; then
    # /api/lead must show the holding page too, so no enquiry can be sent.
    for p in / /index.html /mba.html /mca.html /bba.html /bca.html /sitemap.xml /api/lead /no-such-page; do
      same "$p" 200 holding.html
    done
  else
    same / 200 index.html; canonical ""
    for p in mba mca bba bca; do same "/$p.html" 200 "$p.html"; canonical "$p.html"; done
    for f in sitemap.xml style.css main.js; do same "/$f" 200 "$f"; done
    for f in og-*.jpg; do [ ! -e "$f" ] || same "/$f" 200 "$f"; done
    same /no-such-page 404 404.html
    get /api/lead 405   # a GET is refused before anything is read or sent
  fi
  if [ "$base" = "$prod" ]; then
    for d in www.onlinereva.in onlinereva.com revaonline.in revaonlinemba.in revaonlinemba.com; do redirect "$d"; done
  fi
  return $failed
}

for ((i = 1; i <= tries; i++)); do
  echo "Round $i of $tries, $(date -u +%H:%M:%SZ)"
  if round; then
    echo "VERIFIED: $base is $want and matches $(git rev-parse HEAD)"
    exit 0
  fi
  [ "$i" = "$tries" ] || sleep "$pause"
done
echo "NOT VERIFIED: $base is not confirmed $want" >&2
exit 1
