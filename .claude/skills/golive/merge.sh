#!/usr/bin/env bash
# Merge a reviewed visibility change. THIS CHANGES THE LIVE SITE.
# Usage: merge.sh public <pr> <reviewed-sha> <approved-preview-sha>
#        merge.sh holding <pr> <reviewed-sha>
# Nothing is merged unless every check passes. GitHub cannot lock main while a
# pull request merges, so the merged result is compared again afterwards.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

case "${1:-} $#" in
  "public 4")  flag=True ;;
  "holding 3") flag=False ;;
  *) die "usage: merge.sh public <pr> <reviewed-sha> <approved-preview-sha> | merge.sh holding <pr> <reviewed-sha>" ;;
esac
pr=$2; reviewed=$3; approved=${4:-}

none_open() {  # control label; covers issues and pull requests
  local found
  found=$(gh api --paginate "repos/{owner}/{repo}/issues?state=open&labels=$1" --jq '.[].number') ||
    die "could not look up $1"
  [ -z "$found" ] || die "open $1:" $found
}

cd "$(git rev-parse --show-toplevel)"
gh pr checks "$pr" --watch --fail-fast || die "checks did not all pass"
states=$(gh pr checks "$pr" --json name,state --jq '.[] | .name + "=" + .state') || die "could not read the checks"
for c in static-checks verify-generated-output Vercel; do
  grep -qxF "$c=SUCCESS" <<<"$states" || die "check $c is missing or did not pass"
done

git fetch origin || die "could not fetch origin"
is_commit "$reviewed"
switch_is "$reviewed" "$flag" || die "$reviewed is not in the $1 state"
if [ "$1" = public ]; then
  approved_preview "$approved"
  same_site "$approved" "$reviewed" || die "the reviewed commit is not the site that was approved"
  # The canonical domain must serve the site itself, or every page would point at a redirect.
  code=$(curl -sS -m 20 -o /dev/null -w '%{http_code}' https://revaonline.in/) || die "could not reach revaonline.in"
  [ "$code" = 200 ] || die "revaonline.in returned $code, expected 200. Make it the main domain in Vercel first (SKILL.md)"
fi
[ "$(git rev-parse "$reviewed^")" = "$(git rev-parse origin/main)" ] ||
  die "main has moved, or this is not one commit on top of it. Start again from prepare.sh"
now=$(gh pr view "$pr" --json state,baseRefName,headRefOid --jq '.state + " " + .baseRefName + " " + .headRefOid') ||
  die "could not read pull request $pr"
[ "$now" = "OPEN main $reviewed" ] || die "pull request $pr is '$now', expected 'OPEN main $reviewed'"
none_open ceo:hold
none_open ceo:cancel

after() {  # from here on the live site may already have changed
  echo "STOP: $*" >&2
  echo "The merge may already be live. Check the pull request and the site now." >&2
  echo "If anything unapproved is public, take the site down (SKILL.md, 'Take it down')." >&2
  exit 3
}
gh pr merge "$pr" --squash --match-head-commit "$reviewed" || after "the merge command failed"
merged=$(gh pr view "$pr" --json state,mergeCommit --jq 'select(.state == "MERGED") | .mergeCommit.oid') || after "could not read the merge"
[ -n "$merged" ] || after "GitHub does not report the pull request as merged"
git fetch origin || after "could not fetch the merge"
git merge-base --is-ancestor "$merged" origin/main || after "$merged is not on main"
same_site "$reviewed" "$merged" || after "main moved during the merge: the merged site is not what was reviewed"
same_site "$reviewed" origin/main || after "main has changed again since the merge"
echo "MERGED: $merged has exactly the reviewed site. Not yet verified on production."
echo "Next: .claude/skills/golive/verify.sh $1$([ "$1" = holding ] || echo " $merged")"
