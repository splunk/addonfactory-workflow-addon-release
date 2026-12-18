# FOSSA credits future research and work

These are deferred investigations, not approved implementation requirements.
Keep consuming-TA component versions, scan/release revisions, findings and
review decisions in that TA's repository. The operating contract is in the
[JSON runbook](../runbooks/fossa-credits-json.md); implementation history and
the agreed initial CI scope are in the [handoff](fossa-credits-handoff.md).

## Native and runtime inventory

Determine which build inventories, binary inspection tools and scan inputs
can establish the distributed inventory across supported platforms. Account
for libraries, runtimes and vendored material bundled inside other packages.
Distinguish binary markers from proof of linked code, runtime components from
build/procedural-macro dependencies, and lockfile versions from embedded
version declarations. Treat forwarding libraries separately from runtimes.

Map confirmed components and applicable grants into the existing reviewed
resolutions/additions/notices contract before adding an inventory gate.
An observed subset is not a complete inventory. Build-time dependency
inventory is a separate workstream from the initial same-run FOSSA CI task.

## Embedded code, data and supporting notices

Determine whether the material covered by another grant is distributed,
including fragments, adaptations, data sets and compiled or bundled code.
Source included in an archive may count even when it is not executed.
Keep known terms separate from unanswered distribution or derivation questions.

Use exact source maps, emitted-module records, compiled-source evidence and
provenance comparisons. Absence of marker strings, direct imports or original
filenames does not prove removal. Name-based attribution manifests can hide
multiple versions and do not establish every embedded subcomponent's scope.
An algorithm reference alone does not establish copied expression.

The current notice contract supports `applicability: unresolved` and blocks
completion in that state. Establish evidence before choosing `confirmed` or
`not_shipped`. A conservatively retained notice is not a demonstrated omission.

## Repeatable research and reporting

Keep reusable exact-version upstream facts separate from artifact-bound
inclusion, exclusion and applicability decisions. Require stronger evidence
for new identities than a package-name attribution match. Investigate a
generic exact-artifact evidence collector only as a separate scoped change;
the proposed collector is not part of the current runtime.

Reconcile canonical Apache document presentation with the current appendix
cleanup finding. Preserve complete reviewed legal documents and genuine
attribution; do not clear findings by inventing a holder or dropping terms.
Other license families do not yet have universal full-body equivalence checks.

Historical execution plans are preserved in Git history. The runbook, skill,
tests and handoff are the maintained sources for the delivered behavior.
