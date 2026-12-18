#!/bin/bash
# Resolve the changed-file list of a GitHub branch against its review base.
# Usage: fetch-branch-diff.sh <owner> <repo> <head-branch> [base]
# Base resolution: explicit arg > master (if it exists) > default branch.
# Prints JSON to stdout; status messages go to stderr. Read-only.
set -euo pipefail

usage() {
  echo "Usage: $0 <owner> <repo> <head-branch> [base]" >&2
  exit 2
}

[ "$#" -ge 3 ] && [ "$#" -le 4 ] || usage
owner=$1
repo=$2
head=$3
base=${4:-}

for cmd in gh jq; do
  command -v "$cmd" >/dev/null 2>&1 || { echo "error: $cmd is required" >&2; exit 3; }
done

tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT

base_reason="specified by user"
if [ -z "$base" ]; then
  if gh api "repos/$owner/$repo/branches/master" --silent >/dev/null 2>&1; then
    base=master
    base_reason="master exists"
  else
    base=$(gh api "repos/$owner/$repo" --jq .default_branch)
    base_reason="master not found; using default branch"
  fi
fi
echo "comparing $base...$head ($base_reason)" >&2

# --paginate follows the Link header so files beyond the first page are kept;
# --slurp wraps the pages into one array, merged by jq below.
if ! gh api --paginate --slurp "repos/$owner/$repo/compare/$base...$head?per_page=100" >"$tmp" 2>/dev/null; then
  echo "error: compare API failed for $base...$head; try the fallback routes" >&2
  exit 4
fi

# The compare API lists changed files only on the first page, capped at 300
# files for the whole comparison. A count of 300 or more may therefore be
# truncated, so files_truncated is true from 300 on (safe side).
jq --arg base "$base" --arg head "$head" --arg reason "$base_reason" '
  (map(.files // []) | add) as $all
  | .[0] | {
  base_ref: $base,
  head_ref: $head,
  base_reason: $reason,
  status: .status,
  ahead_by: .ahead_by,
  behind_by: .behind_by,
  total_commits: .total_commits,
  files_truncated: (($all | length) >= 300),
  files: [$all[] | {
    filename,
    status,
    previous_filename: (.previous_filename // null),
    additions,
    deletions,
    has_patch: (.patch != null)
  }]
}' "$tmp"
