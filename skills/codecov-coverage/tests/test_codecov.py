import contextlib
import io
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import codecov

BASE, HEAD = "a" * 40, "b" * 40
TOKEN = "test-secret-value"


class CoverageTests(unittest.TestCase):
    def args(self, command, *extra):
        return codecov.parser().parse_args([command, "--repo", "yohi/justice", *extra])

    def test_endpoints(self):
        for command, extra, suffix in (
            ("summary", [], "/"),
            ("commit", ["--sha", HEAD], "/totals/?sha=" + HEAD),
            ("file", ["--sha", HEAD, "--path", "src/a #.py"], "/file_report/src/a%20%23.py/?sha=" + HEAD),
            ("pr", ["--pr", "7", "--base", BASE, "--head", HEAD], "/compare/?pullid=7"),
            ("compare", ["--base", BASE, "--head", HEAD], "/compare/?base=" + BASE + "&head=" + HEAD),
        ):
            with self.subTest(command=command):
                self.assertEqual(codecov.endpoint(self.args(command, *extra)),
                                 codecov.API + "yohi/repos/justice" + suffix)

    def test_invalid_inputs(self):
        for argv in (
            ["summary", "--repo", "evil.test/a/b"],
            ["summary", "--repo", "../x"],
            ["commit", "--repo", "a/b", "--sha", "main"],
            ["file", "--repo", "a/b", "--sha", HEAD, "--path", "../x"],
            ["file", "--repo", "a/b", "--sha", HEAD, "--path", "/x"],
            ["pr", "--repo", "a/b", "--pr", "0", "--base", BASE, "--head", HEAD],
        ):
            with self.subTest(argv=argv), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    codecov.parser().parse_args(argv)

    def test_pr_identity_and_pending(self):
        args = self.args("pr", "--pr", "7", "--base", BASE, "--head", HEAD)
        data = {"base_commit": BASE, "head_commit": HEAD, "totals": {"patch": 80}}
        self.assertEqual(codecov.evidence(args, data)["identity"], "RESPONSE_MATCHED")
        for changes, error in (({"head_commit": BASE}, "REVISION_MISMATCH"),
                               ({"base_commit": HEAD}, "REVISION_MISMATCH"),
                               ({"state": "pending"}, "UNAVAILABLE"),
                               ({"totals": None}, "UNAVAILABLE")):
            with self.subTest(changes=changes), self.assertRaises(codecov.Failure) as cm:
                codecov.evidence(args, dict(data, **changes))
            self.assertEqual(cm.exception.code, error)

    def test_commit_request_bound(self):
        args = self.args("commit", "--sha", HEAD)
        self.assertEqual(codecov.evidence(args, {"totals": {"coverage": 0}})["identity"], "REQUEST_BOUND")
        self.assertEqual(codecov.evidence(args, {"commitid": HEAD, "totals": {"coverage": 82.5}})["identity"], "RESPONSE_MATCHED")
        with self.assertRaises(codecov.Failure) as cm:
            codecov.evidence(args, {"commitid": BASE, "totals": {"coverage": 0}})
        self.assertEqual(cm.exception.code, "REVISION_MISMATCH")

    def test_commit_and_file_missing_coverage(self):
        for command in ("commit", "file"):
            extra = ["--path", "src/example.py"] if command == "file" else []
            args = self.args(command, "--sha", HEAD, *extra)
            for data in (
                {"commitid": HEAD}, {"totals": None}, {"totals": {}},
                {"totals": {"coverage": None}}, {"totals": {"coverage": ""}},
                {"totals": {"coverage": False}}, {"totals": {"coverage": -1}},
                {"totals": {"coverage": 101}}, {"totals": {"lines": 10}},
                {"totals": {"coverage": 0}, "state": "pending"},
                {"line_coverage": []}, {"line_coverage": [[1, None]]},
                {"line_coverage": [[1, False]]}, {"line_coverage": [[0, 0]]},
                {"line_coverage": [[1, 3]]}, {"line_coverage": [0]},
            ):
                with self.subTest(command=command, data=data), self.assertRaises(codecov.Failure) as cm:
                    codecov.evidence(args, data)
                self.assertEqual(cm.exception.code, "UNAVAILABLE")

    def test_file_coverage_values_and_revision(self):
        args = self.args("file", "--sha", HEAD, "--path", "src/example.py")
        for data in (
            {"totals": {"coverage": 0}},
            {"totals": {"coverage": 87.5}},
            {"line_coverage": [[1, 0]]},
            {"line_coverage": [[1, 1], [2, 2]], "totals": {"coverage": None}},
        ):
            with self.subTest(data=data):
                self.assertEqual(codecov.evidence(args, data)["identity"], "REQUEST_BOUND")
                self.assertEqual(codecov.evidence(args, dict(data, commit_sha=HEAD))["identity"], "RESPONSE_MATCHED")
                with self.assertRaises(codecov.Failure) as cm:
                    codecov.evidence(args, dict(data, commit_sha=BASE))
                self.assertEqual(cm.exception.code, "REVISION_MISMATCH")

    def test_unavailable_cli_result(self):
        with patch.dict(os.environ, {codecov.TOKEN_ENV: TOKEN}), patch.object(
            codecov, "fetch", return_value={"totals": {}}
        ), contextlib.redirect_stdout(io.StringIO()) as stdout:
            self.assertEqual(codecov.main(["commit", "--repo", "a/b", "--sha", HEAD]), 1)
            self.assertEqual(json.loads(stdout.getvalue()), {"status": "ERROR", "code": "UNAVAILABLE"})

    def test_missing_token_no_network(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(codecov, "fetch") as fetch:
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                self.assertEqual(codecov.main(["summary", "--repo", "a/b"]), 1)
            fetch.assert_not_called()
            self.assertEqual(json.loads(stdout.getvalue())["code"], "TOKEN_MISSING")

    def test_network_and_response_bounds(self):
        args = self.args("summary")
        with patch.object(codecov, "build_opener") as build:
            response = build.return_value.open.return_value.__enter__.return_value
            response.status = 200
            response.read.return_value = b'{"totals":{"coverage":80}}'
            self.assertEqual(codecov.fetch(args, TOKEN)["totals"]["coverage"], 80)
            request = build.return_value.open.call_args.args[0]
            self.assertEqual(request.get_method(), "GET")
            self.assertEqual(request.get_header("Authorization"), "Bearer " + TOKEN)
            self.assertIsNone(codecov.NoRedirect().redirect_request(None, None, 302, "", {}, "https://other.test"))
            self.assertEqual(build.call_args.args[0].proxies, {})
            for body, error in ((b"x" * (codecov.MAX_BYTES + 1), "RESPONSE_TOO_LARGE"),
                                (b"not json", "INVALID_RESPONSE"),
                                (b"{}", "UNAVAILABLE"),
                                (json.dumps({"echo": TOKEN}).encode(), "CREDENTIAL_REFLECTION")):
                response.read.return_value = body
                with self.subTest(error=error), self.assertRaises(codecov.Failure) as cm:
                    codecov.fetch(args, TOKEN)
                self.assertEqual(cm.exception.code, error)
            for status, error in ((302, "REDIRECT_BLOCKED"), (401, "AUTH_FAILED"),
                                  (403, "AUTH_FAILED"), (404, "NOT_FOUND"),
                                  (429, "RATE_LIMITED"), (500, "SERVICE_ERROR")):
                build.return_value.open.side_effect = HTTPError("https://api.codecov.io", status, TOKEN, {}, io.BytesIO(TOKEN.encode()))
                with self.subTest(status=status), self.assertRaises(codecov.Failure) as cm:
                    codecov.fetch(args, TOKEN)
                self.assertEqual(cm.exception.code, error)
            build.return_value.open.side_effect = URLError(TOKEN)
            with self.assertRaises(codecov.Failure) as cm:
                codecov.fetch(args, TOKEN)
            self.assertEqual(cm.exception.code, "NETWORK_ERROR")


if __name__ == "__main__":
    unittest.main()
