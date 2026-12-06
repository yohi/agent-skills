#!/usr/bin/env python3
"""Bounded, read-only client for Codecov's GitHub REST API v2."""
import argparse
from datetime import datetime, timezone
import http.client
import json
import os
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

API = "https://api.codecov.io/api/v2/github/"
MAX_BYTES = 8 * 1024 * 1024
TIMEOUT = 20
TOKEN_ENV = "CODECOV_API_TOKEN"


class Failure(Exception):
    def __init__(self, code):
        self.code = code


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def repository(value):
    parts = value.split("/")
    if len(parts) != 2 or any(
        not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", part)
        or part in (".", "..") for part in parts
    ):
        raise argparse.ArgumentTypeError("expected GitHub owner/repo")
    return value


def sha(value):
    if not re.fullmatch(r"[0-9a-fA-F]{40}", value):
        raise argparse.ArgumentTypeError("expected full 40-character Git SHA")
    return value.lower()


def file_path(value):
    if (not value or len(value) > 4096 or "\\" in value
            or any(ord(c) < 32 or ord(c) == 127 for c in value)
            or any(p in ("", ".", "..") for p in value.split("/"))):
        raise argparse.ArgumentTypeError("expected repository-relative file path")
    return value


def pull_number(value):
    if not re.fullmatch(r"[1-9][0-9]{0,9}", value):
        raise argparse.ArgumentTypeError("expected positive PR number")
    return int(value)


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("summary", "commit", "file", "pr", "compare"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--repo", required=True, type=repository)
        if name in ("commit", "file"):
            cmd.add_argument("--sha", required=True, type=sha)
        if name == "file":
            cmd.add_argument("--path", required=True, type=file_path)
        if name in ("pr", "compare"):
            cmd.add_argument("--base", required=True, type=sha)
            cmd.add_argument("--head", required=True, type=sha)
        if name == "pr":
            cmd.add_argument("--pr", required=True, type=pull_number)
    return p


def endpoint(args):
    owner, repo = args.repo.split("/")
    url = API + quote(owner, safe="") + "/repos/" + quote(repo, safe="") + "/"
    query = {}
    if args.command == "commit":
        url += "totals/"
        query = {"sha": args.sha}
    elif args.command == "file":
        url += "file_report/" + quote(args.path, safe="/") + "/"
        query = {"sha": args.sha}
    elif args.command == "pr":
        url += "compare/"
        query = {"pullid": args.pr}
    elif args.command == "compare":
        url += "compare/"
        query = {"base": args.base, "head": args.head}
    return url + ("?" + urlencode(query) if query else "")


def token_from_env():
    token = os.environ.get(TOKEN_ENV, "")
    if not token:
        raise Failure("TOKEN_MISSING")
    if len(token) > 4096 or not re.fullmatch(r"[A-Za-z0-9._~+/\-=]+", token):
        raise Failure("TOKEN_INVALID")
    return token


def fetch(args, token):
    request = Request(endpoint(args), method="GET", headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/json",
        "User-Agent": "agent-skills-codecov/1",
    })
    # No automatic proxy discovery or redirects: keep credentials at the fixed origin.
    opener = build_opener(ProxyHandler({}), NoRedirect())
    try:
        with opener.open(request, timeout=TIMEOUT) as response:
            if response.status != 200:
                raise Failure("SERVICE_ERROR")
            raw = response.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                raise Failure("RESPONSE_TOO_LARGE")
    except HTTPError as exc:
        code = exc.code
        exc.close()
        raise Failure({
            401: "AUTH_FAILED", 403: "AUTH_FAILED", 404: "NOT_FOUND",
            429: "RATE_LIMITED",
        }.get(code, "REDIRECT_BLOCKED" if 300 <= code < 400 else "SERVICE_ERROR")) from None
    except (URLError, OSError, http.client.HTTPException) as exc:
        raise Failure("NETWORK_ERROR") from None
    try:
        data = json.loads(raw)
        if not isinstance(data, dict) or not data:
            raise Failure("UNAVAILABLE")
        # Refuse a response that reflects the actual credential; never log error bodies.
        if token in json.dumps(data, ensure_ascii=True, allow_nan=False):
            raise Failure("CREDENTIAL_REFLECTION")
    except (ValueError, UnicodeError, RecursionError):
        raise Failure("INVALID_RESPONSE") from None
    return data


def has_coverage(data, command):
    totals = data.get("totals")
    coverage = totals.get("coverage") if isinstance(totals, dict) else None
    # The v2 ReportTotals coverage field is a percentage, including zero.
    if type(coverage) in (int, float) and 0 <= coverage <= 100:
        return True
    if command == "file":
        # FileReport also carries [line number, status] pairs (0/1/2).
        lines = data.get("line_coverage")
        return isinstance(lines, list) and any(
            isinstance(entry, list) and len(entry) == 2
            and type(entry[0]) is int and entry[0] > 0
            and type(entry[1]) is int and entry[1] in (0, 1, 2)
            for entry in lines
        )
    return False


def evidence(args, data):
    scope = {"repository": args.repo, "command": args.command}
    if args.command in ("pr", "compare"):
        scope.update(base=args.base, head=args.head)
        if args.command == "pr":
            scope["pr"] = args.pr
        if data.get("base_commit") != args.base or data.get("head_commit") != args.head:
            raise Failure("REVISION_MISMATCH")
        if data.get("state") == "pending" or not isinstance(data.get("totals"), dict) or not data["totals"]:
            raise Failure("UNAVAILABLE")
        identity = "RESPONSE_MATCHED"
    elif args.command in ("commit", "file"):
        scope["sha"] = args.sha
        if args.command == "file":
            scope["path"] = args.path
        revision_fields = ("commitid", "commit_sha") if args.command == "file" else ("commitid",)
        if any(key in data and data[key] != args.sha for key in revision_fields):
            raise Failure("REVISION_MISMATCH")
        if data.get("state") == "pending" or not has_coverage(data, args.command):
            raise Failure("UNAVAILABLE")
        identity = "RESPONSE_MATCHED" if any(data.get(key) == args.sha for key in revision_fields) else "REQUEST_BOUND"
    else:
        identity = "UNPINNED_OVERVIEW"
    return {
        "status": "RETRIEVED",
        "identity": identity,
        "scope": scope,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "data": data,
    }


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        token = token_from_env()
        result = evidence(args, fetch(args, token))
        output = json.dumps(result, ensure_ascii=True, allow_nan=False)
        if token in output:
            raise Failure("CREDENTIAL_REFLECTION")
    except Failure as exc:
        print(json.dumps({"status": "ERROR", "code": exc.code}))
        return 1
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
