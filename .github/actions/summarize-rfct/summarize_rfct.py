#!/usr/bin/env python3
"""Render a safe GitHub Actions summary from structured RFCT JSON evidence."""

import argparse
import html
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

MAX_RESULT_BYTES = 1 * 1024 * 1024
MAX_REPORT_BYTES = 20 * 1024 * 1024
MAX_CHANGE_ROWS = 40
MAX_VALUE_LENGTH = 160
SENSITIVE_NAME = re.compile(r"(?i)(password|passwd|token|secret|credential|authorization|private[_ -]?key|access[_ -]?key|api[_ -]?key)")
ARTIFACT_NAME = re.compile(r"\Arfct-cim-changes-[0-9]+-[0-9]+\Z")
SECRET_ASSIGNMENT = re.compile(r"(?i)\b(password|passwd|token|secret|credential|authorization|access[_ -]?key|api[_ -]?key)(\s*[:=]\s*)([^\s,;]+)")
COUNTERS = (
    "Total Events in Latest",
    "Total Events in Other",
    "Matched by Event Key",
    "Mismatched by Event Key",
    "Fully Matched Events",
    "Removed Field Events",
    "Modified Field Value Events",
    "New Field Events",
)
CHANGE_KINDS = ("deleted", "modified", "new")


class ReportError(ValueError):
    """RFCT evidence is absent, malformed, incomplete, or inconsistent."""


def _redact_structure(value):
    if isinstance(value, dict):
        return {
            str(key): "[redacted]" if SENSITIVE_NAME.search(str(key)) else _redact_structure(item)
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [_redact_structure(item) for item in value]
    return value


def _read_json(path, limit):
    path = Path(path)
    if not path.is_file() or path.stat().st_size > limit:
        raise ReportError(f"Missing or oversized `{path.name}`")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        raise ReportError(f"Missing or malformed `{path.name}`") from None
    if not isinstance(value, dict):
        raise ReportError(f"Malformed `{path.name}`: expected an object")
    return value


def _safe_text(value, sensitive=False):
    if sensitive:
        return "[redacted sensitive value]"
    if value is None:
        text = "—"
    elif isinstance(value, (dict, list, tuple)):
        try:
            text = json.dumps(_redact_structure(value), ensure_ascii=True, sort_keys=True, separators=(",", ":"))
        except (TypeError, ValueError):
            text = "[unavailable]"
    else:
        text = str(value)
    text = "".join(" " if unicodedata.category(char) in ("Cc", "Cf", "Zl", "Zp") else char for char in text)
    text = text.replace("::", ": :")
    text = SECRET_ASSIGNMENT.sub(lambda match: match.group(1) + match.group(2) + "[redacted]", text)
    if len(text) > MAX_VALUE_LENGTH:
        text = text[:MAX_VALUE_LENGTH] + "…"
    text = html.escape(text, quote=True)
    for char in ("\\", "`", "|", "*", "_", "[", "]", "(", ")", "#", "+", "-", "!", "~"):
        text = text.replace(char, "\\" + char)
    return text


def _version(instance, app_name):
    if not isinstance(instance, dict):
        return ""
    apps = instance.get("apps")
    if not isinstance(apps, list):
        return ""
    for app in apps:
        if isinstance(app, dict) and app.get("name") == app_name:
            return str(app.get("version") or "")
    return ""


def _normalize_query(query):
    if not isinstance(query, dict):
        raise ReportError("Malformed report query entry")
    sourcetype = query.get("name")
    if not isinstance(sourcetype, str) or not sourcetype:
        names = query.get("sourcetype")
        sourcetype = ", ".join(str(item) for item in names) if isinstance(names, list) else ""
    if not sourcetype:
        raise ReportError("Report query is missing its sourcetype identity")
    return sourcetype


def validate_report(report, result, declared_status):
    if not isinstance(report, dict):
        raise ReportError("Malformed comparison report: expected an object")
    config = report.get("config")
    queries = config.get("queries") if isinstance(config, dict) else None
    reports = report.get("reports")
    if not isinstance(config, dict) or not isinstance(queries, list) or not queries or not isinstance(reports, list):
        raise ReportError("Report is missing its structured config, queries, or comparisons")
    if len(queries) != len(reports):
        raise ReportError("Report query and comparison counts do not match")

    app_name = result.get("app_code_name")
    baseline = result.get("baseline")
    candidate = result.get("candidate")
    if not isinstance(app_name, str) or not isinstance(baseline, dict) or not isinstance(candidate, dict):
        raise ReportError("Result is missing add-on or release identity")
    latest_version = _version(config.get("latest_splunk_instance"), app_name)
    baselines = config.get("other_splunk_instances")
    if not latest_version or not isinstance(baselines, list) or len(baselines) != 1:
        raise ReportError("Report is missing a unique baseline/candidate add-on identity")
    baseline_version = _version(baselines[0], app_name)
    if not baseline_version:
        raise ReportError("Report is missing its baseline add-on version")
    if str(candidate.get("version", "")) != latest_version or str(baseline.get("version", "")) != baseline_version:
        raise ReportError("Report baseline/candidate versions do not match the RFCT result")

    changed = False
    normalized = []
    for query, query_comparisons in zip(queries, reports):
        sourcetype = _normalize_query(query)
        if not isinstance(query_comparisons, list) or len(query_comparisons) != 1:
            raise ReportError("Report comparison is missing or has an unexpected baseline count")
        comparison = query_comparisons[0]
        if not isinstance(comparison, dict):
            raise ReportError("Malformed report comparison")
        summary = comparison.get("summary")
        if not isinstance(summary, dict):
            raise ReportError("Report comparison is missing event counts")
        counts = []
        for name in COUNTERS:
            value = summary.get(name)
            if type(value) is not int or value < 0:
                raise ReportError(f"Report has a missing or invalid `{name}` count")
            counts.append(value)
        field_changes = comparison.get("summary_field_changes")
        if not isinstance(field_changes, dict):
            raise ReportError("Report comparison is missing structured field changes")
        for kind in CHANGE_KINDS:
            values = field_changes.get(kind)
            if not isinstance(values, list) or any(not isinstance(item, str) for item in values):
                raise ReportError(f"Report has malformed `{kind}` field changes")
        model_changes = comparison.get("cim_data_model_changes", [])
        if not isinstance(model_changes, list):
            raise ReportError("Report has malformed CIM data model changes")
        diffs = comparison.get("diffs", [])
        if not isinstance(diffs, list) or any(not isinstance(item, dict) for item in diffs):
            raise ReportError("Report has malformed event-level diffs")
        detailed_fields = {kind: set() for kind in CHANGE_KINDS}
        for diff in diffs:
            signature = diff.get("diff_signature")
            if not isinstance(signature, dict) or any(
                not isinstance(signature.get(kind, []), (list, tuple)) for kind in CHANGE_KINDS
            ):
                raise ReportError("Report has malformed event field signatures")
            for kind in CHANGE_KINDS:
                values = signature.get(kind, [])
                if any(not isinstance(item, str) for item in values):
                    raise ReportError("Report has malformed event field names")
                detailed_fields[kind].update(values)
        if any(set(field_changes[kind]) != detailed_fields[kind] for kind in CHANGE_KINDS):
            raise ReportError("Report field summary and event-level details do not match")

        summary_changed = any(field_changes[kind] for kind in CHANGE_KINDS) or bool(model_changes)
        summary_changed = summary_changed or counts[0] != counts[1] or any(counts[3:4] + counts[5:])
        if not summary_changed and not (counts[4] == counts[2] == counts[0] == counts[1]):
            raise ReportError("Report comparison contains incomplete event evidence")
        if declared_status == "no-changes":
            if summary_changed:
                raise ReportError("RFCT reports no changes but the structured comparison contains changes")
        changed = changed or summary_changed
        normalized.append((sourcetype, comparison))

    if declared_status == "changes" and not changed:
        raise ReportError("RFCT reports changes but the structured comparison contains none")
    if declared_status == "no-changes" and changed:
        raise ReportError("RFCT reports no changes but the structured comparison contains changes")
    return baseline_version, latest_version, normalized


def _field_details(comparison, sourcetype):
    rows = []
    model_changes = comparison.get("cim_data_model_changes", [])
    model_by_field = {}

    def index_models(value):
        if isinstance(value, dict):
            field_name = value.get("field")
            if isinstance(field_name, str):
                model = value.get("data_model", value.get("model", ""))
                tag = value.get("cim_tag", value.get("tag", ""))
                model_by_field[field_name] = (model, tag)
            for item in value.values():
                index_models(item)
        elif isinstance(value, list):
            for item in value:
                index_models(item)

    index_models(model_changes)
    diffs = comparison.get("diffs", [])
    for diff in diffs:
        signature = diff.get("diff_signature", {})
        before = diff.get("event_base", {})
        after = diff.get("event_latest", {})
        if not isinstance(before, dict):
            before = {}
        if not isinstance(after, dict):
            after = {}
        event_name = after.get("eventtype", before.get("eventtype", "event"))
        if isinstance(event_name, (list, tuple)):
            event_name = ", ".join(str(item) for item in event_name)
        tags = []
        for event in (before, after):
            for key, value in event.items():
                if str(key).lower().startswith("tag::") and value:
                    tags.append(str(key).split("::", 1)[1])
                elif str(key).lower() in ("cim_tag", "cim_tags", "tags") and value:
                    tags.extend(value if isinstance(value, list) else [value])
        for kind in CHANGE_KINDS:
            for field_name in signature.get(kind, []):
                if not isinstance(field_name, str):
                    continue
                sensitive = bool(SENSITIVE_NAME.search(field_name))
                old_value = before.get(field_name, "—")
                new_value = after.get(field_name, "—")
                if isinstance(old_value, (list, tuple)) and len(old_value) == 1:
                    old_value = old_value[0]
                if isinstance(new_value, (list, tuple)) and len(new_value) == 1:
                    new_value = new_value[0]
                model, tag = model_by_field.get(field_name, ("", ""))
                rows.append((sourcetype, event_name, field_name, kind, old_value, new_value,
                             tag or ", ".join(sorted(set(tags))), model, sensitive))

    if not rows:
        fields = comparison.get("summary_field_changes", {})
        for kind in CHANGE_KINDS:
            for field_name in fields.get(kind, []):
                if isinstance(field_name, str):
                    model, tag = model_by_field.get(field_name, ("", ""))
                    rows.append((sourcetype, "", field_name, kind, "not included", "not included", tag, model,
                                 bool(SENSITIVE_NAME.search(field_name))))
    return rows


def _model_summary(model_changes):
    models, tags = set(), set()

    def collect(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if key in ("data_model", "model") and isinstance(item, str) and item:
                    models.add(item)
                elif key in ("cim_tag", "tag") and isinstance(item, str) and item:
                    tags.add(item)
                collect(item)
        elif isinstance(value, list):
            for item in value:
                collect(item)

    collect(model_changes)
    labels = []
    if models:
        labels.append("data models: " + ", ".join(sorted(models)))
    if tags:
        labels.append("CIM tags: " + ", ".join(sorted(tags)))
    return "; ".join(labels) or f"{len(model_changes)} structured model change(s)"


def render_summary(result, report, *, repository, run_id, run_attempt, run_url, artifact_name):
    status = result.get("status")
    status = status if status in ("changes", "no-changes", "failed") else "incomplete"
    app_name = result.get("app_code_name", "")
    baseline = result.get("baseline") if isinstance(result.get("baseline"), dict) else {}
    candidate = result.get("candidate") if isinstance(result.get("candidate"), dict) else {}
    baseline_version = baseline.get("version", "")
    candidate_version = candidate.get("version", "")
    comparison_rows = []
    details_error = ""
    if status in ("changes", "no-changes"):
        try:
            baseline_version, candidate_version, comparison_rows = validate_report(report, result, status)
        except ReportError as error:
            status = "incomplete"
            details_error = str(error)

    repo_url = run_url.rsplit("/actions/runs/", 1)[0] if "/actions/runs/" in run_url else ""
    artifact_url = f"{repo_url}/actions/runs/{run_id}#artifacts" if repo_url and str(run_id).isdigit() else ""
    lines = ["## RFCT comparison", "", "| Detail | Value |", "| --- | --- |"]
    lines.append(f"| Add-on / TA | {_safe_text(app_name)} |")
    lines.append(f"| Repository | {_safe_text(repository)} |")
    lines.append(f"| Run | {_safe_text(run_id)} / attempt {_safe_text(run_attempt)} |")
    run_metadata = result.get("run") if isinstance(result.get("run"), dict) else {}
    lines.append(f"| Trigger | {_safe_text(run_metadata.get('event_name') or os.environ.get('GITHUB_EVENT_NAME', 'unavailable'))} |")
    lines.append(f"| Baseline add-on | {_safe_text(baseline_version or os.environ.get('BASELINE_TAG', 'unavailable'))} |")
    lines.append(f"| Candidate add-on | {_safe_text(candidate_version or os.environ.get('CANDIDATE_VERSION', 'unavailable'))} |")
    lines.append(f"| Outcome | **{_safe_text(status)}** |")
    argo = result.get("argo") if isinstance(result.get("argo"), dict) else {}
    if argo.get("name"):
        lines.append(f"| Argo workflow | {_safe_text(argo['name'])} |")
    if status == "failed":
        reason = result.get("reason") or (result.get("cluster_result", {}).get("reason") if isinstance(result.get("cluster_result"), dict) else "")
        if reason:
            lines.append(f"| Failure detail | {_safe_text(reason)} |")
        else:
            lines.append("| Failure detail | RFCT comparison failed; see the evidence artifact |")
    elif status == "incomplete" and result.get("reason"):
        lines.append(f"| Result detail | {_safe_text(result['reason'])} |")
    if details_error:
        lines.append(f"| Report detail | {_safe_text(details_error)} |")
    if artifact_url:
        visible_artifact_name = artifact_name if ARTIFACT_NAME.fullmatch(artifact_name) else _safe_text(artifact_name)
        lines.append(f"| Evidence artifact | [`{visible_artifact_name}`]({artifact_url}) |")
    else:
        lines.append(f"| Evidence artifact | `{_safe_text(artifact_name)}` (artifact link unavailable) |")
    lines.append("")

    if status == "no-changes":
        lines.extend(["**No changes detected.** The structured report contains no detected field or CIM model changes.", ""])
    elif status == "failed":
        lines.extend(["**Comparison failed.** Any available partial evidence is in the artifact; this summary does not classify the run as successful.", ""])
    elif status == "incomplete":
        lines.extend(["**Comparison details are incomplete.** The report is missing, malformed, or inconsistent; review the evidence artifact. This result is not a success.", ""])
    elif status == "changes":
        lines.extend(["### Detected field changes", "", "| Sourcetype | Event | Field | Change | Baseline value | Candidate value | CIM tag | Data model |",
                      "| --- | --- | --- | --- | --- | --- | --- | --- |"])
        count = 0
        for sourcetype, comparison in comparison_rows:
            for row in _field_details(comparison, sourcetype):
                if count >= MAX_CHANGE_ROWS:
                    break
                st, event, field_name, kind, old_value, new_value, tag, model, sensitive = row
                lines.append("| " + " | ".join((
                    _safe_text(st), _safe_text(event), _safe_text(field_name), _safe_text(kind),
                    _safe_text(old_value, sensitive), _safe_text(new_value, sensitive),
                    _safe_text(tag), _safe_text(model),
                )) + " |")
                count += 1
            if count >= MAX_CHANGE_ROWS:
                break
        if count == 0:
            lines.append("| Field-level details unavailable in the structured report | — | — | — | — | — | — | — |")
        if sum(len(_field_details(comparison, sourcetype)) for sourcetype, comparison in comparison_rows) > count:
            lines.extend(["", f"Showing the first {MAX_CHANGE_ROWS} field changes; download the full report from the artifact for all details."])
        lines.append("")
        for sourcetype, comparison in comparison_rows:
            model_changes = comparison.get("cim_data_model_changes", [])
            if model_changes:
                lines.extend([f"**CIM data model changes for {_safe_text(sourcetype)}:** {_safe_text(_model_summary(model_changes))}", ""])

    return "\n".join(lines).rstrip() + "\n", status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--result", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    summary_path = Path(os.environ.get("GITHUB_STEP_SUMMARY", ""))
    result = {}
    try:
        result = _read_json(args.result, MAX_RESULT_BYTES)
    except ReportError as error:
        result = {"status": "incomplete", "reason": str(error)}
    try:
        report = _read_json(args.report, MAX_REPORT_BYTES)
    except ReportError:
        report = {}
    summary, status = render_summary(
        result,
        report,
        repository=os.environ.get("GITHUB_REPOSITORY", ""),
        run_id=os.environ.get("GITHUB_RUN_ID", ""),
        run_attempt=os.environ.get("GITHUB_RUN_ATTEMPT", ""),
        run_url=os.environ.get("GITHUB_SERVER_URL", "") + "/" + os.environ.get("GITHUB_REPOSITORY", "")
        + "/actions/runs/" + os.environ.get("GITHUB_RUN_ID", ""),
        artifact_name=os.environ.get("RFCT_ARTIFACT_NAME", "rfct-cim-changes-unavailable"),
    )
    if not summary_path.is_absolute():
        print("GITHUB_STEP_SUMMARY must be an absolute path", file=sys.stderr)
        return 1
    with summary_path.open("a", encoding="utf-8") as output:
        output.write(summary)
    return 1 if status == "incomplete" else 0


if __name__ == "__main__":
    raise SystemExit(main())
