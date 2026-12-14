---
name: resolve-fossa-credits
description: Review unresolved third-party attribution fields, including multi-license candidates, from the current CI FOSSA scan and prepare a TA-owned resolution-config change.
---

# Resolve FOSSA credits

Use this skill only after a FOSSA credits CI run has produced a review artifact. All licensing and copyright decisions require human review. The skill gathers evidence and drafts exact-version rules; it does not approve or invent legal conclusions.

## Inputs

- The failed `fossa-credits-<version>` CI artifact from the PR being reviewed.
- The TA repository's `.fossa-license-resolutions.json`.
- The exact FOSSA attribution response and request metadata in the artifact.

## Review process

1. Confirm the artifact belongs to the TA and CI run under review. Compare the TA name, FOSSA project locator, CI run, and `credits-summary.json` scan revision with the same run's `fossa-scan` job; retain the revision and raw-report SHA as provenance. Never use another TA's artifact as scan evidence, even when package names and versions match. A different TA's artifact may be used only to exercise the review procedure, with findings labeled as a dry run.
2. Read `credits-review-queue.txt` and `credits-diagnostics.txt`. Each entry names the exact component, version, and unresolved fields or validation issue.
3. For each unresolved exact name/version, inspect the matching upstream source or package artifact. Establish the applicable license text, copyright holder, and any separate notices from that exact version. Record immutable source URLs or repository paths and a concise rationale in the TA-owned resolution rule.
4. If FOSSA reports multiple license candidates, follow [Multi-license candidate review](#multi-license-candidate-review) before proposing any license override.
5. Edit only `.fossa-license-resolutions.json`. Preserve existing rules. Do not edit the generated raw report, request metadata, draft, or final JSON.
6. Re-run generation against the same artifact locally when investigating. The raw report, request metadata, and draft must remain together because the draft carries checksums and sibling-file provenance.
7. Commit the resolution-config change for normal PR review. The next CI run performs a fresh scan, regenerates the preview from that run's exact revision, and checks the new rules.
8. Keep unresolved fields explicit. Do not copy a decision from a different package version without researching the exact version. Do not exclude components based on development labels or assumptions about packaging.

## Multi-license candidate review and conclusion

A FOSSA candidate is evidence to investigate, not by itself a conclusion that the entire Python distribution is licensed under that identifier. FOSSA distinguishes licenses declared in package metadata from licenses discovered by scanning files. A package may have several of either. See [FOSSA License Conclusions](https://docs.fossa.com/docs/licenses/license-conclusions) and [attribution report fields](https://docs.fossa.com/docs/api/examples/downloading-attribution-reports).

For every candidate on the exact FOSSA `name` and `version`, build a review record with:

- FOSSA candidate name and source group (`licenses` or `otherLicenses`).
- Whether FOSSA marks it declared or discovered, if that detail is available.
- The matched file path and line range, or the exact package metadata field that declared it. Keep the FOSSA project and scan revision with the evidence.
- The exact upstream artifact inspected (wheel, source archive, or other distribution), its published checksum, and whether that artifact is part of the TA's supported package/build path.
- The finding and a source reference explaining why the candidate is applicable, supporting, inapplicable, or still unresolved.

Use the FOSSA license-match view or a report/API option that includes file paths when the CI artifact does not provide match paths. File-path report data may depend on FOSSA project/report settings. If those details are unavailable, record the gap and stop short of classifying a candidate as inapplicable. Do not request or paste API tokens into chat; use an authorized FOSSA account or ask the project administrator for access.

Then determine what the exact evidence represents. Check whether the upstream release offers alternative terms (for example, an explicit `OR` choice), whether multiple licenses apply together, whether matches belong to distinct bundled components, or whether a match is outside the distribution being credited. Do not infer one of these cases from the candidate names, a package author's name, or a top-level license classifier alone. Do not silently discard a candidate just because another license is more permissive.

When FOSSA's License Conclusions feature is available, treat a conclusion as a reviewer decision layered over the declared and discovered candidates. A single concluded license can represent the selected license only when the exact upstream terms and human review support that choice. A conclusion using `AND` means the licenses must be represented together; it is not equivalent to selecting one of them. The feature may be disabled for an organization, and a conclusion in FOSSA does not automatically become a TA resolution in this workflow.

The current credits output supports one license identifier and one license text per component row; compound `AND`/`OR` expressions are rejected. Therefore:

- Use `main` only for the single license selected for that row after human review.
- Use `supporting` only when the evidence was considered and the reviewer explains why it supports the recorded conclusion without representing a separate obligation in that row.
- Use `inapplicable` only with exact evidence showing why that candidate does not apply to the distribution in scope. Candidate disposition does not exclude the package from the FOSSA inventory.
- Use `unresolved` when applicability or the correct conclusion remains uncertain. This intentionally keeps validation blocked.

If the exact evidence shows that multiple licenses apply simultaneously, that distinct bundled components need separate rows, or that the correct conclusion cannot be represented by one row, do not force a single license or remove the package. Leave the decision unresolved and raise the output/schema limitation for workflow-owner and legal review. The skill may prepare the evidence and draft a TA resolution after the human decision; it must not write a FOSSA conclusion or make a legal choice on the reviewer's behalf.

If the downloaded CI artifact lacks declared/discovered status or file paths, list those as evidence gaps and request an authorized FOSSA report/view that exposes them. Do not create a `main` or `inapplicable` disposition to make validation pass without that review.

## Copyright-holder omissions

Do not infer a copyright holder from the package author, maintainer, repository owner, or license text when the exact release does not name one. A missing notice is not automatically evidence that the upstream project intends notices to be omitted; leave the field unresolved until the exact-version source and relevant upstream guidance have been reviewed.

If an upstream maintainer has explicitly stated that the project intentionally omits copyright notices, the reviewer may record an empty `copyright_holder` for the exact component version when the inspected release artifacts are consistent with that policy. Cite both the exact-version artifact/source and the maintainer's primary statement, explain why the field is intentionally empty, and distinguish this reviewed absence from an unreviewed `TBD`. Do not generalize one project's policy to other packages or versions without evidence.

Keep the license terms faithful to the exact package artifact. Do not remove license conditions or notice-retention obligations merely because the credits record has no named holder. If the artifact contains an obvious generated placeholder instead of an actual holder, remove or normalize it only when the chosen output representation permits this and the resolution rationale documents the evidence and reviewer decision.

### Generic multi-license review worksheet

Use this structure in the investigation notes for any affected package; it is a review aid, not an additional credits schema:

| Candidate | Declared/discovered | Match path and lines | Exact artifact/checksum | Human finding |
| --- | --- | --- | --- | --- |
| `<license-id>` | `<declared, discovered, or unknown>` | `<path:lines or metadata field>` | `<wheel/sdist and SHA-256>` | `<main, supporting, inapplicable, or unresolved; rationale>` |

Close the review only when every FOSSA candidate has a reasoned disposition, the chosen output license and complete text are supported by the exact version, and all applicable notices are represented. If an applicable multi-license result cannot fit the current output contract, report that as a workflow gap instead of marking the candidate set complete.

## Resolution rule shape

Rules match the exact FOSSA `name` and `version`. A rule should include only researched overrides, plus a reason and source evidence. For example:

```json
{
  "name": "example-package",
  "version": "1.2.3",
  "license": "MIT",
  "copyright_holder": "Example Authors",
  "license_text": "...complete license terms...",
  "reason": "Reviewed the license and copyright files in the 1.2.3 source archive.",
  "source": "https://example.org/example-package/tree/v1.2.3/LICENSE"
}
```

The example is illustrative only and must not be copied as a real decision. Keep the versioned output generated by CI; hand-editing generated public credits is not a resolution.
