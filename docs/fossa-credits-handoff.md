# TA license and credits resolution — engineering handoff

Prepared 3 December 2026 from the engineering work recorded between 12 October and 25 November 2026, saved research and validation artifacts, and current GitHub records. Private conversation extracts and the full transfer evidence collection are retained separately; they are not repository inputs. The pinned source links below identify the implementation and consuming-TA records.

The work produced a reusable local FOSSA credits pipeline, an evidence-driven developer resolution skill, reviewed AWS TA examples, and a separate UCC dependency-inventory implementation. **End-to-end CI credits generation and documentation publication remain to be implemented.** The latest AWS reports are reproducible review outputs with known findings; neither has a clean generator result under the pinned validator.

The immediate takeover points are [shared tooling PR #557](https://github.com/splunk/addonfactory-workflow-addon-release/pull/557), the saved AWS 8.1.2/8.2.1 release records, and the separate [UCC inventory PR #2120](https://github.com/splunk/addonfactory-ucc-generator/pull/2120). AWS example [PR #1775](https://github.com/splunk/splunk-add-on-for-amazon-web-services/pull/1775) is currently **closed without merging**. This differs from its status when most of the work was performed.

## 1. Problem and intended outcome

The starting point was an AWS add-on third-party credits JSON and FOSSA HTML/CSV reports. The review concerned customer-facing credits that needed one main license per component, full legal text, meaningful attribution, supporting notices, usable component identities, and a defensible scope. Customer review feedback and an internal credits-scope analysis were inputs to this work; this handoff does not independently certify current customer or legal acceptance criteria.

FOSSA supplied useful dependency identities and license evidence, but its output was not ready to publish unchanged. Observed problems included multiple detected grants without a justified main/supporting split; generic license templates with empty holder slots; missing or incomplete copyright extraction; notice files that were present in the evidence but not represented in public credits; internal Git transport URLs as component names; and source-scan versions that did not describe the released package.

The goal evolved into a repeatable process: preserve the scan evidence, reuse reviewed exact-version decisions, expose the remaining research queue, record new decisions in configuration, and regenerate the public JSON. A developer should not have to rediscover the same package facts at every release, and a generated report should not lose corrections when it is regenerated.

Two questions must remain distinct throughout the takeover:

1. **Attribution:** for a selected component/version, what license, complete text, holder statements, and supporting notices should the credits contain?
2. **Inventory:** which component/version identities should the report contain, and what does that selection claim about the released package?

Confusing those questions caused much of the rework. The final CI task deliberately leaves package inventory comparison outside its initial scope. The local prototype nevertheless contains optional artifact-presence checks, and the UCC work addresses build-time inventory separately.

## 2. What was delivered and where it stands

| Workstream | Delivered work | Current status / entry point |
|---|---|---|
| Reusable local credits tooling | Legacy CSV processor; JSON fetch/draft, deterministic prefill, review queue, final generation, public-field validation, optional package-presence checks; examples, runbooks and tests | [PR #557](https://github.com/splunk/addonfactory-workflow-addon-release/pull/557), open draft, targeting `develop`; runtime baseline `710082284dfd559e74e5c33055a16b8654337100`, followed by documentation cleanup |
| Developer resolution workflow | `resolve-fossa-credits` skill, evidence and configuration contracts, pristine-cache lookup/refresh helpers | Included in the same tooling commit; generic workflow, with TA decisions kept in the TA repository |
| AWS 8.2.2 pilot | Original CSV work, JSON transition, early resolution configuration and generated credits | Historical working baseline; later work focused on 8.1.2 and 8.2.1. Do not use the early 8.2.2 output as the latest acceptance result |
| AWS 8.1.2 | Corrected source scan, reviewed configuration, report, queue, diagnostics, hashes and reproduction records | Remote `8.1.2-license-credits` at `286b596d3a71f991f210a165178692fcc086afce`; **five findings remain** |
| AWS 8.2.1 | Fresh scan, extensive attribution review, report, configuration, package-presence evidence and documentation changes | [PR #1775](https://github.com/splunk/splunk-add-on-for-amazon-web-services/pull/1775), **closed, unmerged**; saved head `4819fc65695336ebbb7207d39d822fa46b24a7f9`; one known validator finding |
| CI automation design | Agreed high-level task description, revision/version contract, developer journey, artifacts and acceptance criteria | Design agreed; no credits-generation/docs-publication job is wired into the pinned reusable workflow |
| Dependency/inventory investigation | Source/package mismatches, SBOM experiment, UCC `licenses.txt` audit and inventory design | Findings preserved as evidence; separate from the initial CI implementation scope |
| UCC inventory implementation | Opt-in `dependency-manifest.json` for Python, emitted frontend code and Go; packaging verification and review fixes | [PR #2120](https://github.com/splunk/addonfactory-ucc-generator/pull/2120), open draft, head `2373f12fb4435ec48c2467725c5f883bb4070a80`; API currently reports not mergeable; CI is not green |

The shared-tooling and AWS PR states above were rechecked on 3 December 2026; the UCC PR state is the 2 December snapshot. Historical test results below are attributed to their recorded commits. Checks performed for this documentation change are recorded separately and do not revalidate the saved release reports.

## 3. Local pipeline and file contract

```mermaid
flowchart TD
    A[Saved or newly fetched FOSSA JSON for an exact revision] --> B[Generate raw/request/draft artifacts]
    B --> C[Prefill exact name/version rules from release-local configuration]
    C --> D{Review queue empty?}
    D -->|No| E[Developer uses skill, cache and exact upstream evidence]
    E --> F[Update the same reviewed configuration]
    F --> C
    D -->|Yes| G[Generate and validate public credits]
    G --> H[Review and commit TA files]
```

This is the conceptual local flow. The saved reports currently still exit 1 for the findings listed later; reaching a file named `credits.json` does not mean the flow passed.

| Input/output | Purpose and invariant |
|---|---|
| `.fossa-credits.json` | Local prototype settings: schema, project locator, filename identity and display name. Secrets are separate. The agreed CI design should derive these inputs from existing repository/workflow metadata where practical rather than requiring another configuration file |
| `*-fossa-attribution.json` | Exact response bytes containing `project`, direct/deep dependencies and native FOSSA evidence. Preserve bytes and hashes |
| `*-fossa-attribution.request.json` | Selected/returned revision, project locator, options, retrieval time, raw hash and counts. Required by the existing local contract; the final CI implementation may change storage while preserving consistency checks |
| `*-credits-draft.json` | Generated working file. Carries candidate grants/text, raw notice objects, locators, dependency evidence and provenance alongside the public fields |
| `fossa-license-resolutions.json` | Editable reviewed decisions. The active copy is beside the release draft in `docs/thirdpartycredits/drafts/<release>/`; do not silently fall back to the repository-root compatibility copy |
| Review queue and diagnostics | Remaining fields, candidates, versions, notice reviews and applicability questions. A queue can be nonempty even when there are no literal `TBD` fields |
| `*-credits.json` | Public output with root `name`, `version`, `disclaimer`, `components`; seven component fields: `name`, `version`, `license`, `copyright_holder`, `license_text`, `project_url`, `notices` |
| Verification receipts / `SHA256SUMS` | Tie the saved output to raw input, configuration, tooling, selected artifact and the recorded findings |

The AWS public documentation filenames use the existing convention `Splunk_ta_aws_3rd_party_libraries_<version>.json`; the local generator filenames use `Splunk_TA_aws-<version>-credits.json`. The private transfer collection contains the generated review filenames and records their equivalence to the public files; real release data remains owned by the consuming TA.

The scripts at the pinned tooling commit are:

- `generate_draft_credits.py`, `fossa_json_draft.py`, `fossa_json_common.py`: retrieve/parse evidence and create the draft trio.
- `resolve_credits_gaps.py`, `fossa_review_queue.py`, and the skill's `list_review_queue.py`: prefill and enumerate unresolved work.
- `generate_credits.py`, `fossa_json_final.py`: rebuild the raw baseline and apply the current configuration to generate or validate credits.
- `fossa_credits_validation.py` and `scripts/data/credits-validation/`: public identity, SPDX/field/text checks and Apache reference data.
- `fossa_artifact_scope.py`: optional existing-SPL presence checks and Python metadata membership.
- `process_fossa_report.py`: separate legacy CSV path, preserved during the JSON implementation.

See the pinned [runbook](https://github.com/splunk/addonfactory-workflow-addon-release/blob/710082284dfd559e74e5c33055a16b8654337100/runbooks/fossa-credits-json.md) and [skill](https://github.com/splunk/addonfactory-workflow-addon-release/blob/710082284dfd559e74e5c33055a16b8654337100/.agents/skills/resolve-fossa-credits/SKILL.md) for exact interfaces. Some runbook snippets show the older no-subcommand invocation; the later `generate` and `validate` interfaces and backward compatibility are documented at the end of that runbook.

Final generation reconstructs its baseline from the saved raw bytes and the current configuration. It does not trust manually edited or previously prefilled legal fields in the working draft. This prevents a removed rule from leaving a stale correction in the report. Prefill preserves the original FOSSA component inventory and evidence; additions/exclusions are applied by the final/queue logic.

Exit 0 means the implemented completeness checks pass; exit 1 means an inspectable incomplete result or remaining review work; exit 2 means invalid input/API/processing failure. Invalid inputs should not replace a previously valid output. Output files are replaced individually, not as one atomic multi-file transaction.

## 4. Resolution rules and evidence policy

The configuration is schema version 1 and keeps `resolutions`, `exclusions`, and optional `additions` together. Rules match exact component name/version. Resolution rules carry `reason` and `source`; newer rules also classify every candidate and record exact copyright and distribution references. A notices override replaces the whole array, so preserving prior obligations requires care.

The accepted operating rules are:

1. **Prefill before research.** Apply exact matching reviewed rules first. Preserve historical versions and unrelated rules. A different version of the same library is a research lead; inspect its exact artifact and add a new exact-version rule rather than copying legal fields automatically.
2. **Research complete-looking components too.** A main SPDX identifier and nonempty text do not establish complete attribution. Review native notice files, embedded headers, and changed versions even if FOSSA filled the primary fields.
3. **Use exact published artifacts and immutable sources.** Registry archives can differ from repository tags. Verify package identity/version, preserve archive hashes and paths, and inspect LICENSE/LICENCE/COPYING, NOTICE, metadata, runtime source, vendored material and decoded source maps as relevant.
4. **Separate main and supporting obligations.** Choose one justified main grant where the evidence permits it; preserve applicable embedded terms in `notices`, including when they use the same SPDX identifier as the main grant. A whole-component concurrent license cannot be relabeled as incidental just to fit the schema.
5. **Separate known terms from unknown applicability.** A known secondary grant can retain its actual identifier/text with `applicability: unresolved`; the shipping/provenance question still blocks completion. `not_shipped` needs evidence and stays auditable in configuration. Public credits omit private reason/source/applicability fields but preserve genuine upstream notice text.
6. **Do not infer copyright declarations from authors.** Search the entire exact archive and relevant runtime headers, classify tests/docs/templates/embedded code, and retain actual statements and years. Avoid treating generic legal clauses as holder statements.
7. **Preserve explicit manual attribution.** The user chose `Splunk Inc.` for five older `@splunk/*` main-holder entries. Those are documented manual report decisions, not discovered declarations. Do not silently replace them with a newer Cisco statement or nearby-version cache data. Embedded Call-Em-All/Jed Watson statements remain separately attributable.
8. **Use the final absence wording.** After documented inspection finds no applicable main holder, the latest public form is `No copyright holder stated in the distributed package.` Earlier empty strings and `Copyright holder not declared by upstream` are superseded presentation choices. The statement records reviewed absence; it is not a named owner.
9. **Keep canonical source documents and actual attribution distinct.** Requests' full official Apache text was restored at the user's latest instruction. Its appendix example is not a component-holder declaration. The pinned validator still flags the appendix, creating a known policy/tooling mismatch.
10. **State membership policy before processing.** A strict FOSSA-only review preserves the raw identity multiset. The latest AWS examples instead use selected package-presence exclusions plus Python metadata. Neither policy proves an exhaustive physical inventory.

The internal SE/UF `license-credits-generator` and its `data/pristine-cache.json` were investigated as reusable research. The pinned cache records its own source commit and hashes. Check exact entries first; compare same-name/different-version entries during a full audit, then explain differences using both exact artifacts. Curated cache text or `copyright_derived` is not independent upstream proof. The cache holder precedence investigated was `copyright_override` → `copyright` → `copyright_derived`. A cache miss does not mean the package has no declaration.

Other options were evaluated before committing to the local pipeline. The October research examined FOSSA-native scope filters, license conclusions/corrections, report options and policy checks. Those could improve source evidence, but did not replace the requested public schema, exact-version TA decision record, supporting-notice model and all-field review queue. These are historical capability findings; verify current FOSSA product behavior before redesigning around them. The early CSV formatters and multi-license correction scripts were investigated, then a separate JSON route was chosen to retain richer native evidence.

The SE/UF generator itself was not adopted wholesale: its inspected workflow used release-group SPDX exports, product-specific SBOM filtering, a different row shape and PDF delivery. The reviewed cache was useful but only 18 of the original AWS 8.2.2 identities matched its then-inspected lookup, and some matched records still lacked fields. A generic `collect_fossa_evidence.py` with reusable registry/Go fetchers, resume support and structured correction records was proposed during design; it is **not present in the pinned tooling tree**. Much of the exact-artifact collection remained skill-directed or run-specific research. Do not mistake that proposed collector or an exhaustive structured corrections log for a delivered reusable feature.

For internal `@splunk/*` packages, the skill was extended to inspect exact package tags in `devplat/splunk-ui`, verify package metadata, and compare published npm files with tagged source and the TA distribution. This fixed a public-source-only blind spot.

## 5. Issues encountered, decisions, and lessons

| Observed issue | Work performed / resulting behavior | Remaining boundary |
|---|---|---|
| FOSSA UI “declared/discovered” fields were confusing | Traced those distinctions and examined HTML/CSV evidence. The JSON implementation preserves native `licenses` / `otherLicenses` rather than inventing equivalent categories | A detector result is evidence to classify, not an automatic final license choice |
| Multiple licenses in Lodash and Arrow | Researched main grants, documentation/sample waivers, embedded code and upstream NOTICE. Lodash retains its complete original main license; redundant main-credit duplication was removed | Arrow's NumPy provenance and some covered-code decisions were not universally settled; contradictory older prose must not be treated as a resolved finding |
| Requests had Apache declared but incomplete attribution extraction | Inspected exact upstream package LICENSE/NOTICE; kept the separate NOTICE; restored complete official Apache text | Its canonical appendix still triggers the old cleanup validator |
| Generic MIT/BSD/Apache template slots looked complete | Added placeholder and copyright-boilerplate checks; researched exact archives for ansi-styles, chalk, escape-string-regexp, deprecation and similar cases | Structural heuristics cannot prove plausible-looking text/holders correct |
| Root license search missed embedded obligations | Expanded the skill to inspect all files/headers/source maps and classify hits. Examples include react-ui's Call-Em-All code, ui-utils sprintf/classnames adaptations, styled-components mixinDeep, packaging's Hatchling adaptation, and pycparser's PLY | Covered-code applicability still needs evidence; retaining a notice conservatively is different from proving it is required |
| Wrong or incomplete main text | Corrected typing-extensions to PSF-2.0 with historical terms, CFFI 2.0.0 to MIT-0 plus libffi notice, sortedcontainers to full Apache terms plus its notice; retained exact-version texts/years | The current full-body comparison is strongest for Apache. Other license families are not all verified by canonical text-equivalence checks |
| Main-holder and source-year differences | Reviewed Go runtime headers, idna, underscore, solnlib, splunktaucclib and splunksdc; separated main/runtime statements from docs/tests/generators | Nearby versions can have genuine attribution differences; years should not be invented or flattened |
| Full-report independent review found issues despite a green generator | Reviewed all 165 listed identities and 25 then-existing notices, inspecting 24,148 archive members. Applied six approved correction groups on 2 November | The proposed Brotli Google-header extension was deliberately left unchanged; it was not part of the approved batch |
| FOSSA development-target exclusion was misconfigured | Created `8.1.2-fossa-rescan` from the release tag and ran a focused scan. Fixing the `dev_deps` target filter reduced the historical scan from 185 to 165 components | A better source scan still differed from the published package |
| Source manifests and shipped Go binaries disagreed | Inspected `go version -m`, decoder hashes and release/tag history. Example: tagged x/net v0.52.0 versus embedded v0.34.0. All three decoder binaries were later shown identical between AWS 8.1.2 and 8.2.1 | Exact historical build cause was not fully established. Latest report policy restores FOSSA's Go identities and keeps binary evidence separate |
| Poetry/source scan omitted platform Python realities | Inspected all packaged `.dist-info/METADATA`, globalConfig platform installations and cleanup hooks; added artifact-aware Python membership | This is a selected metadata policy; it does not discover vendored Python without metadata or all native dependencies |
| Duplicate Requests versions appeared after a tooling change | Traced scanned 2.33.1, an explicit shipped 2.32.5 addition and missing artifact-bound exclusions. Pinned `a2cdf692` intentionally retained untrusted exclusions and produced 352 rows/exit 1 | That preview is historical, not a latest report. `7100822` implements the later metadata membership policy |
| `licenses.txt` was treated as an inventory | Investigated UCC generation/copying and actual emitted code. Removed 177 historical additions sourced from the attribution inventory, including a Vite entry | It is a research/attribution source, not authority to add report identities |
| Same tooling produced very different report sizes | Repeated fixed-input runs reproduced exact bytes. The large difference came from configurations: 289 versus 132 rows in one intermediate comparison, chiefly additions and unequal exclusions | Deterministic code does not make independently edited research/configuration deterministic or equivalent |
| Existing rules were applied inconsistently across releases | Aligned shared exact-version legal fields using exact file/code evidence; restored unverified FOSSA rows under the shared retention policy | Release-specific inclusion/applicability must still be reviewed; identical package facts do not automatically transfer shipping decisions |
| Generated output paths were stale or overwritten | Found a report path returning to its earlier hash; the writer was not identified. Used fresh per-run directories and hashes; rebuilt final output from raw/config | Do not claim a particular concurrent writer caused it without evidence |
| Tooling checkout did not match the requested pushed commit | Reconstructed/pinned remote tooling and verified file identities. Recorded exact tooling SHA and source hashes | The old local focused worktree is still stale and dirty; see takeover notes below |
| Strict MkDocs rejected internal research Markdown | Excluded draft/review records from the rendered documentation site while retaining public JSON; validated with CI-pinned MkDocs packages | This preserves research in Git without exposing it as public navigable docs |
| Internal service access / test setup failures | Retried supported auth routes, including SSH where appropriate; kept index/auth failures distinct from package or code defects | On a genuine auth failure run `dev-login` and retry the same operation. A persistent 403 may require permission/VPN. Do not change dependency pins or indexes to bypass access |
| Similar package names pointed to unrelated repositories | November follow-up verified Python CFFI as `python-cffi/cffi`, Python Deprecation 2.1.0 as `briancurtin/deprecation`, and Minimist as `minimistjs/minimist` | The credits URL is sometimes a registry/docs page. Do not claim a GitHub source URL literally appears in a report when it was independently resolved |

The independent review's zero-queue/byte-identical result and its concrete attribution corrections coexisted. This is the central limitation of treating generator success as proof of a correct report.

## 6. Policy changes that must not be accidentally reversed

| Earlier approach / artifact | Later instruction or selected state |
|---|---|
| CSV-first implementation | Keep legacy CSV separate; use the JSON-native flow for the current local pipeline |
| Reusable CI implementation immediately | First deliver a local execution flow; a later separate chat agreed the CI task |
| Root resolution file as the active default | The supplied release-directory copy is the editable input; root copies in existing AWS branches are compatibility copies |
| Reuse another version's fields or nearby cache entry | Reuse exact-version facts; research new versions even if FOSSA fields look complete |
| Empty main holders / earlier absence sentence | Latest public wording is `No copyright holder stated in the distributed package.` |
| Substitute observed Go binary versions for FOSSA rows | Latest AWS 8.1.2 restores all 20 raw FOSSA Go identities. Binary records remain separate audit evidence |
| Add entries from UCC `licenses.txt` | Remove those additions. Do not use the attribution file as reverse inventory |
| Remove unverified non-Python rows | Retain them as non-blocking unverified observations; use reviewed artifact-bound exclusions for demonstrated absence |
| Demand exact version/code proof for every retained non-Python FOSSA row | The current optional presence check does not make that a blocker. It preserves FOSSA versions |
| Python follows only the source scan | With an artifact, use every packaged dist-info name/version; omit absent versions and add missing observed versions for legal review |
| Strip every Apache example placeholder | Latest instruction restores the complete official Requests document, including the appendix example; genproto/rpc's earlier footer cleanup remains |
| Extra disclosure attachment in the customer scorecard | User instructed this work to ignore that attachment; do not report it as an unfinished implementation requirement |
| CI agent resolves research automatically | Developer resolves locally, optionally with a skill; CI fails clearly until committed rules resolve the queue |
| Carry the PR's scan revision into release publication | Every CI run uses its own preceding scan: PR run and main release run are independent |
| Package inventory gate / standalone approval record in initial CI scope | Both were removed from that task; PR review is the resolution review mechanism |

Earlier reports with 259, 352, 289, 165, or 113 components are evidence of particular intermediate inputs/policies. They are not competing latest results. Several historical CSVs and scope reviews remain committed for audit; the current AWS 8.1.2 README explicitly marks the October gap table as superseded.

## 7. Latest saved AWS reports and exact remaining findings

Both latest public reports contain **132 components and 27 supporting notices**. There are 123 shared exact public name/version identities, identical across every public field in the latest saved comparison. Nine identities per side differ by reported version or module identity. Differences in FOSSA Go rows are not proof that the two released decoders differ.

| Property | AWS 8.1.2 | AWS 8.2.1 |
|---|---|---|
| Saved remote commit | `286b596d3a71f991f210a165178692fcc086afce` | `4819fc65695336ebbb7207d39d822fa46b24a7f9` |
| FOSSA scan revision | `9696691fe66df51ef5ba4c911eb353389e216a38` | `7a2be23e21ce035ab88c191efe9544a4ac6f67a8` |
| Tooling | `710082284dfd559e74e5c33055a16b8654337100` | Same |
| Public report SHA-256 | `333a2fec716b75f7b662ddabd3aa8d12fc54ba280ff400309c9a57807858ed27` | `909630ed4bba0af271f8014167d301651673612bc024c3bcf7e6c8d2d5eb97dc` |
| Primary TBD fields | None | None |
| Gap/final/queue exit | 1 | 1 |
| Blocking findings | Three notice-applicability questions plus two appendix findings | One known Requests appendix finding |

AWS 8.1.2 still needs resolution for:

- `commonmark 0.27.0`, `lib/normalize-reference.js`: known MIT grant/Mathias Bynens attribution, but this exact covered file has not been established in the released SPL.
- `commonmark 0.27.0`, `lib/from-code-point.js`: same applicability boundary.
- `mdurl 1.0.1`, `parse.js`: known MIT/Joyent adaptation, but released-code applicability remains unresolved.
- `google.golang.org/genproto/googleapis/rpc v0.0.0-20251202230838-ff82c1b0f217`: retained application-appendix heading triggers `APACHE_APPENDIX`; an earlier raw-footer cleanup is preserved.
- `requests 2.32.5`: the full official Apache document intentionally retains the appendix; the validator flags it.

AWS 8.2.1 has the last Requests finding only. Its receipt records no new unresolved attribution decisions from restoring that document. Requests' main text is **11,358 characters**, SHA-256 `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`; its separate NOTICE remains intact. Both reports use that exact full text.

The 33 specifically reviewed build/type entries are absent; both Babel runtime libraries remain. Multiple actual/reported versions are preserved rather than deduplicated by name. The examples include four FOSSA JavaScript multiple-version groups plus both cffi 1.17.1 and 2.0.0. This does not establish physical copies for the unverified JavaScript groups.

The selected Python policy retains the three reviewed additions `cryptography 45.0.6`, `requests 2.32.5`, and `cffi 1.17.1`. For cross-release reuse, 374 files in those distributions were compared byte-for-byte. The recorded 8.2.1 presence receipt has 64 present, 36 not-shipped and 68 unverified identities, including candidates before omissions; it is not the denominator of the 132-row public report.

The recorded tooling gate for `7100822` was **309 tests passed, 92.78% line coverage, all pre-commit hooks passed**. Saved report reproduction, checksum and strict documentation checks passed as recorded. Those results do not turn the current exit-1 report generation into a green run and do not establish current-head CI success.

## 8. Agreed CI automation task

The requested next engineering task was to generate and validate credits using the **FOSSA scan performed in the same CI run**, surface manual work, then update release documentation after complete generation.

1. On a PR targeting `main`, the existing scan runs. The credits step receives its exact FOSSA project locator and scanned revision and verifies the attribution response matches.
2. Apply the committed TA resolutions and produce a preview plus a queue. Fail the credits check clearly when legal fields, required notice reviews, new-version decisions or other agreed blockers remain.
3. Publish raw JSON, draft, queue and actionable diagnostics as artifacts/summary. The developer uses a reusable resolution skill locally, updates the TA configuration, reviews/regenerates the result, and commits the changes.
4. Every new commit triggers a new scan and generation using **that new run's revision**. Do not preserve an earlier PR scan as the release input.
5. After merge, the release push to `main` performs its own scan. Generate again using this run's scanned revision and actual release version.
6. Only after successful validation, add the versioned credits JSON under `docs/thirdpartycredits/`, update the relevant documentation link, and validate the documentation. Reruns should not duplicate changes.

```mermaid
flowchart LR
    A[PR CI scan] --> B[Fetch same-run JSON and apply resolutions]
    B --> C{Complete?}
    C -->|No| D[Fail with queue and artifacts]
    D --> E[Developer resolves locally and commits]
    E --> A
    C -->|Yes| F[PR review and merge]
    F --> G[New main release scan]
    G --> H[Generate with this run's revision and release version]
    H --> I{Complete?}
    I -->|Yes| J[Versioned JSON and docs link]
    I -->|No| D
```

**Explicit boundaries:** package inventory comparison and automated agent research in CI are outside this task. Do not make the separate UCC inventory PR a prerequisite for delivering the agreed CI flow. Use PR review for resolution approval rather than creating another committed approval record. Derive identity/version/project inputs from `.fossa.yml`, `app.conf`, workflow outputs and existing repository metadata where practical. Keep the configuration, public versioned report and docs link in the TA; keep intermediate artifacts/logs through CI. The precise job structure, artifact-retention mechanism, interface changes and docs update mechanism were intentionally left to the implementing engineer.

The local CLI currently assumes a release tag or matching explicit revision and a committed `app.conf` version. CI needs explicit **scan revision** and **build/release version** inputs, including pre-release PR builds; adapt that contract instead of relying on a not-yet-created tag. The pinned workflow currently exposes the FOSSA report URL, runs `fossa analyze` and text attribution, uploads `THIRDPARTY`, and later copies it into the package. Its existing `fossa-license-test` has `continue-on-error: true`. There is no JSON credits/docs job at `7100822`. The existing informational license result is not the required credits-completeness gate.

The user preferred validation integrated with the generator, including a validation mode, over adding a separate standalone report checker. The prototype now has that interface. Preserve raw/revision consistency checks while simplifying any metadata files for CI; reducing committed files must not remove provenance validation.

## 9. Inventory investigation and separate UCC work

The AWS/UCC audit demonstrated why lockfiles and `licenses.txt` were insufficient:

- Ordinary Python comes through Poetry exports and UCC installation; platform-specific cryptography/CFFI installations come through `globalConfig.json`; hooks can remove or replace installed code.
- UCC copies its own prebuilt frontend from its wheel. AWS additionally builds a custom frontend with a separate Rollup graph. These can ship different versions of the same package.
- The existing UCC `licenses.txt` is generated when the framework UI is built, then copied. It does not automatically cover Python, Go, AWS custom UI, or all copied code. It can cover dashboard chunks that UCC later omits.
- Exact custom source maps established missing names in `licenses.txt`: for 8.2.1, invariant, object-assign, react-event-listener, react-sortable-hoc, underscore and warning. Matching names still did not guarantee matching versions: styled-components 5.3.11 in the UCC attribution file versus 5.3.3 in the custom build, and React 18.3.1 versus 16.14.0.
- Checked-in native binaries and build-hook output paths matter. A newer go.mod or a successful compiler command does not prove the already-copied package output was replaced.
- The Syft experiment on the exact 8.2.1 SPL found 127 package records representing 53 distinct type/name/version identities, including Python and Go, but **zero npm/JavaScript records**. Its CycloneDX file had 223 components including files/applications. These are different measures, and the experiment did not solve bundled-JavaScript attribution.

That investigation led to a separate opt-in UCC feature:

```sh
ucc-gen build --source package --dependency-manifest
ucc-gen package --path output/<add-on-name>
```

It generates `dependency-manifest.json` after hooks/custom builds and verifies evidence before packaging. Python uses final installed metadata plus target WHEEL/platform validation. Frontend attribution follows surviving emitted source contributions through tree shaking and UCC prebundles. Go uses embedded module/replacement records in packaged binaries, without executing them. Unknown JavaScript or stale evidence is rejected under the enabled evidence contract; ordinary builds remain opt-out.

The implementation and review fixed real issues around copied/outside-build scripts, platform tags, version normalization, shared targets, stale manifests, environment propagation, map filenames, prebundle provenance and package archive verification. It also changes previously swallowed build/custom-UI failures to nonzero exits even without the inventory flag; consumers need to know that behavior change.

Recorded review validation at `2373f12` accounts for **815 backend passes / 5 skips** across an isolated gate and corrected targeted rerun, **487 UI tests** with two workers, Rollup 4 fixtures **17 passed**, Rollup 2 fixtures **16 passed / 1 skipped**, real core/library/context builds and wheel/npm archive checks. Earlier default-worker UI attempts had teardown failures and are not green runs. The observed core simplification comparison matched package sets across 21 chunks and 238 package versions; it was not universal equivalence proof or a controlled performance benchmark.

The latest recommendation was **option A**: use retained module ownership for ordinary core/custom builds; keep provenance maps for library/prebundle/context builds so consumer tree shaking can retain the original surviving owners. Keep platform validation, final-byte hashing, package-time verification, scoped environment restoration and failures on detected evidence gaps. That recommendation is preserved in the review evidence; the final chat did not implement the proposed simplification after recommending it.

On 2 December, PR #2120 is still a draft and the current head has completed failing Code Coverage, CI and TAs Regression Test runs; docs and CLA passed. Prior recorded logs identified runner/Python matrix configuration failures, but this handoff has not rediagnosed every failed job. AWS custom Rollup still needs registration of the public producer and a **published** UCC helper version pinned with its lockfile. The baseline npm root TypeScript declaration defect remains separate; the real context integration was validated through a JavaScript entry. Current mergeability must be resolved before integration.

## 10. Limitations and unfinished work

**Immediate report/tooling gaps.** Resolve the three AWS 8.1.2 notice-applicability questions and reconcile the validator's Apache appendix cleanup rule with the accepted full Requests document. Do not clear findings by dropping known terms, setting unsupported `confirmed` values, or treating no primary TBD as completion. Decide and document the intended genproto/rpc presentation alongside that validator work.

**Scope is conditional.** The latest reports intentionally retain unverified FOSSA identities. Python dist-info membership does not inventory vendored code or every native subcomponent. The non-Python package-presence check does not reverse-inventory missing packages or establish every reported exact version. Strict shipped-only completeness was not achieved by these report policies.

**Native closure remains research.** The historical audit identified cryptography/OpenSSL, Rust crates/runtime, a Windows CPython DLL, Go runtime and libffi questions. A symbol or lockfile can identify a candidate without establishing exact linked version or full obligations. The October table of 48 unrepresented rows included proprietary-policy distinctions and other categories; it was not 48 proven missing-license violations, and it is superseded as a current report-membership ledger.

**Embedded code and data remain case-dependent.** Deferred examples include chroma-js ColorBrewer/X11, numbro/Numeral.js/BigNumber, Ace modes/themes, jsPDF/Adobe, vfile/minpath, moment-timezone inside Splunk moment, embedded fast-deep-equal, Arrow/NumPy derivation and MapLibre notice coverage. Some notices are already retained conservatively. Absence of marker strings, imports, filenames or raw source does not establish removal from compiled output.

**Research reuse is not automatic scope approval.** An exact package version may reuse upstream legal facts, while exclusions and notice applicability depend on the TA artifact. Historical free-text rules can carry stale references. The determinism review proposed structured evidence for new additions and separation of upstream facts from artifact decisions; those proposals were not all implemented.

**Operational completion is open.** Shared tooling remains draft; its PR description is still the template. The AWS example PR is closed without merging, and this investigation did not establish why or identify a replacement. The CI orchestration/docs task remains open. UCC inventory is separate, draft, has failing CI, and still needs consumer rollout.

**Validation and approval remain different evidence.** Recorded successful schema checks, exact regeneration or test gates establish their specific technical results. They do not certify an exhaustive inventory, correct legal interpretation, customer acceptance or release approval. No additional mandatory legal-review gate is invented by this handoff.

## 11. Recommended takeover sequence

1. Read this document, the [cleanup assessment](fossa-credits-cleanup-assessment.md), and the pinned source links below. Start from the remote pinned commits, not an arbitrary local worktree or an older report with a similar name.
2. Confirm the intended scope with the agreed CI task above. Preserve the separate membership policies already recorded in the historical AWS examples; do not silently turn the initial CI task into a package-inventory project.
3. Reproduce the two saved report snapshots offline using `7100822`, their release-local configurations and exact SPLs. Expect exit 1 for the documented findings. Compare bytes and inspect named diagnostics rather than expecting a green generator.
4. Fix the reproducible validator/presentation mismatch and finish the 8.1.2 applicability decisions, or record the exact evidence still needed. Regenerate from configuration; do not hand-edit the public reports.
5. Finish review/packaging of tooling PR #557, including its description and the agreed checks. Determine how to carry forward the AWS example given PR #1775's unmerged closure.
6. Implement the same-run CI project/revision and generated-version contract; add the failing review queue, developer skill instructions and docs update. Verify PR and main-release paths and idempotent reruns on the pilot TA before wider adoption.
7. In the separate UCC workstream, resolve CI/mergeability and review option A. Publish the helper before pinning AWS's consumer integration. Keep the native/vendored research backlog explicit.

For remote changes, retain the existing working practice: signed local commits, local signature verification, and verification of the exact remote commit/PR head. The handoff is documentation; it does not change generator behavior or any TA report.

## 12. Reproduce the saved reports

Check out the tooling commit in a clean checkout and the corresponding AWS snapshot in another. Python 3.13 was used in the saved verification. Download the existing SPL separately; release archives are not included in the handoff bundle.

| Release asset | Expected SHA-256 |
|---|---|
| [AWS 8.1.2 SPL](https://github.com/splunk/splunk-add-on-for-amazon-web-services/releases/download/v8.1.2/Splunk_TA_aws-8.1.2.spl) | `ee25db5c8c3fc9ec0c1a41acb7e153f611cb51cac0f14b58c2de4c0a3ffbd40a` |
| [AWS 8.2.1 SPL](https://github.com/splunk/splunk-add-on-for-amazon-web-services/releases/download/v8.2.1/Splunk_TA_aws-8.2.1.spl) | `d305c66c13e022be4664a6c52135b43cda869fbb6c9b6bc82b30804c19de5b30` |

From the relevant AWS checkout, substitute one release at a time:

```sh
TOOLS=/path/to/addonfactory-workflow-addon-release
VERSION=8.1.2
SPL=/path/to/Splunk_TA_aws-8.1.2.spl
DRAFT="docs/thirdpartycredits/drafts/$VERSION/Splunk_TA_aws-$VERSION-credits-draft.json"
python3.13 "$TOOLS/scripts/generate_credits.py" validate \
  --draft "$DRAFT" --artifact "$SPL" --json > /tmp/credits-validation.json
# Inspect the expected exit-1 findings before continuing.
python3.13 "$TOOLS/scripts/generate_credits.py" generate \
  --draft "$DRAFT" --artifact "$SPL" --output-dir /tmp/credits-reproduction
# Inspect the expected exit-1 findings, then compare the written result.
cmp "/tmp/credits-reproduction/Splunk_TA_aws-$VERSION-credits.json" \
  "docs/thirdpartycredits/Splunk_ta_aws_3rd_party_libraries_$VERSION.json"
shasum -a 256 -c "docs/thirdpartycredits/drafts/$VERSION/SHA256SUMS"
```

Offline regeneration requires no FOSSA credential. New attribution retrieval uses `FOSSA_API_KEY` or a private token file as documented; never place a token value in arguments, settings or diagnostics. A successful fetch of an existing scan does not itself perform a fresh scan.

An older `codex/fossa-credits-focused` local checkout was inspected during handoff: its HEAD was `43c8dde`, with modified/untracked files, including newer-looking helpers. It was not the clean remote `7100822` source. Preserve unique local work before retiring such a checkout. Several AWS worktrees were also older than their saved remote report commits. The cleanup assessment records the preservation boundaries.

The main sources are the pinned [tooling runbook](https://github.com/splunk/addonfactory-workflow-addon-release/blob/710082284dfd559e74e5c33055a16b8654337100/runbooks/fossa-credits-json.md), [AWS 8.1.2 README](https://github.com/splunk/splunk-add-on-for-amazon-web-services/blob/286b596d3a71f991f210a165178692fcc086afce/docs/thirdpartycredits/drafts/8.1.2/README.md), [AWS 8.2.1 release records](https://github.com/splunk/splunk-add-on-for-amazon-web-services/tree/4819fc65695336ebbb7207d39d822fa46b24a7f9/docs/thirdpartycredits/drafts/8.2.1), and [UCC PR #2120](https://github.com/splunk/addonfactory-ucc-generator/pull/2120). Private companion conversation extracts preserve the discussions and corrections behind the summary; they are intentionally not committed to this reusable repository.

## Cleanup completed after handoff

The authorized 3 December cleanup removes superseded implementation plans and
consolidates duplicate consuming-TA records while preserving the reviewed
configuration and report bytes. Historical release records remain accessible
at the pinned pre-cleanup commits above. The release-directory configuration
is now the sole editable copy on the cleaned AWS branches; the root compatibility
copies were removed after caller review. See the [cleanup assessment](fossa-credits-cleanup-assessment.md)
for retained interfaces and the separate local preservation boundary.
