#!/usr/bin/env bash
# Prepare a visibility change as ONE local commit on a new branch.
# Usage: prepare.sh public <approved-preview-sha> | prepare.sh holding
# Never pushes, merges or deploys. Any failure stops it.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

case "${1:-} $#" in
  "public 2")  from=False; to=True;  title="Approved for public release" ;;
  "holding 1") from=True;  to=False; title="Return the site to the holding page" ;;
  *) die "usage: prepare.sh public <approved-preview-sha> | prepare.sh holding" ;;
esac
approved=${2:-}

cd "$(git rev-parse --show-toplevel)"
clean "this checkout has uncommitted or untracked files"
git fetch origin || die "could not fetch origin"
[ "$1" = holding ] || approved_preview "$approved"
git switch --no-track -c "release/$1-$(date -u +%Y%m%d-%H%M%S)" origin/main

switch_is HEAD "$from" || die "main is not in the state this change starts from"
python3 build.py
clean "main's committed pages do not match its own build"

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
  allowed="$allowed index.html mba.html mca.html bba.html bca.html about.html admissions.html contact.html 404.html"
fi
changed=$(git status --porcelain) || die "git status failed"
changed=$(cut -c4- <<<"$changed")
for f in $changed; do
  case " $allowed " in *" $f "*) ;; *) die "unexpected change: $f" ;; esac
done
for f in build.py robots.txt vercel.json; do
  grep -qx "$f" <<<"$changed" || die "expected $f to change and it did not"
done

python3 tools/smoke_test.py | tail -1
python3 tools/check_eligibility.py
python3 tools/check_agent_notices.py
# Titles, descriptions, canonicals, structured data and share images. Not needed
# to take the site down, so a missing tool can never block that.
[ "$1" = holding ] || python3 tools/check_seo.py

# $changed is a checked list of plain filenames, so splitting it is safe.
git add -A -- $changed
if [ "$1" = public ]; then
  tree=$(git write-tree) || die "could not record the prepared files"
  same_site "$approved" "$tree" || die "this is not the site that was approved. Differences are listed above"
  git commit -m "$title" -m "Approved-preview: $approved"
else
  git commit -m "$title"
fi
clean "files left over after the commit"
git show --stat --format='%nReady for review: %H%n%B' HEAD
