#!/usr/bin/env bash
# Check that production serves the files in one commit.
# Usage: verify.sh public <merge-sha>        the SHA merge.sh printed
#        verify.sh holding [expected-sha]    (default: origin/main)
# Public: main must be exactly merge-sha from start to finish, so a later change
# can never be taken for the approved one. Holding: give expected-sha only after a
# Vercel rollback, when production is meant to differ from main.
# Read-only GET requests: it never submits an enquiry. Exits 0 only when every
# check passed in one round. Network errors, empty and stale pages fail.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh" || exit 1

want=${1:-}
prod=https://revaonline.in
base=${BASE_URL:-$prod}        # BASE_URL is for testing this script only
tries=${TRIES:-20}; pause=${PAUSE:-15}
case "$want $#" in
  "public 2")  flag=True;  follow_main=yes ;;
  "holding 1") flag=False; follow_main=yes ;;
  "holding 2") flag=False; follow_main=no ;;
  *) die "usage: verify.sh public <merge-sha> | verify.sh holding [expected-sha]" ;;
esac

repo=$(git rev-parse --show-toplevel) && cd "$repo" || die "not in a checkout"
read_main() {
  git -C "$repo" fetch -q origin || die "could not fetch origin"
  main=$(git -C "$repo" rev-parse origin/main) || die "origin/main was not found"
}
main_unmoved() {
  read_main
  [ "$follow_main" = no ] || [ "$main" = "$expected" ] ||
    die "NOT VERIFIED: main is at $main, expected $expected. Do not rerun with the newer SHA. See SKILL.md"
}
read_main
if [ $# = 2 ]; then expected=$2; else expected=$main; fi
is_commit "$expected"
main_unmoved
switch_is "$expected" "$flag" || die "$expected is not in the $want state"
[ "$base" = "$prod" ] || echo "NOTE: testing $base, not production"

# Compare with the commit itself, so the state of this checkout does not matter.
dir=$(mktemp -d) || die "no temporary directory"
trap 'rm -rf "$dir"' EXIT
tmp=$dir/response
mkdir "$dir/site" && git archive "$expected" | tar -x -C "$dir/site" && cd "$dir/site" ||
  die "could not read the files in $expected"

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
    # A GET cannot show what a POST would do. Enquiries are blocked by the routes
    # in vercel.json, which ignore the method. No POST is ever sent from here.
    for p in / /index.html /mba.html /mca.html /bba.html /bca.html /about.html /admissions.html /contact.html /sitemap.xml /api/lead /no-such-page; do
      same "$p" 200 holding.html
    done
  else
    same / 200 index.html; canonical ""
    for p in mba mca bba bca about admissions contact; do same "/$p.html" 200 "$p.html"; canonical "$p.html"; done
    for f in sitemap.xml style.css main.js; do same "/$f" 200 "$f"; done
    for f in og-*.jpg; do [ ! -e "$f" ] || same "/$f" 200 "$f"; done
    same /no-such-page 404 404.html
    get /api/lead 405   # a GET is refused before anything is read or sent
  fi
  if [ "$base" = "$prod" ]; then
    for d in www.revaonline.in onlinereva.in www.onlinereva.in onlinereva.com revaonlinemba.in revaonlinemba.com; do redirect "$d"; done
  fi
  return $failed
}

for ((i = 1; i <= tries; i++)); do
  echo "Round $i of $tries, $(date -u +%H:%M:%SZ)"
  round; result=$?
  main_unmoved   # again after the requests, and before any success is reported
  if [ "$result" = 0 ]; then
    echo "VERIFIED: every GET check on $base matched the $want files in $expected"
    echo "Not shown by this: which deployment is serving. Vercel's Production Deployment"
    echo "tile must show commit $expected"
    [ "$expected" = "$main" ] ||
      echo "NOT FINISHED: main is at $main, which is not what was checked. See rollback.md."
    exit 0
  fi
  [ "$i" = "$tries" ] || sleep "$pause"
done
echo "NOT VERIFIED: $base is not confirmed $want" >&2
exit 1
