# Resolving Review Targets from a GitHub Branch URL

## Parse

From `https://github.com/<owner>/<repo>/tree/<branch>` take owner, repo and
the **full** branch name. Branch names may contain `/`
(`feature/foo/bar`); keep everything after `tree/`.

## Base

1. A base the user specified.
2. Otherwise `master`, if it exists in the repository.
3. Otherwise the repository's default branch.

State which base was used and why.

## Routes, in order

Use the bundled helper first. It resolves the base as above and prints JSON
(`base_ref`, `head_ref`, `status`, `ahead_by`, `behind_by`, `total_commits`,
`files[]` with `filename`, `status`, `previous_filename`, `additions`,
`deletions`, `has_patch`):

```bash
bash "$SKILL_DIR/scripts/fetch-branch-diff.sh" <owner> <repo> <head-branch> [base]
```

`SKILL_DIR` is the directory containing this skill's `SKILL.md`. The script
requires an authenticated `gh` CLI and `jq`.

If it fails, try in order:

1. `gh api "repos/<owner>/<repo>/compare/<base>...<head>"`
2. `https://github.com/<owner>/<repo>/compare/<base>...<head>.diff`
3. A local clone, if the working directory is that repository:
   `git diff --name-status <base>...<head>` (read-only; the harness's git
   policy still applies)
4. Compare contents of both refs file by file.

If every route fails, report `master との差分を検証不能` (or the base actually
attempted) and stop target resolution. Do not guess.

## Reading full documents

The diff `patch` can be truncated or absent. Always read the full head-side
document:

```bash
gh api "repos/<owner>/<repo>/contents/<path>?ref=<head>" --jq .content | base64 -d
```

URL-encode `<head>` if it contains characters other than `/`, letters,
digits, `-`, `_`, `.`. For renamed files, read `previous_filename` at the
base ref when the old version matters. For binary or unreadable files, report
the reason; never fabricate content.

## Target scope

- Review targets: added, modified, renamed documents in the diff (design
  docs, plans, other review documents).
- Removed documents: only as evidence when the removal breaks spec, plan or
  traceability.
- Everything else: evidence only, never a review or edit target.
