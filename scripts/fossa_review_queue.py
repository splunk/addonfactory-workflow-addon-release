#
# Copyright 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
"""Group unresolved legal fields and diagnostic-only review blockers."""

FIELDS = ("license", "copyright_holder", "license_text")


def pending_components(credits):
    if not isinstance(credits, dict) or not isinstance(credits.get("components"), list):
        raise ValueError("Expected a credits object with components")
    pending = []
    for component in credits["components"]:
        if not isinstance(component, dict):
            raise ValueError("Invalid component")
        name, version = component.get("name"), component.get("version")
        if not isinstance(name, str) or not name or not isinstance(version, str) or not version:
            raise ValueError("Invalid component identity")
        fields = [field for field in FIELDS if component.get(field) == "TBD"]
        notices = component.get("notices", [])
        if not isinstance(notices, list):
            raise ValueError("Invalid notices")
        for notice in notices:
            if not isinstance(notice, dict) or not isinstance(notice.get("name"), str):
                raise ValueError("Invalid notice")
            fields.extend(
                f"notice {notice['name']}: {field}"
                for field in (*FIELDS, "notice_text") if notice.get(field) == "TBD"
            )
        if fields:
            pending.append((name, version, fields))
    return pending


def pending_reviews(credits, diagnostics):
    """Include generator blockers that have no TBD field, in component order."""
    fields_by_identity = {
        (name, version): list(fields)
        for name, version, fields in pending_components(credits)
    }
    for component in credits["components"]:
        name, version = component["name"], component["version"]
        prefix = f"Unresolved {name} {version}: "
        for diagnostic in diagnostics:
            if diagnostic.startswith(prefix):
                reason = diagnostic[len(prefix):]
                fields = fields_by_identity.setdefault((name, version), [])
                if reason not in fields and reason.removesuffix(" is TBD") not in fields:
                    fields.append(reason)
    return [
        (component["name"], component["version"],
         fields_by_identity[(component["name"], component["version"])])
        for component in credits["components"]
        if (component["name"], component["version"]) in fields_by_identity
    ]


def render_candidate_review(credits):
    """Render a reviewer-readable index of every candidate and its evidence.

    Full license and notice text remains in the adjacent draft/public JSON;
    this index keeps the evidence fields discoverable without duplicating long
    legal text in a second artifact.
    """
    lines = [
        "FOSSA candidate review index",
        "Review the adjacent fossa-credits-draft.json for complete evidence and license text.",
        "Remedy choices: FOSSA correction | FOSSA conclusion | TA resolution | policy review | unresolved/escalate",
        "Copyright fallback for reviewed upstream omissions: Copyright holder not declared by upstream",
        "",
    ]
    for component in credits["components"]:
        notice_summary = [
            {key: notice.get(key) for key in ("path", "copyrights", "ignored", "corrected")}
            for notice in component["notice_files"]
        ]
        lines.extend([
            f"## {component['name']} {component['version']}",
            f"Dependency: {component['dependency_kind']}; paths: {json_value(component['dependency_paths'])}",
            f"Package: {component['source']} {component['package_hash']}; download: {component['download_url'] or '(not provided)'}",
            (f"Current credits fields: license={component['license']}; "
             f"copyright_holder={component['copyright_holder']}; "
             f"project_url={component['project_url'] or '(not provided)'}"),
            f"Authors: {json_value(component['authors'])}; FOSSA notes: {json_value(component['notes'])}",
            f"Package file matches: {json_value(component['file_matches'])}",
            f"Copyrights by license: {json_value(component['copyrights_by_license'])}",
            f"Notice file metadata: {json_value(notice_summary)}",
            "Candidates:",
        ])
        if not component["license_candidates"]:
            lines.append("- none returned by FOSSA")
        for candidate in component["license_candidates"]:
            review = candidate.get("review", {})
            lines.extend([
                f"- {candidate['name']} ({candidate['identification']}; source group {candidate['source_group']})",
                f"  File matches ({candidate['file_matches_status']}): {json_value(candidate['file_matches'])}",
                f"  Copyrights: {json_value(candidate['copyrights'])}",
                f"  Review: {review.get('status', 'pending')} / {review.get('disposition', 'unresolved')}: {review.get('reason', 'No reviewer disposition recorded.')}",
                f"  Remedy: {review.get('remedy', 'unresolved_escalate')}: {review.get('remedy_reason', 'No remedy decision recorded.')}",
                f"  References: {json_value(review.get('references', []))}",
                "  Reviewer remedy: choose one remedy above and record the reason in the PR review output.",
            ])
        lines.append("")
    return "\n".join(lines)


def json_value(value):
    """Compact stable JSON for evidence values in the text index."""
    import json
    return json.dumps(value, ensure_ascii=False, sort_keys=True)
