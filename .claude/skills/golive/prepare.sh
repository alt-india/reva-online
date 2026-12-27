#!/usr/bin/env bash
# Prepare a visibility change as ONE local commit on a new branch.
# Usage: prepare.sh public | prepare.sh holding
# Never pushes, merges or deploys. Any failure stops it.
set -euo pipefail
die() { echo "STOP: $*" >&2; exit 1; }

case "${1:-}" in
  public)  from=False; to=True;  title="Approved for public release" ;;
  holding) from=True;  to=False; title="Return the site to the holding page" ;;
  *) die "usage: prepare.sh public|holding" ;;
esac

cd "$(git rev-parse --show-toplevel)"
[ -z "$(git status --porcelain)" ] || die "this checkout has uncommitted or untracked files"
git fetch origin
git switch --no-track -c "release/$1-$(date -u +%Y%m%d-%H%M%S)" origin/main

[ "$(grep -c '^APPROVED_FOR_PUBLIC = ' build.py)" = 1 ] || die "expected one switch in build.py"
grep -qx "APPROVED_FOR_PUBLIC = $from" build.py || die "main is not in the state this change starts from"
python3 build.py
[ -z "$(git status --porcelain)" ] || die "main's committed pages do not match its own build"

python3 - "$from" "$to" <<'PY'
import pathlib, sys
f, (a, b) = pathlib.Path("build.py"), sys.argv[1:]
f.write_text(f.read_text().replace(f"\nAPPROVED_FOR_PUBLIC = {a}\n", f"\nAPPROVED_FOR_PUBLIC = {b}\n"))
PY
python3 build.py

# Only these files may change. Pages change only when an analytics ID is set,
# because the snippet is emitted only in the public state.
allowed="build.py robots.txt vercel.json"
if ! grep -qE '^GA4_MEASUREMENT_ID = (""|'"''"')' build.py; then
  allowed="$allowed index.html mba.html mca.html bba.html bca.html 404.html"
fi
changed=$(git status --porcelain | cut -c4-)
for f in $changed; do
  case " $allowed " in *" $f "*) ;; *) die "unexpected change: $f" ;; esac
done
for f in build.py robots.txt vercel.json; do
  printf '%s\n' "$changed" | grep -qx "$f" || die "expected $f to change and it did not"
done

python3 tools/smoke_test.py | tail -1
python3 tools/check_eligibility.py
python3 tools/check_agent_notices.py
# Titles, descriptions, canonicals, structured data and share images. Not needed
# to take the site down, so a missing tool can never block that.
[ "$1" = holding ] || python3 tools/check_seo.py

# $changed is a checked list of plain filenames, so splitting it is safe.
git add -A -- $changed
git commit -m "$title"
[ -z "$(git status --porcelain)" ] || die "files left over after the commit"
git show --stat --format='%nReady for review: %H%n%s' HEAD
