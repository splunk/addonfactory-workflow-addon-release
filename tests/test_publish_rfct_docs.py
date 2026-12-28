# Copyright 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import base64
import importlib.util
from pathlib import Path

import pytest

ACTION_PATH = Path(__file__).parents[1] / ".github" / "actions" / "publish-rfct-docs" / "publish.py"
SPEC = importlib.util.spec_from_file_location("publish_rfct_docs", ACTION_PATH)
publisher = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(publisher)

REPOSITORY = "splunk/test-addonfactory-repo"
VERSION = "1.2.3"
BRANCH = f"rfct/cim-docs/v{VERSION}"
DESTINATION = f"docs/CIMChanges/{VERSION}/cim-field-changes-review.md"
REVIEWERS = ["alexeisuv", "justin-splunk"]


@pytest.fixture
def configure_publisher(monkeypatch):
    monkeypatch.setenv("RFCT_RUN_ID", "12345")
    monkeypatch.setenv("RFCT_RUN_URL", "https://github.com/splunk/test-addonfactory-repo/actions/runs/12345")


def test_write_report_returns_false_when_report_is_unchanged(tmp_path, monkeypatch):
    report = tmp_path / "cim-field-changes-review.md"
    report.write_text("same report")
    encoded = base64.b64encode(b"same report").decode("ascii")
    calls = []

    def fake_api(method, path, token, payload=None):
        calls.append((method, path, payload))
        return {"content": encoded, "sha": "blob-sha"}

    monkeypatch.setattr(publisher, "api", fake_api)

    assert publisher.write_report(REPOSITORY, BRANCH, report, DESTINATION, "token") is False
    assert [call[0] for call in calls] == ["GET"]


def test_write_report_returns_true_when_it_writes_new_content(tmp_path, monkeypatch):
    report = tmp_path / "cim-field-changes-review.md"
    report.write_text("new report")
    calls = []

    def fake_api(method, path, token, payload=None):
        calls.append((method, path, payload))
        if method == "GET":
            raise publisher.PublishError("GitHub API GET file returned HTTP 404")
        return {}

    monkeypatch.setattr(publisher, "api", fake_api)

    assert publisher.write_report(REPOSITORY, BRANCH, report, DESTINATION, "token") is True
    assert [call[0] for call in calls] == ["GET", "PUT"]


def test_read_inputs_selects_field_changes_review(tmp_path, monkeypatch):
    result_path = tmp_path / "result.json"
    result_path.write_text('{"status": "no-changes", "candidate": {"version": "1.2.3"}}')
    docs = tmp_path / "docs" / "CIMChanges" / VERSION
    docs.mkdir(parents=True)
    (docs / "index.md").write_text("formatter landing page")
    report = docs / "cim-field-changes-review.md"
    report.write_text("field changes")
    monkeypatch.setenv("RFCT_RESULT", str(result_path))
    monkeypatch.setenv("RFCT_DOCS_DIRECTORY", str(tmp_path / "docs"))
    monkeypatch.setenv("RFCT_STATUS", "success")

    _, status, version, selected = publisher.read_inputs()

    assert (status, version, selected) == ("success", VERSION, report)


def test_new_docs_pr_requests_configured_reviewers(monkeypatch, configure_publisher):
    calls = []
    monkeypatch.setattr(publisher, "release_pr", lambda *args: None)
    monkeypatch.setattr(publisher, "report_matches_ref", lambda *args: False)
    monkeypatch.setattr(publisher, "ensure_branch", lambda *args: "head-sha")
    monkeypatch.setattr(publisher, "write_report", lambda *args: True)
    monkeypatch.setattr(publisher, "pr_body", lambda *args: "PR body")

    def fake_api(method, path, token, payload=None):
        calls.append((method, path, payload))
        if method == "POST" and path.endswith("/pulls"):
            return {"number": 17, "html_url": "https://github.com/splunk/test-addonfactory-repo/pull/17"}
        return {}

    monkeypatch.setattr(publisher, "api", fake_api)

    publisher.create_or_update_pr(
        REPOSITORY, VERSION, Path("index.md"), {"app_code_name": "Splunk_TA_test"},
        "ADDON-90823", REVIEWERS, "token",
    )

    requests = [call for call in calls if call[0] == "POST" and "requested_reviewers" in call[1]]
    assert requests == [("POST", "repos/splunk/test-addonfactory-repo/pulls/17/requested_reviewers",
                         {"reviewers": REVIEWERS})]


def test_updated_docs_pr_rerequests_pending_reviewers_and_requests_new_ones(monkeypatch, configure_publisher):
    calls = []
    pull = {"number": 17, "title": "docs(CIM): report [ADDON-90823]", "html_url": "https://example.test/pull/17"}
    monkeypatch.setattr(publisher, "release_pr", lambda *args: pull)
    monkeypatch.setattr(publisher, "ensure_branch", lambda *args: "head-sha")
    monkeypatch.setattr(publisher, "write_report", lambda *args: True)
    monkeypatch.setattr(publisher, "pr_body", lambda *args: "refreshed PR body")

    def fake_api(method, path, token, payload=None):
        calls.append((method, path, payload))
        if method == "GET" and path.endswith("/requested_reviewers"):
            return {"users": [{"login": "alexeisuv"}], "teams": []}
        return {}

    monkeypatch.setattr(publisher, "api", fake_api)

    publisher.create_or_update_pr(
        REPOSITORY, VERSION, Path("index.md"), {"app_code_name": "Splunk_TA_test"},
        "ADDON-90823", REVIEWERS, "token",
    )

    assert ("POST", "repos/splunk/test-addonfactory-repo/pulls/17/requested_reviewers",
            {"reviewers": ["justin-splunk"]}) in calls
    assert ("POST", "repos/splunk/test-addonfactory-repo/pulls/17/requested_reviewers/rerequest",
            {"reviewers": ["alexeisuv"]}) in calls


def test_unchanged_open_docs_pr_does_not_send_reviewer_notifications(monkeypatch, configure_publisher):
    calls = []
    pull = {"number": 17, "title": "docs(CIM): report [ADDON-90823]", "html_url": "https://example.test/pull/17"}
    monkeypatch.setattr(publisher, "release_pr", lambda *args: pull)
    monkeypatch.setattr(publisher, "ensure_branch", lambda *args: "head-sha")
    monkeypatch.setattr(publisher, "write_report", lambda *args: False)
    monkeypatch.setattr(publisher, "pr_body", lambda *args: "refreshed PR body")
    monkeypatch.setattr(publisher, "api", lambda method, path, token, payload=None: calls.append((method, path)))

    publisher.create_or_update_pr(
        REPOSITORY, VERSION, Path("index.md"), {"app_code_name": "Splunk_TA_test"},
        "ADDON-90823", REVIEWERS, "token",
    )

    assert not any("requested_reviewers" in path for _, path in calls)
