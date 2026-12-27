# Shared by prepare.sh, merge.sh and verify.sh. Source it; do not run it.
die() { echo "STOP: $*" >&2; exit 1; }

clean() {  # message; a git status that fails is never taken as clean
  local s
  s=$(git status --porcelain) || die "git status failed, so the checkout cannot be trusted"
  [ -z "$s" ] || die "$1"
}

is_commit() {  # a full SHA only, so a branch name cannot move under us
  [[ "$1" =~ ^[0-9a-f]{40}$ ]] || die "'$1' is not a full 40-character commit SHA"
  git cat-file -e "$1^{commit}" || die "commit $1 was not found"
}

switch_is() {  # commit, True|False
  local src
  src=$(git show "$1:build.py") || die "could not read build.py at $1"
  [ "$(grep -c '^APPROVED_FOR_PUBLIC = ' <<<"$src")" = 1 ] && grep -qx "APPROVED_FOR_PUBLIC = $2" <<<"$src"
}

# Everything the site is built from or serves. Only the internal files that
# .vercelignore keeps off the site are left out.
site_paths=(. ':(exclude)docs' ':(exclude).claude' ':(exclude).github' ':(exclude)tools' ':(exclude,glob)**/*.md')
same_site() {  # two commits or trees; compares contents, not file names
  local rc=0
  git diff-tree -r --quiet "$1" "$2" -- "${site_paths[@]}" || rc=$?
  [ "$rc" = 0 ] && return 0
  [ "$rc" = 1 ] && git diff-tree -r --stat "$1" "$2" -- "${site_paths[@]}" >&2
  return 1
}

approved_preview() {  # the approved commit must be a public build from review
  is_commit "$1"
  git merge-base --is-ancestor "$1" origin/review || die "$1 was never on the review branch"
  switch_is "$1" True || die "$1 is not a public build"
}
