# FOSSA credits cleanup assessment

Assessed 3 December 2026 against shared-tooling PR #557 at `710082284dfd559e74e5c33055a16b8654337100` and the saved AWS credits branches. The user authorized this cleanup on 3 December 2026. Completed file consolidation is recorded below; it does not alter report inclusion, license or notice decisions.

The intended maintained result is one reusable implementation, one current runbook and developer skill, and one self-contained evidence set per TA release. Old working directories, generated previews and design drafts should not compete with those sources of truth.

## Ownership boundary

| Location | Keep here | Keep elsewhere |
|---|---|---|
| Reusable workflow repository | Generic processors, validation data, synthetic tests/examples, developer skill, pinned shared research cache and its provenance, runbooks, handoff and research backlog | Real TA configuration, raw scans, generated credits, release-specific scope decisions and run receipts belong to the TA or its evidence archive |
| AWS TA release directory | The active release-local resolution file, public report, raw response and request provenance needed to reproduce it, current verification and any evidence supporting manual decisions | Downloaded release SPLs, extracted registries/source trees, disposable environments and repeated experiments can live in an external evidence archive or cache |
| Private handoff collection | Conversation extracts, decision history, historical experiments and cross-repository transfer evidence | Do not commit this archive wholesale into the public reusable repository |

## Reusable workflow repository

The live PR currently has 40 changed paths. The handoff and cleanup commits extend that branch's implementation without importing the old dirty worktree.

| Files / area | Recommendation | Reason and prerequisite |
|---|---|---|
| `scripts/generate_draft_credits.py`, `fossa_json_common.py`, `fossa_json_draft.py` | **Keep** | Exact-revision fetch, raw evidence and draft/provenance contract |
| `scripts/resolve_credits_gaps.py`, `fossa_review_queue.py`, `fossa_json_final.py`, `generate_credits.py` | **Keep** | Prefill, actionable queue, raw-baseline reconstruction, final generation and validation mode |
| `scripts/fossa_credits_validation.py`, `scripts/data/credits-validation/*` | **Keep** | Runtime validators and pinned reference data. Apache/SPDX files are inputs, not generated clutter |
| `scripts/fossa_artifact_scope.py` | **Keep for compatibility; keep optional** | The saved AWS reports depend on it. Package comparison is outside the initial CI task, but removing this module would break existing reproduction |
| `tests/test_fossa_*`, `test_resolve_credits_gaps.py`, `test_credits_validation.py`, `test_generator_validation_modes.py`, relevant cache tests | **Keep** | These cover observed failures and current contracts, including additions, stale drafts and Python membership |
| `.agents/skills/resolve-fossa-credits/` | **Keep** | This is the delivered developer resolution workflow, not a temporary agent transcript |
| Skill `data/pristine-cache.json.gz` and `pristine-cache-source.json` | **Keep together while lookup uses the bundled snapshot** | The compressed cache is an intentional pinned research dependency; removing it would break offline lookup. A future download mechanism needs equivalent provenance and availability guarantees |
| `runbooks/fossa-credits-json.md` | **Keep as the current operating runbook** | It documents the actual local contracts. Fix outdated command snippets by checking the current CLI; do not replace it with an old plan |
| `runbooks/examples/fossa-json-*.json` | **Keep** | Generic synthetic interface examples. Real AWS values should not return here |
| `scripts/process_fossa_report.py`, `runbooks/fossa-credits.md`, `runbooks/examples/fossa-license-resolutions.json`, `tests/test_process_fossa_report.py` | **Retain until an explicit CSV deprecation decision** | These form a supported, documented legacy route. JSON being preferred is not proof that the CSV contract can be removed safely |
| `docs/fossa-credits-handoff.md` | **Keep** | Consolidated takeover context and clear implemented/planned boundaries |
| `docs/fossa-credits-future-work.md` | **Keep, then generalize** | Preserve unresolved research topics. Move exact TA versions/findings into TA evidence and make this a short generic backlog |
| `docs/superpowers/plans/2026-10-27-local-fossa-json-credits.md` | **Archive outside maintained docs; removable from the branch after reference review** | Implementation-session instructions and intermediate design, largely superseded by runbook/handoff. Preserve any unique decision rationale first |
| `docs/superpowers/specs/2026-10-27-local-fossa-json-credits-design.md` | **Archive with the preceding plan** | Historical design snapshot with examples and assumptions that can conflict with later policy |
| `docs/superpowers/plans/2026-11-03-python-dist-info-credits.md` | **Archive after checking rationale and tests** | Preserve the selected Python metadata policy in runbook/handoff and tests; the execution checklist need not remain operational guidance |
| A proposed `collect_fossa_evidence.py` | **No file to clean up** | It was a design proposal, not part of the delivered tree. Do not create it just to reproduce an old plan |

Do not conflate cleanup with resolving the Apache validator mismatch, removing optional artifact checks, changing membership policy, or restructuring the large skill. Those changes can alter behavior and require their own scoped implementation and checks.

## AWS repository and release records

The saved 8.2.1 PR has 28 changed paths. Its public report and research records remain on the branch, but PR #1775 is closed without merging. The saved 8.1.2 remote branch contains the later 132-component report. Establish how the maintained AWS change will be delivered before removing either branch.

| Files / area | Recommendation | Reason and prerequisite |
|---|---|---|
| `docs/thirdpartycredits/Splunk_ta_aws_3rd_party_libraries_<version>.json` | **Keep one public report per intended release** | These are release outputs. Regenerate from reviewed rules; do not hand-edit or deduplicate across releases by name |
| `docs/thirdpartycredits/drafts/<version>/fossa-license-resolutions.json` | **Keep as the editable source** | This is the user-selected release-local configuration contract |
| Repository-root `fossa-license-resolutions.json` | **Candidate for removal after caller migration** | It duplicates the release-local configuration. Confirm scripts/docs/automation no longer read it, then update any receipts/checksums affected by removal |
| `.fossa-credits.json` | **Keep for the current local prototype** | The existing draft command uses it. The future CI task may derive inputs from repository metadata; remove this file only after that interface exists |
| Raw `*-fossa-attribution.json` plus `*.request.json` | **Keep an immutable reproducible copy** | The final generator checks the bytes and provenance. If moved out of Git, the replacement needs durable access and verified hashes; removing them alone breaks regeneration |
| `*-credits-draft.json` | **Keep under the current CLI contract** | Although generated, the current command accepts it as the entry point and reconstructs the raw baseline through it. It becomes disposable only after a supported replacement interface is delivered |
| `verification.json`, current queue/diagnostics, current scope decisions and exact-artifact evidence | **Keep the minimum current set** | It explains exit 1, manual attributions, additions/exclusions and notice applicability. Reduce by tracing actual references, not by filename alone |
| `SHA256SUMS` | **Keep and regenerate when the retained set changes** | Repository-relative paths must match the retained source tree. Checksum validity alone does not establish legal completeness |
| `scope-review/archive-manifest.json`, `build-trace.json`, `emitted-code-comparison.json`, `scope-evidence.json`, `source-maps.json`, `scope-table.csv` | **Archive or retain according to active references** | Large files may be the only support for reviewed exclusions. Keep a compact current explanation plus durable referenced evidence before removing their Git copies |
| `python-distribution-review.json` | **Keep while relying on cross-release reuse** | Supports the exact three Python additions and the recorded 374-file comparison |
| `approved-resolution-changes.json`, dated resolution-change logs and old comparison CSVs | **Historical; consolidate into the archive** | Git/PR review is the approval mechanism. These files are not a new required approval gate. Preserve unique rationale and update references before deletion |
| Duplicate `gap-resolution-queue.txt` / `review-queue.txt` and stderr variants | **Consolidate after verifying equality and intended meaning** | Keep one current queue and diagnostics set with the generation receipt. Similar names do not guarantee identical contents |
| Review copy of final JSON beside the public JSON | **Candidate for removal if byte-identical** | Keep one canonical public report; teach local commands/documentation where to compare it and update checksums |
| `.pre-commit-config.yaml` raw-response EOF exception | **Keep while hash-pinned raw bytes remain tracked** | Removing it can rewrite evidence and invalidate provenance |
| `mkdocs.yml` draft-directory exclusion | **Keep while internal review Markdown remains in the docs tree** | This fixed a strict documentation build failure and keeps the public JSON available |
| Old `scope-review.md`, `exclusion-evidence.md`, `unrepresented-rows.csv` describing the October 8.1.2 state | **Historical archive candidates** | Current README says they do not describe current membership/findings. They must not masquerade as current work remaining |

The oldest reports, the 165/259/289/352-row experiments and their configurations are useful history but must not be offered as alternative current release reports. The latest saved examples each have 132 components and 27 notices, with their documented nonzero validator status.

## Local worktrees and scratch material

Read-only inspection found the following preservation boundaries:

- The old `codex/fossa-credits-focused` checkout is at `43c8dde` with 20 dirty/untracked paths. Five checked paths, including `resolve_credits_gaps.py`, are byte-identical to `7100822`; another queue helper differs only by trailing blank lines. Several other files contain older implementations that would remove already-published validation and Python membership if copied wholesale. Preserve any unique edits as a patch/archive, then retire the obsolete checkout; do not commit its entire dirty tree over the current branch.
- The older `codex/fossa-credits-parser` checkout has staged, unstaged and untracked work. It is an archive candidate only after preserving both index and working-tree state plus untracked skill data. A plain `git diff` or branch push does not preserve all three.
- The AWS 8.2.1 update checkout is at an older commit and is dirty: draft changes, an untracked release-local configuration, and `gap-resolution-check-2026-11-02/`. Compare them against the saved remote report/configuration and preserve unique evidence before retirement.
- The 8.1.2 rescan, early 8.1.2 credits, early 8.2.2 credits/resolution and refreshed 8.1.2 checkouts inspected were clean. Their directories can be retired once all unique commits are preserved, no active chat uses them, and their artifact/evidence paths are no longer required. A clean tree is not proof that a branch has no unique commits.
- The detached 8.2.1 push checkout matches saved commit `4819fc65` and was clean. It is the clearest local reference for that saved report, so retain it until another canonical checkout or archived Git snapshot is verified.
- Missing temporary worktree registrations can be pruned separately after checking `git worktree list --porcelain`; pruning registration is not the same as deleting a branch or existing directory.

Across 13 selected top-level AWS artifact directories, the inspection counted approximately 457 MB of files. This is a scoped subtotal, not a complete disk-usage inventory, and it does not account for all ignored build environments or related directories elsewhere. The largest measured groups were the 8.2.1 FOSSA research directory (about 170 MB) and the historical 8.1.2 audit (about 115 MB).

Local cleanup candidates include downloaded SPLs/upstream archives that can be retrieved by immutable URL and verified hash, extracted trees, temporary virtual environments, repeated reproduction directories, intermediate previews and copied UI/source snapshots. Keep original research unavailable elsewhere, the exact final inputs, and evidence for unresolved or manually chosen decisions. The small curated handoff ZIP is useful for transfer but does not contain every original archive or native build artifact.

Unrelated dirty work exists in both primary checkouts: reusable-workflow migration plans and workflow edits, and AWS CloudTrail/performance/test files. Those are outside this FOSSA cleanup and must be left to their own owners.

## Recommended cleanup order

1. Commit this handoff and assessment on top of the current tooling branch without importing stale local changes.
2. Preserve dirty historical worktrees with staged/unstaged patches, untracked files, commit IDs and a manifest. Check for active chats before archiving/removing worktrees.
3. Choose the maintained AWS PR/branch path and verify current inputs. Keep the 8.1.2 and 8.2.1 report snapshots until their replacements are explicit.
4. Archive superseded plans/reports and consolidate duplicate current files. Update callers, README links, configuration sources and checksum receipts together.
5. Remove reproducible caches and extracted copies after checking the durable archive. Prune only confirmed missing worktree registrations.
6. Treat CSV deprecation, removal of root compatibility configuration, optional artifact-check simplification, and future CI inputs as separate compatibility changes.

## Applied cleanup

- Removed the three superseded execution plan/specification files listed above
  after reference review. Their complete contents remain in the parent Git
  history; the runbook, skill and tests retain the operating contracts.
- Generalized the future-work document and retained its unresolved topics.
- Consolidated both active AWS credits branches around the release-local
  configuration, canonical public report and current review queue. Historical
  records remain accessible at their pre-cleanup commits; active scope and
  attribution evidence remain in each release directory.
- Preserved local research and staged/unstaged/untracked worktree states in a
  private transfer archive before retiring obsolete local material.

The CSV route, optional artifact checker, pinned cache/reference data and tests
remain supported. No license, notice, membership or release-output content was
changed by this cleanup. Remote heads and validation results are recorded in
the cleanup completion receipt.
