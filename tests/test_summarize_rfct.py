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

"""Tests for the GitHub Actions RFCT summary renderer."""

import importlib.util
import json
from pathlib import Path
import sys

MODULE_PATH = Path(__file__).parents[1] / ".github" / "actions" / "summarize-rfct" / "summarize_rfct.py"
SPEC = importlib.util.spec_from_file_location("summarize_rfct", MODULE_PATH)
summary = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(summary)


def result(status="changes"):
    return {
        "status": status,
        "app_code_name": "Splunk_TA_example",
        "baseline": {"version": "1.2.3"},
        "candidate": {"version": "1.3.0"},
        "run": {"repository": "splunk/example", "id": "42", "attempt": 2, "event_name": "push"},
        "reason": "",
    }


def report(changes=True):
    return {
        "config": {
            "latest_splunk_instance": {"apps": [{"name": "Splunk_TA_example", "version": "1.3.0"}]},
            "other_splunk_instances": [{"apps": [{"name": "Splunk_TA_example", "version": "1.2.3"}]}],
            "queries": [{"name": "access_combined", "sourcetype": ["access_combined"]}],
        },
        "reports": [[{
            "summary": {
                "Total Events in Latest": 2,
                "Total Events in Other": 2,
                "Matched by Event Key": 2,
                "Mismatched by Event Key": 0,
                "Fully Matched Events": 1 if changes else 2,
                "Removed Field Events": 0,
                "Modified Field Value Events": 1 if changes else 0,
                "New Field Events": 0,
            },
            "summary_field_changes": {"deleted": [], "modified": ["user|name"], "new": []} if changes
            else {"deleted": [], "modified": [], "new": []},
            "cim_data_model_changes": [{"field": "user|name", "data_model": "Authentication", "cim_tag": "authentication"}] if changes else [],
            "diffs": [{
                "event_key": ["event-1"],
                "diff_signature": {"deleted": [], "modified": ["user|name"], "new": []},
                "event_base": {"eventtype": "Authentication", "user|name": ["before|value"], "tag::authentication": ["authentication"]},
                "event_latest": {"eventtype": "Authentication", "user|name": ["after [value](url)\n## forged"], "tag::authentication": ["authentication"]},
            }] if changes else [],
        }]],
    }


def render(result_doc, report_doc):
    return summary.render_summary(
        result_doc,
        report_doc,
        repository="splunk/example",
        run_id="42",
        run_attempt="2",
        run_url="https://github.com/splunk/example/actions/runs/42",
        artifact_name="rfct-cim-changes-42-2",
    )


def test_changes_summary_includes_release_identity_diff_values_and_artifact_link():
    text, status = render(result(), report())
    assert status == "changes"
    assert "Splunk\\_TA\\_example" in text
    assert "1.2.3" in text
    assert "1.3.0" in text
    assert "access\\_combined" in text
    assert "user\\|name" in text
    assert "before\\|value" in text
    assert r"after \[value\]\(url\) \#\# forged" in text
    assert "authentication" in text
    assert "Authentication" in text
    assert "event-1" not in text
    assert "data models: Authentication" in text
    assert "[`rfct-cim-changes-42-2`](https://github.com/splunk/example/actions/runs/42#artifacts)" in text


def test_no_changes_is_explicit():
    text, status = render(result("no-changes"), report(False))
    assert status == "no-changes"
    assert "**No changes detected.**" in text
    assert "### Detected field changes" not in text


def test_failed_result_stays_failed_without_report():
    failed = result("failed")
    failed["reason"] = "argo-execution-incomplete"
    text, status = render(failed, {})
    assert status == "failed"
    assert "**Comparison failed.**" in text
    assert "argo\\-execution\\-incomplete" in text
    assert "**No changes detected.**" not in text


def test_missing_or_malformed_report_makes_successful_status_incomplete():
    for invalid in ({}, {"config": {}, "reports": []}, None):
        text, status = render(result("changes"), invalid)
        assert status == "incomplete"
        assert "**Comparison details are incomplete.**" in text
        assert "not a success" in text


def test_report_version_and_outcome_mismatch_are_incomplete():
    wrong_version = report()
    wrong_version["config"]["latest_splunk_instance"]["apps"][0]["version"] = "9.9.9"
    text, status = render(result(), wrong_version)
    assert status == "incomplete"
    assert "versions do not match" in text

    changed_report = report(True)
    text, status = render(result("no-changes"), changed_report)
    assert status == "incomplete"
    assert "reports no changes" in text


def test_markdown_sensitive_and_credential_fields_are_safe():
    doc = report()
    comparison = doc["reports"][0][0]
    comparison["summary_field_changes"]["new"] = ["api_key"]
    comparison["summary"]["New Field Events"] = 1
    comparison["diffs"][0]["diff_signature"]["new"] = ["api_key"]
    comparison["diffs"][0]["event_base"]["api_key"] = ["credential=oldsecret"]
    comparison["diffs"][0]["event_latest"]["api_key"] = ["credential=newsecret"]
    text, status = render(result(), doc)
    assert status == "changes"
    assert "oldsecret" not in text
    assert "newsecret" not in text
    assert "credential" not in text
    assert "\\|" in text
    assert "\\[value\\]" in text
    assert "\n## forged" not in text


def test_malformed_field_changes_and_counts_are_rejected():
    doc = report()
    doc["reports"][0][0]["summary_field_changes"]["modified"] = "user"
    _, status = render(result(), doc)
    assert status == "incomplete"

    doc = report()
    doc["reports"][0][0]["summary"]["Total Events in Latest"] = "2"
    _, status = render(result(), doc)
    assert status == "incomplete"

    doc = report()
    doc["reports"][0][0]["diffs"] = []
    text, status = render(result(), doc)
    assert status == "incomplete"
    assert r"field summary and event\-level details do not match" in text


def test_credential_assignments_and_unicode_controls_are_sanitized():
    rendered = summary._safe_text("password=do-not-show\n::error::forged\u202e")
    assert "do-not-show" not in rendered
    assert "::error::" not in rendered
    assert "\u202e" not in rendered
    structured = summary._safe_text({"metadata": {"clientSecret": "nested-secret"}, "normal": "ok"})
    assert "nested-secret" not in structured
    assert "ok" in structured


def test_raw_event_keys_are_not_rendered():
    doc = report()
    doc["reports"][0][0]["diffs"][0]["event_key"] = ["raw token=do-not-show event payload"]
    text, status = render(result(), doc)
    assert status == "changes"
    assert "do-not-show" not in text
    assert "raw token" not in text


def test_main_appends_summary_and_fails_closed_for_missing_report(tmp_path, monkeypatch):
    result_path = tmp_path / "result.json"
    report_path = tmp_path / "report.json"
    summary_path = tmp_path / "step-summary.md"
    result_path.write_text(json.dumps(result()))
    report_path.write_text(json.dumps(report()))
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary_path))
    monkeypatch.setenv("GITHUB_REPOSITORY", "splunk/example")
    monkeypatch.setenv("GITHUB_SERVER_URL", "https://github.com")
    monkeypatch.setenv("GITHUB_RUN_ID", "42")
    monkeypatch.setenv("GITHUB_RUN_ATTEMPT", "2")
    monkeypatch.setenv("RFCT_ARTIFACT_NAME", "rfct-cim-changes-42-2")
    monkeypatch.setattr(sys, "argv", ["summarize_rfct.py", "--result", str(result_path), "--report", str(report_path)])
    assert summary.main() == 0
    assert "## RFCT comparison" in summary_path.read_text()

    report_path.unlink()
    assert summary.main() == 1
    assert "**Comparison details are incomplete.**" in summary_path.read_text()
