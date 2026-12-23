---
name: resolve-fossa-credits
description: Review or audit third-party attribution decisions, including multi-license candidates, against an exact CI FOSSA scan and prepare a TA-owned resolution-config change after human review.
---

# Resolve FOSSA credits

Use this skill after a FOSSA credits CI run has produced an artifact. It supports both unresolved-item review from a failed run and an audit of existing resolutions from a complete run. All licensing and copyright decisions require human review. The skill gathers evidence and may draft exact-version rules after the reviewer confirms the conclusions; it does not approve or invent legal conclusions.

The CI workflow generates and validates credits artifacts; this skill performs a separate human-review workflow against those artifacts. A CI result of `complete` means the generated credits passed the workflow's completeness checks. It does not mean that a reviewer has approved every license candidate or signed off on the credits.

## Reviewer-provided FOSSA evidence

- The skill does not connect to FOSSA, open a browser, authenticate, or call an API/CLI. The reviewer opens FOSSA manually and supplies the candidate details needed for the review.
- Start with the CI artifact and evidence already supplied. If file matches or license details are missing, give the reviewer the manual walkthrough below and wait for their evidence before classifying the candidate.
- Do not ask the reviewer to paste credentials or tokens. Do not change FOSSA conclusions, candidate statuses, policies, or project settings.

## Inputs

- The `fossa-credits-<run-id>-<run-attempt>` CI artifact from the run being reviewed; it may be failed/unresolved or complete.
- The TA repository's `.fossa-license-resolutions.json`.
- The exact FOSSA attribution response and request metadata in the artifact.
- Reviewer-provided FOSSA UI evidence when the artifact omits file matches, declaration details, or license/copyright information.
- The CI run URL or run ID/attempt, so the artifact can be bound to its originating workflow execution.
- The same-run packaged TA artifact and its checksum when available. This is needed to assess whether dependencies and matched code are part of the supported add-on output.
- Previous-run candidate evidence when the review needs to classify candidates as unchanged, new, or changed. Do not infer change status from the current artifact alone.

## Review process

1. **Bind the review to one run.** Use the artifact's originating GitHub Actions run URL and run ID/attempt, not whichever run or branch appears newest later. Confirm the TA identity, locator, and scan revision in `credits-summary.json`; confirm the selected/response revision and raw-report SHA in request metadata/draft provenance; compare the revision to that same run's `fossa-scan` job. New workflow artifacts also include `ci_run` (run ID, attempt, URL) in `credits-summary.json`; for older artifacts, use the artifact name and its originating Actions run. Record the full run URL, run ID/attempt, locator, full scan revision, and raw-report SHA together in the review notes. Never substitute a revision or run reference copied from `.fossa-license-resolutions.json` or an earlier investigation. Static resolution rules are version-specific package research, not current scan provenance. If they contain FOSSA run/revision URLs, flag those as historical and verify the current scan before citing or updating them; do not silently present an old scan as current. Keep immutable upstream release URLs/checksums as package evidence; they are distinct from scan provenance. Never use another TA's artifact as scan evidence, even when package names and versions match. A different TA's artifact may be used only for a dry run clearly labeled as such.
2. Read `credits-review-queue.txt` and `credits-diagnostics.txt`. The queue indexes every candidate, its declared/discovered status when FOSSA supplies it (otherwise `unknown`), source group, candidate-scoped match status and paths, candidate copyrights, component dependency paths and package metadata, recorded disposition, remedy, and reviewer references. Read the adjacent draft for complete candidate attribution text, notice details, and raw FOSSA evidence. For a failed run, use these artifacts to identify unresolved fields and validation problems. For a complete run, do not infer that review is complete from an empty blocker section: enumerate all current FOSSA components and candidates, then reconcile them against exact name/version resolutions. Require full evidence review for every queued/unresolved candidate, every multi-candidate component, every new or changed candidate, and every resolution with stale FOSSA/run or build evidence. A single candidate may use the `single_candidate_no_additional_remedy` marker when the component-level resolution is the applicable remedy; do not use this marker to imply a multi-candidate review occurred. For unchanged single-candidate components with an exact-version resolution and no stale evidence, record that the existing resolution was matched to the current candidate set; do not repeat the full source/build investigation unless evidence changed. If prior-run evidence is unavailable, say that change status could not be compared; do not label a candidate unchanged. Include candidates needing reviewer action in the PR section. Do not mechanically replace old run IDs: the newer run's packaged artifact may differ. Record missing, stale, extra, or unchanged decisions distinctly.
3. For each unresolved or audited exact name/version, inspect the matching upstream source or package artifact. Establish the applicable license text, copyright holder, and any separate notices from that exact version. Record immutable source URLs or repository paths and a concise rationale in the TA-owned resolution rule.
4. If FOSSA reports multiple license candidates, follow [Multi-license candidate review](#multi-license-candidate-review) before proposing any license override.
5. Draft the proposed candidate dispositions and legal-field values from the evidence. Do not edit `.fossa-license-resolutions.json` until the reviewer confirms them.
6. Re-run generation against the same artifact locally when investigating. Keep the raw report, request metadata, and draft together because the draft carries checksums and sibling-file provenance. Preserve the current run provenance in the review record; a later CI run creates a new review identity and must be assessed on its own evidence.
7. Prepare one concise, paste-ready **FOSSA credits review** section for the existing PR using the template below. Include only candidates needing review: queued/unresolved candidates, multi-candidate packages under review, stale scan evidence, or changed candidate sets. Include one individually confirmable row per candidate disposition; do not collapse a multi-candidate package into one row unless that row enumerates every candidate and its separate proposed disposition and reviewer decision. Link to the CI credits artifact, the same-run package artifact (when available), and upstream evidence; include the package artifact checksum. Do not create a separate review file or duplicate full license text. If no candidate needs review, report that with the run provenance and state the reason. Record FOSSA policy-check findings separately from credits-generation completeness and candidate dispositions.
8. Present the section and wait for the reviewer to respond in the PR thread, confirming each proposed decision or stating the correction and rationale. Treat silence, a generic “looks good,” or an unrelated PR approval as no candidate-level confirmation. After an explicit response, record the final decision for each reviewed row in the PR section and edit only `.fossa-license-resolutions.json`, preserving unrelated rules. Do not edit the generated raw report, request metadata, draft, or final JSON.
9. Commit the confirmed resolution-config change for normal PR review. The next CI run performs a fresh scan, regenerates the preview from that run's exact revision, and checks the new rules. Refresh the PR section with that run's identity and outcome before asking for PR approval.
10. The reviewer approves the PR after checking the updated section and resolution-config diff. This GitHub approval is the overall sign-off on the reviewed diff; the candidate-level decisions remain recorded in the PR thread/section. Do not post the section, edit the PR, or approve it automatically.
11. Keep unresolved fields explicit. Do not copy a decision from a different package version without researching the exact version. Do not exclude components based on development labels or assumptions about packaging.

## Multi-license candidate review and conclusion

A FOSSA candidate is evidence to investigate, not by itself a conclusion that the entire Python distribution is licensed under that identifier. FOSSA distinguishes licenses declared in package metadata from licenses discovered by scanning files. A package may have several of either. See [FOSSA License Conclusions](https://docs.fossa.com/docs/licenses/license-conclusions), the [attribution JSON API schema](https://docs.fossa.com/docs/api/reference/revisions/getRevisionAttributionJSONV2), and [attribution report fields](https://docs.fossa.com/docs/api/examples/downloading-attribution-reports). The API schema names `licenses` and `otherLicenses` groups but does not document those group names as the declared/discovered classification; use `unknown` until the exact report or FOSSA UI supplies it.

For every candidate on the exact FOSSA `name` and `version`, build a review record with:

- FOSSA candidate name and source group (`licenses` or `otherLicenses`).
- Whether FOSSA marks it declared or discovered, if that detail is available. The attribution JSON schema exposes `licenses` and `otherLicenses` groups but does not itself define them as declared and discovered. Preserve the source group and use `unknown` until the exact artifact or FOSSA UI confirms the identification.
- The matched file path and line range, or the exact package metadata field that declared it. Keep the FOSSA project and scan revision with the evidence.
- The exact upstream artifact inspected (wheel, source archive, or other distribution), its published checksum, and whether that artifact is part of the TA's supported package/build path.
- The component's FOSSA dependency depth (direct, transitive, or both) and dependency path(s), recorded separately from license-file matches.
- Evidence that the dependency and matched code are or are not present in the supported TA output/build, with the package artifact/build manifest used to reach that finding.
- The finding and a source reference explaining why the candidate is applicable, supporting, inapplicable, or still unresolved.
- A proposed remedy selected from the remedy choices below, with the reason it fits this evidence.

Do not silently normalize a FOSSA package name to the TA resolution name. Preserve both names when they differ and record the mapping. Verify that the workflow actually matches the resolution to that FOSSA component, including the package ecosystem's name/version normalization rules where applicable. A case or punctuation difference alone does not prove a mismatch, and a generated output row alone is not a substitute for documenting the identity mapping.

### Package and build-scope check

The skill does not infer shipment from FOSSA's `Direct`/`Transitive` label, nor does invocation alone automatically inspect the repository or build artifact. When those inputs are available, inspect them as evidence; otherwise guide the reviewer to gather them and leave scope unresolved until adequate evidence is provided.

For each component and candidate:

1. Record whether the dependency is direct, transitive, or both in FOSSA, and capture the dependency path(s). This describes how the dependency graph reaches the TA; it does not prove the dependency is in the released add-on or that a particular matched file is shipped.
2. Check the TA's dependency manifest/lockfile and packaging/build configuration to understand how the exact dependency version is selected and included.
3. Inspect the actual supported TA package artifact for the run/release where available. Record its filename, platform/build variant, and checksum. Determine whether the package or a vendored copy is included in the installable add-on and identify the relevant bundled wheel, source tree, or binary extension.
4. For each FOSSA file match, compare the exact path with the exact upstream wheel/source distribution. Check build manifests and source lists for compiled components, and follow include/build references when needed. A match under tests, fuzzing, examples, or contrib code is not proof that it is shipped; absence of a source file from a binary package is not proof that compiled code is absent.
5. Keep three findings distinct: whether the dependency is in the dependency graph; whether the package/code is part of the supported TA output; and whether the specific license-bearing file/code is included in that output. If any required evidence is missing, state the gap and do not classify the candidate as inapplicable based on a direct/transitive label or path name alone.

Do not remove a dependency from the credits inventory solely because it is transitive, development-labeled, or absent as a standalone source file from a built archive. The workflow's package-inventory scope rules still apply; candidate-level inapplicability and component-level exclusion are separate decisions.

### What the TA repository can establish

Inspect the TA checkout first. It may establish direct declarations (`pyproject.toml` or equivalent), resolved versions and archive hashes (`poetry.lock` or equivalent), dependency constraints/markers, packaging rules, vendored source files, and any existing version-specific resolutions. These are useful inputs, but they do not necessarily identify every candidate/path FOSSA matched or prove what shipped in a particular CI build.

Use evidence from the source that is authoritative for each question:

| Question | First evidence to inspect | Limit |
| --- | --- | --- |
| What candidates did this exact scan report? | Raw attribution report and request metadata from the same CI artifact | This may list declared/discovered candidates without match paths. |
| Which files and lines did FOSSA match? | Reviewer-provided FOSSA UI match details for the exact scan revision | A source file in the repository or upstream archive does not prove FOSSA matched it in this scan. |
| Is the dependency direct or transitive? | TA manifest/lockfile plus FOSSA dependency details and paths | Lockfile group membership alone is not a license-file match or proof of final package inclusion. |
| Is the dependency/code shipped in the add-on? | Same-run built add-on artifact, packaging rules, and build/source manifests | The source checkout alone may not represent the packaged release output. |
| What terms and notices apply? | Exact-version wheel/source archive, bundled license/notice files, and matched source headers | FOSSA's label or a repository-level license field is not a substitute for reviewing the exact artifact. |

If a required artifact or report detail is absent from the checkout, identify it by name and ask the reviewer to provide it or the corresponding manual FOSSA evidence. Do not imply that the skill recovered scan-specific data from repository structure when it only inferred a likely source path.

When the CI artifact omits file paths or license details, ask the reviewer to follow the [FOSSA UI walkthrough](#fossa-ui-walkthrough) manually and provide the results. File-path report data may depend on FOSSA project/report settings. If the reviewer cannot provide the evidence, record the gap and stop short of classifying a candidate as inapplicable.

### FOSSA UI walkthrough

The reviewer performs these steps in FOSSA and supplies the results. The skill does not open or control the browser.

1. Open the FOSSA project link or locator from the current run's metadata. Select the exact full scan revision from `credits-summary.json` and verify the project, branch, revision, and scan/run identity before examining evidence. Do not use a project page's default/latest scan if it differs from the artifact revision. Do not reuse screenshots or notes from an older scan as current evidence unless you verify that the candidate and matched evidence are unchanged on this exact revision.
2. Open **Dependencies** and search for the exact FOSSA package name and version from the report. Open that dependency and select **Licenses**.
3. For each declared and discovered candidate, record the candidate name and whether FOSSA shows it as declared or discovered. Select **View**, then inspect **Summary**, **License Text**, **File Matches**, **Copyrights**, and **Obligations** as relevant. For discovered candidates, expand the file tree and record every relevant matched path and displayed line/snippet. For declared candidates, capture the exact metadata/declaration source shown by FOSSA.
4. Return to the dependency's **Paths** view when needed to understand how the package enters the TA. Dependency paths do not establish license-file matches; keep them in a separate evidence field.
5. Apply [Package and build-scope check](#package-and-build-scope-check): compare the FOSSA evidence with the exact version's published wheel/source archive and checksum, and the TA's supported build/package artifact. FOSSA's matched snippet is a lead; verify the license text, copyright notice, dependency path, and whether matched code is shipped from the actual distribution/build evidence.
6. Enter findings in the worksheet below, with the full scan revision and CI run URL/ID in the worksheet header. Preserve the exact FOSSA path and line evidence; do not summarize it only as “matches license.” If the UI is unavailable or a candidate has no file match, record that fact rather than infer applicability.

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

If exact-version review finds no copyright holder, use the ADDON-90571 fallback value `Copyright holder not declared by upstream`. Never emit a blank or null copyright value. Record the evidence inspected and why it supports the fallback. If an upstream maintainer has explicitly stated that the project intentionally omits copyright notices, cite that primary statement alongside the exact-version release artifact and explain the policy; the public field still uses the fallback value. Do not infer a holder from the package author, maintainer, repository owner, or license text, and do not generalize one project's policy to other packages or versions without evidence. If evidence is insufficient to distinguish an actual omission from missing review, keep the decision unresolved and do not publish the component.

Keep the license terms faithful to the exact package artifact. Do not remove license conditions or notice-retention obligations merely because the credits record has no named holder. If the artifact contains an obvious generated placeholder instead of an actual holder, remove or normalize it only when the chosen output representation permits this and the resolution rationale documents the evidence and reviewer decision.

### Generic multi-license review worksheet

Use this structure as working notes while reviewing an affected package, or use it to prepare the PR section below. It is not an additional credits schema; do not create a separate persistent review file. Put this provenance header above the table:

```text
CI run URL / run ID and attempt:
FOSSA project locator:
Full FOSSA scan revision:
Raw attribution SHA-256:
TA/package artifact, platform/build variant, and checksum (when applicable):
Credits artifact URL/name:
Credits generation status and human review status:
FOSSA policy-check result (separate from credits completeness):
```

| Candidate | Declared/discovered | Match path and lines | Dependency depth/path | Exact package/build evidence | Human finding | Proposed remedy and reason |
| --- | --- | --- | --- | --- | --- | --- |
| `<license-id>` | `<declared, discovered, or unknown>` | `<path:lines or metadata field>` | `<direct/transitive/both; dependency path>` | `<wheel/sdist and checksum; TA artifact/build evidence>` | `<main, supporting, inapplicable, or unresolved; rationale>` | `<remedy choice and why it fits>` |

### Remedy choices

Choose one primary remedy for each candidate or metadata issue and explain it in the review output:

- **FOSSA correction** (`fossa_correction`) — the reported package, license, notice, or metadata is factually wrong or missing in FOSSA. Identify the evidence and correction needed; do not make the correction automatically.
- **FOSSA conclusion** (`fossa_conclusion`) — the candidates are valid, but a reviewed conclusion is needed for the dependency, project, or revision. State its intended scope and distinguish it from the TA credits decision.
- **TA resolution** (`ta_resolution`) — FOSSA evidence is usable and the human-reviewed credits output needs a version-specific selection, disposition, notice, or copyright fallback. Record it through `.fossa-license-resolutions.json` and the normal PR review.
- **Policy review** (`policy_review`) — licensing policy treatment requires review. Keep allow/flag/deny/ignore decisions separate from attribution and candidate applicability.
- **Unresolved / escalate** (`unresolved_escalate`) — evidence is incomplete, conflicting, or cannot fit the current one-license-per-component output. State what evidence is missing and the intended upstream, FOSSA, or legal owner. Keep CI blocked when the output is unsupported.
- **No additional candidate remedy** (`single_candidate_no_additional_remedy`) — only for a single FOSSA candidate when the component-level resolution already records the applicable license and attribution decision.

Do not treat a policy flag as proof that a candidate applies or a FOSSA conclusion as automatic approval for the TA credits document. Never modify FOSSA records or publish a resolution without human review and the repository PR process.

Use a separate row for each candidate so the reviewer can confirm or correct each disposition independently. When a candidate has no file match or the available report does not expose one, say so explicitly and identify the evidence source that must be checked; do not leave the cell blank.

### PR review section template

Generate this as text for the existing PR body or a single PR comment. The reviewer decides where to place it. Do not create or post a PR comment, edit the PR, or mark a decision confirmed without explicit reviewer instruction.

```markdown
### FOSSA credits review

Run: [<run ID / attempt>](<CI run URL>) · FOSSA project: `<locator>` · Scan: `<full revision>` · Raw report SHA-256: `<digest>`
Artifact: [<credits artifact>](<artifact URL>)
Same-run package: [<package artifact>](<package artifact URL>) · SHA-256: `<digest or unavailable>`
CI credits result: `<complete/incomplete>` · Human review: `<pending/complete>`
FOSSA policy checks: `<pass/fail/not run; summarize separately from credits completeness>`

| Package/version | Candidate, FOSSA name, source group, declared/discovered status | FOSSA match | Exact upstream and TA package/build evidence | Proposed disposition | Remedy and remedy reason | Reviewer decision |
| --- | --- | --- | --- | --- | --- | --- |
| `<name version>` | `<one candidate; FOSSA name if different; source group; declared/discovered/unknown>` | `<path:lines or declaration; or explicit evidence gap>` | `<upstream artifact URL and checksum; same-run package artifact link and checksum; brief finding>` | `<one disposition and rationale>` | `<one remedy choice and why it fits>` | `pending` |

Open questions: `<none or concise list>`
Reviewer response: `<link to PR-thread reply, or pending>`
Final reviewer: `<GitHub handle from response/approval>`
Final decision: `<confirmed or corrections requested; include decision date from GitHub>`
```

Keep the table to candidates requiring review. Use a concise reason and links; put full license terms in the resolution diff or source. Keep one row per candidate so the thread response maps clearly to the decisions being confirmed. For a correction, replace the proposed value with the reviewer-confirmed disposition and preserve the correction rationale in the PR-thread reply or concise row note. Do not mark a row confirmed based on silence. The PR-thread reply records candidate-level confirmation/corrections; GitHub's approval records final sign-off on the updated diff. Do not require a second document or a separate artifact.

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
