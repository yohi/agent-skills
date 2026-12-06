# API and evidence contract

Official [authentication](https://docs.codecov.com/reference/overview):
use a personal API access token (not the CI upload token). Provision it via
an approved secret manager or environment mechanism before invoking the helper.
The helper accepts only CODECOV_API_TOKEN, never a token argument or URL.
HTTPS origin is fixed to api.codecov.io; GET only, TLS verification by Python's
default SSL context, no proxy discovery, redirects, automatic retries or pagination.
Each response is limited to 8 MiB and socket operations have a 20-second timeout.
This is a client restriction, not a sandbox or a guarantee of token scope.
The caller is responsible for authorizing read access to the requested repository.

## Endpoints

All paths are relative to /api/v2/github/{owner}/repos/{repo}/.

| Command | Endpoint | Identity |
|---|---|---|
| summary | [repository detail](https://docs.codecov.com/reference/repos_retrieve) | Unpinned overview |
| commit | [totals/](https://docs.codecov.com/reference/repos_totals_retrieve)?sha=SHA | Exact request |
| file | [file_report/{path}/](https://docs.codecov.com/reference/repos_file_report_retrieve)?sha=SHA | Exact request |
| pr | [compare/](https://docs.codecov.com/reference/repos_compare_retrieve)?pullid=N | Returned base_commit and head_commit must match |
| compare | [compare/](https://docs.codecov.com/reference/repos_compare_retrieve)?base=SHA&head=SHA | Returned base_commit and head_commit must match |

PR comparisons may use a merge base rather than the current target branch head.
Establish the intended pair from GitHub/Git; never accept a different pair
silently. Compare-by-SHA is a separate query, not proof of PR decoration.
The API comparison contract documents totals; use explicit non-null fields
and do not treat the deprecated diff count as patch coverage.
File/commit queries may lack an echoed SHA; REQUEST_BOUND is not independent
verification. A response with unknown schema or no coverage values is not
adoptable as a coverage finding. For line evidence, consult the official
[file report](https://docs.codecov.com/reference/repos_file_report_retrieve)
and [report](https://docs.codecov.com/reference/repos_report_retrieve) definitions
and match the lines to the exact Git diff. Do not equate line status codes with
hit counts or assume absence means covered. Keep raw response private as needed.

## Evidence interpretation

RETRIEVED denotes successful retrieval only; RESPONSE_MATCHED denotes matching
returned revision identifiers, not freshness or completeness. A missing report,
null metrics, pending calculation, stale head, incomplete flags/carryforward,
untracked files, or ambiguous baseline must be disclosed. Never classify them
as a failed or passing quality gate. Use existing repository thresholds; do not
install the shared policy automatically. The central CI integration is in
[yohi/.github](https://github.com/yohi/.github); deployment is outside this skill.

## Errors

Argument errors exit 2 (argparse stderr). Retrieval/identity errors exit 1 with
a JSON code on stdout. HTTP error bodies and exception text are suppressed.
No local files are written. The helper makes a single request per invocation.
