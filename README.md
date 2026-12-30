<!-- TOC -->
* [Reusable workflow](#reusable-workflow)
  * [TA Developer Git workflow best practices](#ta-developer-git-workflow-best-practices)
    * [Git Branches](#git-branches)
    * [Default flow. Independent work](#default-flow-independent-work)
    * [Default flow. Dependent on develop](#default-flow-dependent-on-develop)
    * [Backporting to old releases](#backporting-to-old-releases)
  * [[Internal] Development flow](#internal-development-flow)
  * [Work intake](#work-intake)
* [Spec reusable-build-test-release](#spec-reusable-build-test-release)
  * [Workflow Inputs](#workflow-inputs)
  * [Workflow Secrets](#workflow-secrets)
  * [Contributing and validation](#contributing-and-validation)
  * [General troubleshooting](#general-troubleshooting)
  * [[Job] validate-custom-version](#job-validate-custom-version)
  * [[Job] check-splunktafunctionaltests-exists](#job-check-splunktafunctionaltests-exists)
  * [[Job] check-docs-changes](#job-check-docs-changes)
  * [[Job] setup-workflow](#job-setup-workflow)
  * [[Job] validate-pr-title](#job-validate-pr-title)
  * [[Job] comment-on-jira](#job-comment-on-jira)
  * [[Job] meta](#job-meta)
  * [[Job] fossa-scan](#job-fossa-scan)
  * [[Job] fossa-credits](#job-fossa-credits)
  * [[Job] fossa-license-test](#job-fossa-license-test)
  * [[Job] fossa-vulnerability-test](#job-fossa-vulnerability-test)
  * [[Job] compliance-copyrights](#job-compliance-copyrights)
  * [[Job] lint](#job-lint)
  * [[Job] security-detect-secrets](#job-security-detect-secrets)
  * [[Job] security-sast-semgrep](#job-security-sast-semgrep)
  * [[Job] build](#job-build)
  * [[Job] AppInspect](#job-appinspect)
  * [[Job] AppInspect API](#job-appinspect-api)
  * [[Job] run-gs-scorecard](#job-run-gs-scorecard)
  * [[Job] setup](#job-setup)
  * [[Job] test-unit-python3](#job-test-unit-python3)
  * [[Job] run-btool-check](#job-run-btool-check)
  * [[Job] run-spl2-tests](#job-run-spl2-tests)
  * [[Job] run-knowledge-tests](#job-run-knowledge-tests)
  * [[Job] run-ui-tests](#job-run-ui-tests-)
  * [[Job] run-modinput-tests](#job-run-modinput-tests-)
  * [[Job] run-ucc-modinput-tests](#job-run-ucc-modinput-tests-)
  * [[Job] run-spl2-integration-tests](#job-run-spl2-integration-tests)
  * [[Job] run-upgrade-tests](#job-run-upgrade-tests)
  * [[Job] run-scripted-input-tests-full-matrix](#job-run-scripted-input-tests-full-matrix)
  * [[Job] plan-rfct](#job-plan-rfct)
  * [[Job] run-rfct](#job-run-rfct)
  * [[Job] publish-rfct-cim-docs](#job-publish-rfct-cim-docs)
  * [[Job] pre-publish](#job-pre-publish)
  * [[Job] publish](#job-publish)
  * [Vendor Addon Matrix tests](#vendor-addon-matrix-tests)
<!-- TOC -->
# Reusable workflow

This repository stores reusable `build-test-release` workflow, which is used to build, test and release Splunk add-ons.

Workflow is used by add-ons created and managed by [addonfactory repository template](https://github.com/splunk/addonfactory-repository-template).

Workflow defines jobs which perform security code scanning, execute different types of tests, build add-on package and make a GitHub release.

## TA Developer Git workflow best practices

* Always prefer Fast Forward to Merge commit. Preference towards linear history.
* Never squash merge multiple independent features. i.e. never squash merge develop -> main. 

### Git Branches
* `main` - Latest released TA commit. Events:
  * `merge` triggers TA build release (GitHub tag and release artifacts)
* `develop` - Next version `Work in Progress`. Can be created / removed at will, tracks `main`
  * `merge` triggers TA `Beta` build release (GitHub tag and release artifacts)
* `release/{VERSION}` - Custom release scenario. **Example:** 2 releases in process, i.e. backport and next patch/minor/major.


### Default flow. Independent work
```mermaid
gitGraph
    checkout main
    commit id: "A" tag: "v1.0.0"
    commit id: "B" tag: "v1.1.0"

    branch develop
    checkout develop
    commit id: "chore: pipeline-update"
    commit id: "feat: feat-C" tag: "v1.2.0-Beta-1"

    checkout main
    branch feat/my-feat-D
    checkout feat/my-feat-D
    commit id: "feat: feat-D"

    checkout develop
    merge feat/my-feat-D tag: "v1.2.0-Beta-2"
  
    checkout main
    commit id: "docs: docs-update"

    checkout develop
    merge main
    
    checkout main
    merge develop tag: "v1.2.0"
    
```

### Default flow. Dependent on develop
When the feature is justifiably dependent on `develop`, for example: adding UI tests to an existing feature.
```mermaid
gitGraph
    checkout main
    commit id: "A" tag: "v1.0.0"
    commit id: "B" tag: "v1.1.0"

    branch develop
    checkout develop
    commit id: "chore: pipeline-update"
    commit id: "feat: feat-C" tag: "v1.2.0-Beta-1"

    branch test/my-feat-C-ui-tests
    checkout test/my-feat-C-ui-tests
    commit id: "test: my-feat-C-ui-tests"

    checkout develop
    merge test/my-feat-C-ui-tests
  
    checkout main
    commit id: "docs: docs-update"
    commit id: "fix: important fix" tag: "v1.1.1"

    checkout develop
    merge main
    
    checkout main
    merge develop tag: "v1.2.0"
```

### Backporting to old releases
Bugfix needing a backport patch release `1.1.1` and releasing next `2.1.0`. For example there is a business reason to provide support for `1.1.0`
```mermaid

gitGraph
    checkout main
    commit id: "A" tag: "v1.1.0"
    branch release/v1.1.1 order: 4
    checkout main
    commit id: "B" tag: "v2.0.0"
    branch develop

    checkout develop


    checkout main
    branch fix/important-fix
    checkout fix/important-fix
    commit id: "fix: important fix"

    checkout develop
    merge fix/important-fix tag: "v2.1.0-Beta-1"
    
    checkout main
    merge develop tag: "v2.1.0"
    
    checkout release/v1.1.1
    cherry-pick id: "fix: important fix" tag: "v1.1.1"
```


## [Internal] Development flow

* All the changes should first go to the `develop` branch (using "squash commit"), `main` branch should contain stable code
* Official releases are made from `main` branch (when it's time to rollout new template changes):
  * create a PR from `develop` to `main`
  * test it
  * get all the approvals from the team
  * then merge it using "merge commit" option
* If bugfix release is needed:
  * make a change
  * test it
    * pull-request scenario
    * push scenario
    * release scenario (test-addonfactory-repository)
  * create a PR to the `main` branch
  * get all the approvals from the team
  * merge it using "squash commit" option
  * backport the change back to the `develop` branch
  * new version of the workflow is going to be released (v4.17.0 (before) -> v4.17.1 (after)) and it will automatically applied to all the repositories

## Work intake

Create and track repository work in the [Jira `ADDON` project](https://splunk.atlassian.net/jira/software/c/projects/ADDON/issues).
Jira is the authoritative intake and status record; GitHub issue creation is disabled for this repository.
Pull-request titles must include the corresponding `ADDON-XXXXX` key, and merged commits report their references
back to Jira. Do not disclose a suspected security vulnerability in Jira or a public GitHub item; use the
organization's approved private security-reporting channel.

# Spec reusable-build-test-release
## Workflow Inputs
* `marker` - list of markers used to parallelize modinput tests
* `ucc-modinput-marker` - list of markers used to parallelize ucc modinput tests
* `ui_marker` - list of markers used to parallelize ui tests
* `custom-version` - version used for release on manual workflow trigger (format: `x.x.x`)
* `fossa-credits-tooling-sha` - immutable 40-character commit SHA of this repository used by the credits generator when the TA has `.fossa-credits.json`
* `execute-tests-on-push-to-release` - enable tests on push to `release/*` branch - default `false`
* `k8s-environment` - k8s environment for testing, choices: `production` (default) or `staging`
* `k8s-manifests-branch` - k8s-manifests branch for testing, default `v4.5`
* `scripted-inputs-os-list` - list of OSes used for scripted inputs tests (default includes ubuntu 16.04–24.04 and redhat 8.4–9.5)
* `upgrade-tests-ta-versions` - list of TA versions (format `X.X.X`) used as starting points for upgrade tests; e.g. `['7.6.0', '7.7.0']`
* `wfe-run-on-splunk-latest` - when `true` forces WFE tests to run only on the latest Splunk version; when `false` runs on all supported Splunk versions required for release; default `false`
* `python-version` - Python version for package build and unit tests. Supports `3.9` and `3.13`, with `3.13` as the default.
* `test-python-version` - Python version for pre-commit, WFE test tooling, and test dependencies. Supports `3.9` and `3.13`, with `3.13` as the default.
* `spl2-generate` - when `true` enables SPL2 generation, default `false`
* `gs-image-version` - TA Validator Docker image tag in ECR, default `1.6.0`
* `gs-version` - TA Validator tool version, default `0.3`
* `rfct-image` - full `ta-automation/rfct` ECR image pinned by SHA256 digest. Defaults to the
  published `1.1.0` digest. WFE pulls it using the cluster image-pull identity.

RFCT runs automatically for trusted PRs targeting `main` and pushes to `main` when the planner finds
relevant changes. It compares the current build with the highest usable stable release and reuses
`k8s-environment` and `k8s-manifests-branch` for provisioning and runtime helpers.

### Python migration contract

The package build now defaults to Python 3.13. Each input has its own default.
Set `python-version: "3.9"` to build and run unit tests on 3.9 while pre-commit
and WFE use 3.13. Set `test-python-version: "3.9"` when test tooling needs 3.9,
and set both inputs to `"3.9"` when both paths need it. Invalid values fail in
`setup-workflow` before pre-commit, build, unit tests, or WFE submission.

Deploy the coordinated WFE templates and images before adopting this release.
SPL2 uses its separate image compatibility mapping in the WFE templates.
The Splunk version and its server configuration determine which interpreter
executes the add-on inside Splunk.

Unit tests run once on the selected version. The JUnit artifact is named
`test-results-unit-python_<selected-version>`: `test-results-unit-python_3.13`
for the default or `test-results-unit-python_3.9` for the override. The removed
parallel 3.13 job no longer guarantees a `_3.13` artifact for a 3.9 caller.
Artifact consumers must select the configured version or match
`test-results-unit-python_*`.

## Workflow Secrets

All secrets below are declared `required: true` under `on.workflow_call.secrets` and must be passed by
the calling repository's workflow (see [addonfactory-repository-template](https://github.com/splunk/addonfactory-repository-template)).

* `GH_APP_CLIENT_ID`, `GH_APP_PRIVATE_KEY` - GitHub App credentials used to mint short-lived installation
  tokens (`actions/create-github-app-token`) for the `run-gs-scorecard` and `publish` jobs, replacing a
  long-lived PAT.
* `SEMGREP_PUBLISH_TOKEN` - Semgrep token used by the `semgrep` job to run SAST scanning.
* `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION` - AWS credentials used across the
  `build`, `run-btool-check`, `run-knowledge-tests`, `run-ui-tests`, `run-modinput-tests`,
  `run-ucc-modinput-tests`, `run-upgrade-tests`, and `run-scripted-input-tests-full-matrix` jobs to upload
  build/test artifacts to S3 and to configure AWS for k8s-based test execution.
* `OTHER_TA_REQUIRED_CONFIGS` - suffix appended to the Splunk version string (e.g. in artifact/job-summary
  names) across the same k8s-based test jobs listed above, to disambiguate a TA-specific Splunk
  configuration variant.
* `FOSSA_API_KEY` - API token for the FOSSA app, used by the `fossa-scan` job for license/vulnerability
  scanning.
* `SA_GH_USER_NAME`, `SA_GH_USER_EMAIL`, `SA_GPG_PRIVATE_KEY`, `SA_GPG_PASSPHRASE` - service-account git
  identity and GPG signing key used to sign the semantic-release commit in the `publish` job (also used by
  `SA_GH_USER_NAME` alone as the AppInspect API username in `run-gs-scorecard`).
* `SPL_COM_USER`, `SPL_COM_PASSWORD` - splunk.com credentials used by the `appinspect-api` job (AppInspect
  API submission) and by the `run-gs-scorecard` job (as `APPINSPECT_USER`/`APPINSPECT_PASS`).
* `GSSA_AWS_ACCESS_KEY_ID`, `GSSA_AWS_SECRET_ACCESS_KEY` - separate AWS credentials (distinct from the
  `AWS_*` secrets above) scoped to the `run-gs-scorecard` job, used to pull the GS Scorecard Docker image
  from its ECR registry.
* `ATLASSIAN_EMAIL`, `ATLASSIAN_TOKEN` - Atlassian user credentials used by the `comment-on-jira` job to
  post commit-reference comments and RFCT outcome links on Jira tickets; the user needs comment permission
  on `https://splunk.atlassian.net`.

Set the calling TA repository variable `RFCT_CIM_REVIEWERS` to a JSON array or comma-separated list of
GitHub usernames for the CIM SMEs. The release workflow uses a short-lived GitHub App token with
contents and pull-request write permissions to update the generated documentation branch and request
reviews; no personal GitHub token is stored.

RFCT uses the existing `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and `AWS_DEFAULT_REGION`
for WFE input/artifact transport and Argo-token acquisition in the selected `k8s-environment`.
It does not require separate GitHub ECR credentials. The WFE cluster must be authorized to pull
`ta-automation/rfct`; endpoint credentials stay in cluster-mounted secrets and are never staged
in the comparison request or uploaded with results.

## Contributing and validation

Maintainers should follow [`AGENTS.md`](AGENTS.md) for local validation, reusable-workflow wiring, scenario-specific TA
E2E testing, evidence requirements, cleanup, and the workflow/template release handoff.

## General troubleshooting

* For each stage there are logs which provides list of failures or link the test report for the stage or more details like error code regarding what caused the stage to fail.
* Check if there is any similar issue reported to GitHub repo for the action by other users.
* If you are not sure what to do, please use `go/addon/help`.

## [Job] validate-custom-version

**Description:**

- Runs only when `custom-version` input is provided (manual `workflow_dispatch` trigger).
- Validates that the value matches semantic version format `X.X.X` and that the version tag does not already exist in the repository.

**Pass/fail behaviour:**

- Fails if the version format is invalid or the tag already exists, preventing duplicate releases.

**Artifacts:**

- No additional artifacts.


## [Job] check-splunktafunctionaltests-exists

**Description:**

- Checks whether the deprecated `splunktafunctionaltests` package is referenced in `poetry.lock` or `dev_deps/requirements_dev.txt`.
- This package must **not** be used for modinput tests. See the [Slack notice](https://splunk.slack.com/archives/C081JT7R69Z/p1754662758743839) for context.

**Pass/fail behaviour:**

- Fails with a warning if `splunktafunctionaltests` is detected, blocking the pipeline until the dependency is removed.

**Artifacts:**

- No additional artifacts.


## [Job] check-docs-changes

**Description:**

- Job that is checking if the PR only contains the changes in the docs related files.
- If PR only contains the changes in the docs related files then TA build related tests (KO, Modinput, UI etc.) will be skipped.

## [Job] setup-workflow

**Description:**

- Job that decides which tests to be executed in the workflow based on the available test types in the TA, PR labels and the docs-only check.

* All tests are executed by default when (controlled from [here](https://github.com/splunk/addonfactory-repository-template/blob/main/enforce/.github/workflows/build-test-release.yml))
  * PR target branch is `main` (unless `use_labels` label is used then specific test labels (see below) should be added to execute specific test types) 
  * triggering event is push to `main` branch 
  * triggering event is push to `develop` branch 
  * triggering event is push event to `release/*` branch 
    * only when `execute-tests-on-push-to-release` is set to 'true'
    * when `execute-tests-on-push-to-release` is set to 'false' tests will not be triggered
  * triggering event is workflow_dispatch (used to create custom release version)
  * schedule event (controlled from [here](https://github.com/splunk/addonfactory-repository-template/blob/main/tools/jinja_parameters.yml))
* To trigger specific test type
  * add to PR one or multiple of the following labels:
    * `execute_unit` - unit tests
    * `execute_knowledge` - knowledge / KO tests
    * `execute_spl2` - SPL2 tests
    * `execute_ui` - UI tests
    * `execute_modinput_functional` - modinput functional tests
    * `execute_ucc_modinput_functional` - UCC modinput functional tests
    * `execute_scripted_inputs` - scripted inputs tests
    * `execute_upgrade` - upgrade tests (not run on push to `main` or scheduled runs)
    * `execute_gs_scorecard` - Gold Standard Scorecard (always runs on push to `main`)
    * `execute_all_tests` - all available test types
    * `use_labels` - when combined with a PR to `main`, enables label-based selective test execution instead of running all tests
    * `exit-first` - stop pytest execution on the first failure (`-x` flag)
  * there is no need to add labels when PR's target branch is `main` (all tests except upgrade tests run by default)

## [Job] validate-pr-title

**Description:**

- Runs only on pull request events.
- Validates the PR title conforms to the [Conventional Commits](https://www.conventionalcommits.org/) specification, which is required for semantic release to correctly determine the next version number.
- Also validates that a single commit PR has a matching commit message.

**Action used:** https://github.com/amannn/action-semantic-pull-request

**Pass/fail behaviour:**

- Fails if the PR title does not follow conventional commit format (e.g. `feat:`, `fix:`, `chore:`, etc.) or if it is marked as WIP.

**Artifacts:**

- No additional artifacts.


## [Job] comment-on-jira

**Description:**

- Runs only on push events to `main` or `develop`.
- Scans the commit messages in the push for an `ADDON-XXXXX` Jira ticket reference (5-6 digits) and posts a comment on each referenced ticket (e.g. "*author* mentioned this issue in a commit of *repo* on branch *branch*:") linking back to the commit (and originating PR, if found).
- Requires the `ATLASSIAN_EMAIL` and `ATLASSIAN_TOKEN` secrets to be configured; the Atlassian user needs comment permission on the referenced tickets in `https://splunk.atlassian.net`.

**Pass/fail behaviour:**

- Never fails the workflow: a failed Jira API call only logs a warning.

**Artifacts:**

- No additional artifacts.


## [Job] meta

**Description:** 

- Determines which Splunk and SC4S versions to run tests with.
- Outputs matrices for supported and latest Splunk versions, SC4S versions, and vendor matrices for modinput/UI tests. The modinput matrix may expand a Splunk version into multiple entries when `server_conf_python_versions` variants (e.g. `python3`, `force_python3`) are configured, each run with the matching `python.version` set in `server.conf`.
- On schedule events, always uses latest Splunk only. On PRs to `main` or `release/*`, or push to `main`/`develop`/`release/*` (the latter only when `execute-tests-on-push-to-release` is `true`), uses the full supported matrix (unless overridden by `wfe-run-on-splunk-latest` input).

## [Job] fossa-scan

**Description:**

- This action scans a project for third party components and creates report the with the results. This file job uses `.fossa.yml` configuration file

- The scan is bound to the checked-out Git commit through FOSSA's explicit `--revision` option. The job verifies the revision returned by FOSSA and exposes the FOSSA project locator and scan revision as job outputs; the metadata JSON is also uploaded as `fossa-scan-metadata` for downstream provenance.

- Detected issues can be found in FOSSA app site https://app.fossa.com/. Link to direct report is generated per job and printed in logs

- Also runs `fossa test --debug` in a dedicated step (only when analyze succeeds) and uploads its output as the `fossa-test-output` artifact for downstream parsing by `fossa-license-test` and `fossa-vulnerability-test`

**Pass/fail behaviour:**

- This stage fails if FOSSA cannot create report - for example some internal FOSSA error

**Troubleshooting steps for failures if any:** 

- The error log is present in the stage as well user should be able to run FOSSA in local environment with FOSSA CLI tool https://github.com/fossas/fossa-cli


**Artifacts:**

```
THIRDPARTY
fossa-test-output
fossa-scan-metadata
```

## [Job] fossa-credits

**Description:**

- Runs for PRs targeting `main` and release builds from `main` when the TA contains `.fossa-credits.json`.
- Uses the exact revision and FOSSA project locator returned by the same run's successful scan. It rejects a different FOSSA revision or TA checkout.
- Applies the TA-owned `.fossa-license-resolutions.json`, produces a credits preview, and fails when fields remain unresolved. A failed job still uploads its attribution response, request metadata, draft, generated JSON, review queue, and diagnostics.
- On a successful release, prepares a versioned JSON file under `docs/thirdpartycredits/`, updates the configured release-notes index, and opens a reviewable documentation PR. The publisher refuses to overwrite different credits for the same version.
- The caller must pin `fossa-credits-tooling-sha` to a reviewed immutable commit. The feature is enabled per TA by `.fossa-credits.json`.

**Pass/fail behaviour:**

- Fails on invalid or mismatched scan provenance, malformed resolution configuration, FOSSA/API failures, or unresolved credit fields.
- Does not perform package inventory comparison or make licensing decisions.

**Artifacts:**

```
fossa-credits-<run-id>-<run-attempt>
```

See [FOSSA credits CI runbook](runbooks/fossa-credits-ci.md) and the `resolve-fossa-credits` skill.

## [Job] fossa-license-test

**Description:**

- This job parses the `fossa-test-output` artifact produced by `fossa-scan` and extracts the `COMPLIANCE ISSUES` section to identify active license findings.

- It publishes license-only results in the CI job summary and job log so CI can distinguish license compliance findings from vulnerability findings.

**Pass/fail behaviour:**

- This stage fails if active FOSSA licensing issues are found. The job result is informational only — license issues do not block release.

**Troubleshooting steps for failures if any:**

- Review the job log and job summary. Both display the project details and all active license findings. License issues should be checked by the legal team.

## [Job] fossa-vulnerability-test

**Description:**

- This job parses the `fossa-test-output` artifact produced by `fossa-scan` and extracts the `SECURITY ISSUES` section to identify active vulnerability findings.

- It publishes vulnerability-only results in the CI job summary and job log so CI can distinguish security findings from license compliance findings.

- Known false positives are read from the calling repository's `package/lib/exclude.txt`, with one package name per line (for example, `urllib3`). Repositories without this file use no exceptions.

**Pass/fail behaviour:**

- This stage fails if any active FOSSA vulnerability issues are found at any severity level. CI continues regardless (`continue-on-error: true`) — the failure is surfaced via the job summary and log.

- Release is blocked in `pre-publish` when any active vulnerability issues are reported, regardless of severity.

**Troubleshooting steps for failures if any:**

- Review the job log and job summary. Both display the project details and all active vulnerability findings. Vulnerabilities should be triaged by TA-dev or TA-qa with prodsec support when needed.


## [Job] compliance-copyrights

**Description**

- This action runs the reuse lint command over your repository to check the following information:

  - Is copyright and licensing information available for every single file?

  - Do license texts exist for all found license identifiers?

  - Are there any other problems with detecting copyright and licensing information?

  - This action uses the REUSE helper tool. For more features, please install the tool locally.

**Action used** https://github.com/fsfe/reuse-action


**Pass/fail behaviour**

- If there exists a file missing copyright and licensing information this stage will fail.

- Adding copyright and licensing information to the files should fix the stage.

i.e <img src="images/compliance-copyrights/license.png" alt="license" style="width:200px;"/>

**Exception file:** 

- For files which can't have copyrights inside we can add them in `.reuse/dep5` to ignore false positives.

- ref: https://github.com/splunk/splunk-add-on-for-microsoft-sysmon/blob/main/.reuse/dep5

**Artifacts:**

- No additional Artifacts.


## [Job] lint

**Description:** 

- Uses [pre-commit](https://pre-commit.com) to run linters (Python, Java, JS and others)

**Action used** https://github.com/pre-commit/action

**Pass/fail behaviour:**

- If the stage detects a linting error in the code the stage would fail with error information.

**Troubleshooting steps for failures if any**

- User can install `pre-commit` locally and run all the linters locally (`pre-commit run --all-files`) and resolve all the issues without the necessity to test changes in the CI.

- User can look through the details for failures in logs and browse how to resolve a specific linters error i.e for flake8 failures one in install flake8 in local env and fix the failures and push to the repository.

- If your add-on has some Java code, you need to have Java installed locally, so Java linter will work.

**Artifacts:**

- No additional artifacts, failure details are available in the logs.


## [Job] security-detect-secrets

**Description:**

- This action is intended as a Continuous Integration secret scan in an already "clean" repository.

- The stage checks for addition/deletion of any secret/sensitive data in referenced commits (commits pushed or commits within PR).

**Action used** https://github.com/trufflesecurity/trufflehog

**Pass/fail behaviour**

- The stage is likely to fail if any sensitive secrets or confidential data were removed or added in the referenced commits.

**Troubleshooting steps for failures if any**

- User would need to update the commit history where the sensitive information is detected.

**Exception File**

- To ignore the file add the path of the file having the false positive in the `.github/workflows/exclude-patterns.txt`, ideally this should be avoided and only specific false positives should be added in exception files. This is file with newline separated regexes for files to exclude in scan.

- False positives include: public keys, random / dummy session keys or tokens.

- User can add a `trufflehog:ignore` comment on the line containing the secret to ignore that secrets.

**Artifacts:**

- No additional artifacts, the commit info and secrets details are available in the logs.


## [Job] security-sast-semgrep

**Description:**

- Semgrep CI behaves like other static analysis and linting tools: it runs a set of user-configured rules and returns a non-zero exit code if there are findings, resulting in its job showing a ✅ or ❌.
- Semgrep can do two scan types: 
  - diff-aware scan, performed while workflow triggering event is pull request and scans only changes in files, which keeps the scan fast and reduces finding duplication.
  - full scan, performed while workflow triggering event is other event (e.g. push) and scans the whole codebase.

**Pass/fail behaviour**

- The stage is likely to fail If there are any findings violating the rule set/policies configured in Semgrep.

- Default semgrep policies: `prodsec-ccf-ruleset`: https://semgrep.dev/orgs/splunk/policies/prodsec-ccf-ruleset 

- User can search for project specific policies by selecting the project here https://semgrep.dev/orgs/splunk/projects and list policies here https://semgrep.dev/orgs/splunk/policies (login with Github account)

**Troubleshooting steps for failures:**

- For failures user should go through the logs once understand the failures, fix them if they are fixable and update the code accordingly.

- It might happen that Semgrep stage passed on the PR run but fails after merging to main this is because both are diff actions, as pull request only runs on changes made but push would run for entire code base, so unless main is free of all semgrep issues this failure difference would show up.

- For semgrep-action it always uses the latest release version of Semgep and there is no feasible way to downgrade the version used in our github pipeline

- Hence if the stage starts failing without any changes in code it might be due to some changes in the latest version of semgrep user can check for the updates done in the latest release.

- <img src="images/semgrep/stage-logs.png" alt="stage-logs" style="width:200px;"/>

**Exception file:** 

- `.semgrepignore` i.e https://github.com/splunk/splunk-add-on-for-servicenow/blob/main/.semgrepignore

- User can add `# nosemgrep reason - 'Valid reason to ignore'` at the specific line to ignore the false positives, 
- i.e: https://github.com/splunk/addonfactory-cloudconnect-library/pull/92/files#diff-a24b951a8bc8acd3ed4e1378e1b12fcb87f037ef40cf80c1072e61995fe33671R96

**Artifacts:**

- Findings can be observed in the console logs of the stage and also at Semgrep link for which is provided in the end.

## [Job] build

**Description**

- This stage create the UCC build for the addon, generates the SPL file using slim uploads it to the Github registry.

**Action used**

- (UCC) https://github.com/splunk/addonfactory-ucc-generator

- (Slim) https://github.com/splunk/addonfactory-packaging-toolkit-action

**Pass/fail behaviour**

**Troubleshooting steps for failures if any**

- For UI based addons the build stage requires additional steps and uses UCC framework to build UI components if the stage fails or the generated build does not have expected behavio we can troubleshoot and fix the issues by generating build locally.

- Official documentation: https://splunk.github.io/addonfactory-ucc-generator/

**Artifacts:**

- package-deployment.zip includes

```
Splunk_TA_mysql-0.237.1242169071-_search_heads.spl
Splunk_TA_mysql-0.237.1242169071-_indexers.spl
Splunk_TA_mysql-0.237.1242169071-_forwarders.spl
installation-actions.json
installation-update.json
```
- package-splunkbase includes Splunkbase equivalent package code


## [Job] AppInspect

**Description**

- Splunk AppInspect performs validation checks on your Splunk app package against a set of standardized criteria to evaluate the app structure, features, security, and adherence to Splunk Cloud Platform requirements.

- https://dev.splunk.com/enterprise/docs/developapps/testvalidate/appinspect/

- Respective Appinspect tags used in stage:

- https://dev.splunk.com/enterprise/docs/developapps/testvalidate/appinspect/#Validate-an-app-using-tags

```
cloud
appapproval
deprecated_feature
developer_guidance
future
self-service
splunk_appinspect
manual
```
**Action used:** https://github.com/splunk/appinspect-cli-action

**Pass/fail behaviour:**

- Splunk AppInspect generates a report that details the successes, warnings, and failures flagged by the checks.

- By using the results of the report, user can fix any issues in your app before you submit it for cloud vetting or for publication to Splunkbase.

**Exception file:** 

- `.app-vetting.yaml` We can use this file to add false positives with appropriate comments.

- ref: https://github.com/splunk/splunk-add-on-for-microsoft-windows/blob/main/.app-vetting.yaml - Connect to preview  

**Troubleshooting steps for failures if any:**

- User can refer to this for failures https://dev.splunk.com/enterprise/docs/developapps/testvalidate/appinspect/#Common-issues-reported-by-Splunk-AppInspect

- User can run the appinspect locally as well to troubleshoot, validate and fix failures https://dev.splunk.com/enterprise/docs/developapps/testvalidate/appinspect/useappinspectclitool

**Artifacts:**

```
appinspect_appapproval_checks.json
appinspect_cloud_checks.json
appinspect_deprecated_feature_checks.json
appinspect_developer_guidance_checks.json
appinspect_future_checks.json
appinspect_manual_checks.json
appinspect_self-service_checks.json
appinspect_splunk_appinspect_checks.json
```


## [Job] AppInspect API

**Description**

- Splunk AppInspect performs validation checks on your Splunk app package against a set of standardized criteria to evaluate the app structure, features, security, and adherence to Splunk Cloud Platform requirements. Unlike previous job that uses AppInspect CLI, this one uses AppInspect API

- [https://dev.splunk.com/enterprise/docs/developapps/testvalidate/appinspect/](https://dev.splunk.com/enterprise/docs/developapps/testvalidate/appinspect/useappinspectapi/)

- Respective Appinspect tags used in stage:

- https://dev.splunk.com/enterprise/docs/developapps/testvalidate/appinspect/#Validate-an-app-using-tags

```
"cloud"
"self-service"
"" (no tags)
```
**Action used:** https://github.com/splunk/appinspect-api-action

**Pass/fail behaviour:**

- Splunk AppInspect API generates HTML report that details the successes, warnings, and failures flagged by the checks.

- By using the results of the report, user can fix any issues in your app before you submit it for cloud vetting or for publication to Splunkbase.

**Exception file:** 

- `.appinspect_api.expect.yaml` We can use this file to add false positives with appropriate comments.

- ref: https://github.com/splunk/splunk-add-on-for-cisco-meraki/blob/main/.app-vetting.yaml - Connect to preview  

**Troubleshooting steps for failures if any:**

- User can refer to this for failures https://dev.splunk.com/enterprise/docs/developapps/testvalidate/appinspect/#Common-issues-reported-by-Splunk-AppInspect


**Artifacts:**

```
appinspect-api-html-report
appinspect-api-html-report-cloud
appinspect-api-html-report-self-service
```


## [Job] run-gs-scorecard

**Description**

- This compatibility-named job runs the TA Validator quality assessment to evaluate the add-on against security and quality standards.

- TA Validator runs in a Docker container, analyzes the repository, and generates a quality report.

- This job runs only after a successful build, either on push events to the main branch or when the execute_gs_scorecard label is added to a pull request.

**Action used:** 
- AWS ECR (Elastic Container Registry) for Docker image storage
- Custom Docker image: `ta-automation/gs-scorecard:1.6.0` pushed from the TA Validator repository
- `splunk/addonfactory-workflow-addon-release/.github/actions/prepare-ta-validator-exceptions@v5.7.0`
- `splunk/addonfactory-workflow-addon-release/.github/actions/run-ta-validator@v5.7.0`

### Temporary pull-request exceptions

The exception lifecycle has one file format and one evaluation input:

1. A committed `.ta-validator-exceptions.yaml` holds permanent declarations.
2. On a pull request, developers edit the active YAML fence in the single
   automation-managed **TA Validator exceptions** comment, then select
   **Re-run all jobs**. Editing the comment alone does not start a workflow.
3. The workflow extracts that fence unchanged and asks TA Validator to merge it
   with the committed file into one validated effective file.
4. The evaluation job installs the effective file as
   `.ta-validator-exceptions.yaml` in its ephemeral checkout.
5. Normal TA Validator evaluation reads only that conventional file; it does
   not know about pull-request comments or temporary transport inputs.

The comment and committed file use the same canonical YAML document:

```yaml
version: 1
exceptions:
  - check_slug: sensitive-data
    detection_slug: credential-exposure
    category: false_positive
    justification: This one detection is expected while ADDON-12345 is addressed.
```

Every declaration requires `check_slug`, `category` (`false_positive` or
`accepted_gap`), and non-empty `justification`; `detection_slug` is optional. A
declaration without `detection_slug` targets the entire check, including a
check made up of structured detections. TA Validator validates both documents,
rejects duplicate or unknown targets, and writes the effective file before the
full evaluation starts. Malformed permanent and comment inputs therefore fail
early through the same validation path. A valid declaration that produces no
suppressible result is reported as a warning only.

**Pass/fail behaviour:**

- The job executes TA Validator analysis and generates a quality report.

- The job requires proper AWS credentials for accessing the ECR registry and GitHub credentials for repository analysis. On pull requests, it consumes only the validated, short-lived exception artifact produced by the preparation job.

**Troubleshooting steps for failures if any:**

- Verify that the required secrets are properly configured in GitHub Actions:
  - `GSSA_AWS_ACCESS_KEY_ID` and `GSSA_AWS_SECRET_ACCESS_KEY` for AWS ECR access
  - `GH_APP_PRIVATE_KEY` (secret) and `GH_APP_CLIENT_ID` (variable) for GitHub App authentication, and `SA_GH_USER_NAME` for GitHub access
  - `SPL_COM_USER` and `SPL_COM_PASSWORD` for AppInspect integration

- Check that the Docker image tag specified via the `gs-image-version` workflow input (`GS_IMAGE_VERSION` env var, default `1.6.0`) exists in the ECR registry. The TA Validator tool version is controlled separately via `gs-version` input (`GS_VERSION` env var, default `0.3`).

- Review the job logs for specific error messages from TA Validator.

- Ensure the build job completed successfully before this job runs, as it depends on the build artifacts.

**Artifacts:**

```
gs-scorecard-report (gs_scorecard.html)
```


## [Job] setup

**Description:** 

- This stage does sets the required env variables before the test execution stage

**Action used:** NA

## [Job] test-unit-python3

**Description:**

- Unit tests and the package build run on `python-version` (default `3.13`, or `3.9` when overridden). Pre-commit and WFE test tooling use `test-python-version`.

**Action used:** NA

**Pass/fail behaviour:**

- The stage is expected to fail only if there are unit test failures observed.

**Troubleshooting steps for failures if any**

- User can validate the test results by execution in local env.

**Artifacts:**

- JUnit XML in `test-results-unit-python_<selected-version>` (see the Python migration contract above).

## [Job] run-btool-check

**Description:**

- This stage validates the configuration of the TA using btool

**Action used:** 
- No action used

**Pass/fail behaviour:** 

- The stage is expected to fail only if there are errors reported by btool check.

**Troubleshooting steps for failures if any:**

- btool-output.txt can be used for identifying the errors reported by the btool check

- User can validate the configuration by executing btool check in local env using `$SPLUNK_HOME/bin/splunk btool check | grep "Splunk_TA_example"`.

**Artifacts:**

```
btool-output.txt
```

## [Job] run-spl2-tests

**Description:**

- Executes SPL2 tests for add-ons that ship SPL2 modules under `package/default/data/spl2/`.
- Runs inside the `ghcr.io/splunk/spl2-testing-base:latest` container using the `spl2_tests_run` CLI.
- Triggered when `package/default/data/spl2/` directory is detected in the repository.

**Pass/fail behaviour:**

- Fails if any SPL2 test case fails.

**Artifacts:**

```
Junit XML test report
```


## [Job] run-knowledge-tests

**Description:** 

- This stage does the setup for executing KO tests and reports the results

**Action used:** 
- No action used

**Pass/fail behaviour:** 

- The stage is expected to fail only if there are pytest_splunk_addon test failures observed.

**Troubleshooting steps for failures if any:**

- User can validate the test results by execution in local env.

- User can refer to the Assertion error logs in test-resutl.xml as for KO tests the error logs are very datailed.

- Based on the Assertion error logs of the test case like No data availabe in sourcetype , field_count does not match the event_count User can identify the issues and make necessary changes.

- Official troubleshooting doc https://pytest-splunk-addon.readthedocs.io/en/main/troubleshoot.html

**Exception file:** 

- `.pytest.expect` User can add failures here which can be ignored while test execution and will be marked as XFail

**NOTE:** There should be valid reasons and approvals from addon and automation PMs to add failures in this file.

**Artifacts:**

```
Junit XML file
pytest_splunk_addon.log
cim-compliance-report
```

## [Job] run-ui-tests 

**Description**

- This stage does the setup for executing UI tests and reports the results
- It is possible to parallelize UI tests execution by using pytest markers. 
  To do so, one must specify `ui_marker` parameter in buid-test-release.yml as in [example](https://github.com/splunk/splunk-add-on-for-amazon-web-services/blob/925fd189737507dd91cc5275c59a8b390550411c/.github/workflows/build-test-release.yml#L35).
  Markers must be created prior and each test case must be marked (check [run-modinput-tests](#run-modinput-tests), and this [PR](https://github.com/splunk/splunk-add-on-for-amazon-web-services/pull/1237))

**Action used:** 
- No action used

**Pass/fail behaviour**

- The stage is expected to fail only if there are any UI test failures defined under tests/ui

**Troubleshooting steps for failures:**

- Make sure all the credentials under test_credentials.env in addons root folder are set in Github actions.

- we can validate the test-execution in local env and Observe the UI test behaviour.

- The Saucelabs link, test-result.xml can be used for identifying issues and more troubleshooting. 

- For failures similar to element not intercept-able, user needs to understand the test scenario and flow of testcase which elements are interacted and what actions are performed on the elements during the test case.

- Make sure each test case is independent in nature and does the required setup and teardown methods so it does not affect other tests in the test suite.

**Exception file:**

- `.pytest.expect` User can add failures here which can be ignored while test execution and will be marked as XFAIL

**NOTE:** There should be valid reasons and approvals from addon and automation PMs to add failures in this file.

**Artifacts:**

```
report.html
Screenshots for failed tests under assets folder
Junit XML file
```

## [Job] run-modinput-tests 

**Description**

- This stage does the setup for executing Modinput tests and reports the results
- It is possible to parallelize Modinput tests execution by using pytest markers. 
  To do so, one must specify `marker` parameter in buid-test-release.yml as in [example](https://github.com/splunk/splunk-add-on-for-amazon-web-services/blob/603f37ee24565f23104c0297e55a0c72480f34c9/.github/workflows/build-test-release.yml#L33).
  Markers must be created prior and each test case must be marked (check the following references: [ref1](https://github.com/splunk/splunk-add-on-for-amazon-web-services/blob/main/tests/modinput_functional/README-test.md), 
[ref2](https://github.com/splunk/splunk-add-on-for-amazon-web-services/blob/main/tests/modinput_functional/centaurs/tacommon/test_ta_mark.py), [ref3](https://github.com/splunk/splunk-add-on-for-amazon-web-services/blob/603f37ee24565f23104c0297e55a0c72480f34c9/tests/modinput_functional/data_collection/aws_s3/test_aws_s3_line_content.py#L20))

**Action used:** 
- No action

**Pass/fail behaviour**

- The stage is expected to fail only if there are any Modular input test failures defined under tests/modinput_functional

**Troubleshooting steps for failures if any:** 

- Make sure all the credentials under test_credentials.env in addons root folder are set in Github actions.

- we can validate the test-execution in local env and compare results.

- The `helmut.log` file, `test-result.xml` can be used for identifying errors.

- `helmut.log` file has detailed logs for each action for the test case we can observe the logs and troubleshoot what’s the root cause of failure

- Make sure setup and teardown methods works as expected in the test-case.

**Exception file:** 

- `.pytest.expect` User can add failures here which can be ignored while test execution and will be marked as XFail

**NOTE:** There should be valid reasons and approvals from addon and automation PMs to add failures in this file.

**Artifacts:**
```
helmut.log
Junit XML file
```

## [Job] run-ucc-modinput-tests 

**Description**

- This stage does the setup for executing Modinput tests using [ucc modinput tests framework](https://github.com/splunk/addonfactory-ucc-test) and reports the results
- It is possible to parallelize Modinput tests execution by using pytest markers. 
  To do so, one must specify `ucc-modinput-marker` parameter in buid-test-release.yml as in [example](https://github.com/splunk/splunk-add-on-for-google-cloud-platform/blob/34abcf2780d8f223f292c9c2fcc5835b71a8de99/.github/workflows/build-test-release.yml#L34).
  Markers must be created prior and each test case must be marked (check the following references: [ref1](https://github.com/splunk/splunk-add-on-for-google-cloud-platform/blob/34abcf2780d8f223f292c9c2fcc5835b71a8de99/tests/ucc_modinput_functional/markers.py), 
[ref2](https://github.com/splunk/splunk-add-on-for-google-cloud-platform/blob/34abcf2780d8f223f292c9c2fcc5835b71a8de99/tests/ucc_modinput_functional/test_google_cloud_rh_settings.py#L19))

**Action used:** 
- No action

**Pass/fail behaviour**

- The stage is expected to fail only if there are any Modular input test failures defined under tests/ucc_modinput_functional

**Troubleshooting steps for failures if any:** 

- we can validate the test-execution in local env and compare results.

- The `splunk-add-on-ucc-modinput-test-functional.log` file, `test-result.xml` can be used for identifying errors.

- `splunk-add-on-ucc-modinput-test-functional.log` file has detailed logs for each action for the test case we can observe the logs and troubleshoot what’s the root cause of failure

- Make sure setup and teardown methods works as expected in the test-case.

**Exception file:** 

- `.pytest.expect` User can add failures here which can be ignored while test execution and will be marked as XFail

**NOTE:** There should be valid reasons and approvals from addon and automation PMs to add failures in this file.

**Artifacts:**
```
splunk-add-on-ucc-modinput-test-functional.log
Junit XML file
```

## [Job] run-spl2-integration-tests

**Description**

- This job runs SPL2 integration tests against a real Splunk instance to validate that the add-on's data is correctly ingested and searchable using the SPL2 query language.
- Tests are executed using the `spl2-testing-framework` and `conf-spl2-converter` tools.
- The job runs as a matrix: for each latest Splunk version, two parallel jobs are created — one for **CIM** checks and one for **TA** checks — controlled by the `spl2-test-type` matrix parameter (`CIM` or `TA`).
- Triggered only when `execute-spl2` flag is set to `true` by the `setup-workflow` job.

**Action used:**
- [`splunk/wfe-test-runner-action`](https://github.com/splunk/wfe-test-runner-action) — submits and monitors the Argo workflow
- Custom Docker image: `workflow-engine/workflow-engine-ta-test-spl2-base`
- `spl2-testing-framework` — Python package for running SPL2 tests
- `conf-spl2-converter` — converts conf files to SPL2 expected format

**Matrix:**

| Parameter | Values |
|---|---|
| `splunk` | latest Splunk version from `meta` job |
| `spl2-test-type` | `CIM`, `TA` |

**Test types:**

- `CIM` — validates that data is correctly mapped to CIM data models (`--check_splunk_results=CIM`)
- `TA` — validates TA-specific search results (`--check_splunk_results=TA`)

**Pass/fail behaviour:**

- The job fails if `spl2_tests_run` returns a non-zero exit code for the selected test type.
- Each matrix job (CIM / TA) runs independently and reports separately.

**Enabling for an add-on:**

- The job is enabled when `setup-workflow` outputs `execute-spl2: true`.
- To enable it, ensure the `execute_spl2` flag is configured in your `build-test-release.yml`.

**Troubleshooting steps for failures if any:**

- Check the Argo workflow logs for detailed output from `spl2_tests_run`.
- Verify Splunk instance connectivity: `SPL2_TF_SPLUNK_INSTANCE_IP` must point to a reachable host.
- Confirm `spl2-testing-framework` version is compatible (currently pinned to `1.6.0`).
- Pull test artifacts from S3 for full logs and XML report.
- For CIM failures: validate that sourcetypes are correctly tagged in the add-on's `tags.conf`.
- For TA failures: verify expected search results match actual ingested data.

**Artifacts:**

```
report-spl2-cim-results.xml   (for CIM job)
report-spl2-ta-results.xml    (for TA job)
```


## [Job] run-upgrade-tests

**Description:**

- Executes upgrade tests to verify that the TA can be upgraded from a previous version to the current build without issues.
- Runs a matrix of Splunk versions × vendor versions × TA versions supplied via the `upgrade-tests-ta-versions` workflow input.
- Uses the Argo Workflow Engine (WFE) on Kubernetes to run tests, same infrastructure as modinput and UI tests.
- **Not** triggered on PRs to `main`, push to `main`, scheduled runs, or custom-version releases. Only triggered by the `execute_upgrade` label on a PR or by the `execute_all_tests` label on non-main PRs.

**Pass/fail behaviour:**

- Fails if any upgrade test scenario fails.

**Troubleshooting steps for failures if any:**

- Ensure `upgrade-tests-ta-versions` input is set with the correct list of prior TA versions (e.g. `['7.6.0', '7.7.0']`).
- Review Argo workflow logs and test result XML artifacts for failure details.
- Verify AWS credentials (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION`) and k8s environment are properly configured.

**Artifacts:**

```
Junit XML file
argo-logs
```


## [Job] run-scripted-input-tests-full-matrix

**Description:**

- Executes scripted input tests across a matrix of Splunk versions × OS images.
- The OS list is controlled by the `scripted-inputs-os-list` workflow input (default: Ubuntu 16.04–24.04 and Red Hat 8.4–9.5).
- Tests are located under `tests/scripted_inputs/` and run on Kubernetes via the Argo Workflow Engine.
- Uses `--hostname=spl --os-name=<os> --os-version=<version> -m script_input` test arguments.

**Pass/fail behaviour:**

- Fails if any scripted input test fails on any OS/Splunk combination.

**Troubleshooting steps for failures if any:**

- Review the test result XML and Argo logs artifacts for the specific OS/Splunk combination that failed.
- Verify that credentials and AWS secrets are correctly configured.
- Test can be run locally using the same OS Docker image listed in `scripted-inputs-os-list`.

**Artifacts:**

```
Junit XML file
argo-logs
```



## [Job] plan-rfct

**Description:**

- Automatically plans an RFCT comparison for trusted same-repository pull requests targeting `main`
  and pushes to `main`. Other events/branches, forks and `pull_request_target` are skipped before
  credentialed RFCT work. No enable flag or repository-variable switch is required.
- Runs only when a supported mapping or knowledge-data path changes:
  `package/**/*.conf`, `package/default/data/models/**`, `package/default/data/spl2/**`,
  `package/lookups/**`, `globalConfig.json`, or `tests/knowledge/**`. Added, modified, deleted and
  both sides of renamed paths count.
- Lists the add-on repository's GitHub releases, filters drafts/prereleases and releases without
  one identifiable full `.spl` package, then selects the highest numeric stable version whose
  commit differs from this run's build. It prefers an asset ending in `-<version>.spl` over
  deployment partitions. Annotated tags are resolved to their underlying commit.
- The candidate always comes from this run's build. Manual release overrides are not part of this
  automatic path. Candidate CI version numbers are not used to rank published baselines.
- Freezes release/tag/commit/asset identifiers so another release appearing mid-run cannot change
  the comparison. If no usable baseline exists, planning records `no-baseline` and succeeds with
  a skip; it never fabricates a no-change result.
- Uses the event's actual build revision for path detection: PR base versus the built merge commit,
  or push before/after with the baseline commit as the new-branch fallback.

**Action used:**

- Internal `plan-rfct`, loaded from a reviewed workflow-repository commit independently of TA code.

**Artifacts:**

- `rfct-plan-<run-id>-<attempt>` contains `rfct-plan.json`, including the selected release and exact
  build identities and a structured `baseline_selection` audit of selected/skipped releases.
- A newer stable release with missing/ambiguous packages triggers an Actions warning only when an
  older baseline is actually selected. The generated job summary explains that fallback; normal
  draft/prerelease filtering remains informational. No-baseline/path skips retain their audit.

## [Job] run-rfct

**Description:**

- Requires a proceeding RFCT plan and successful `build`/`meta` jobs. It downloads the baseline
  release asset and the candidate package artifact produced by this run, exports the exact built
  source without `.git`, validates app identities/versions, and records package/source checksums.
- Reuses `k8s-environment` for the WFE Argo endpoint, token secret and artifact bucket. It affects
  the other WFE jobs too; RFCT has no separate environment input.
- Reuses `k8s-manifests-branch` for the provisioning/runtime helpers. A scoped read-only GitHub App
  installation token resolves the selected branch/tag to a full commit once before staging.
  The resolved SHA is frozen in the request and supplied to both provisioners and the worker.
  The internal preparation/controller interfaces also accept reviewed full SHAs. Shared callers
  normally select a branch/tag compatible with the other WFE jobs. A branch/tag without RFCT runtime support
  fails before upload or cluster work. There is no fallback to a different manifests revision.
- Submits the controller action's internal `rfct-comparison` template default. Argo provisions two
  isolated Splunk environments, installs one TA version on each, generates one raw corpus, replays
  it independently, and runs comparison/formatting in the published RFCT image. Both sides use the
  same Splunk version selected from add-on metadata; SC4S metadata is reused when applicable.
- Waits for terminal Argo state, verifies workflow UID/image/version provenance, downloads complete
  evidence and publishes GitHub artifacts. Argo owns paired namespace cleanup, including failure
  and graceful cancellation. Endpoint config and live credentials are excluded from artifacts.

**Public configuration and prerequisites:**

- `rfct-image` is the only RFCT-specific public input. It defaults to RFCT 1.1.0 in the approved ECR
  repository, pinned by digest; the WFE cluster image-pull identity downloads it.
- Install the reviewed RFCT WorkflowTemplate and supporting resources through the WFE GitOps
  repository before releasing/enabling this automatic behavior. The recipe name is internal.
- Publish the RFCT-compatible shared manifests `v4.5` release before releasing this workflow,
  which selects it by default through `k8s-manifests-branch`. Explicit older overrides such as
  `v4.3` or `v4.4` must also be advanced to an RFCT-compatible ref. Development can select the
  reviewed feature branch through that same shared input.
- The existing GitHub App credentials must have read access to `ta-automation-k8s-manifests`.
  No additional workflow-level secrets are introduced.
- Knowledge samples must use a supported replay transport. Unsupported modes fail explicitly;
  corpus/transport limits are documented in the manifests runtime.

**Pass/fail behavior:**

| Outcome | Job result |
|---|---|
| Valid CIM differences | Success, `status: changes`, JSON and versioned docs |
| Complete comparison with matching results | Success, `status: no-changes`, JSON and explicit documentation |
| Ineligible event/path or no automatic baseline | Planning records a skip; no cluster workload |
| Invalid input, incompatible manifests or mismatched provenance | Failure with diagnostics |
| Provisioning, replay, empty expected data, comparison or formatter failure | Failure retaining phase evidence |
| Timeout or cancellation | Graceful Argo stop requests paired cleanup; server deadline/namespace TTL remain fallbacks |

The job remains advisory and excluded from `pre-publish`. Success requires a successful Argo workflow
and validated complete comparison evidence; empty or missing reports cannot pass.

**Artifacts:**

`rfct-cim-changes-<run-id>-<attempt>` contains:

```text
result.json                      # GitHub event, release/build and helper provenance
cluster/result.json              # Cluster outcome and workflow UID
cluster/execution.json           # Phase outcomes
cluster/controller.json          # Submission, polling and collection outcome
cluster/controller-events.jsonl  # Retained controller lifecycle diagnostics
cluster/comparison/report.json
cluster/docs/CIMChanges/<candidate-version>/index.md
cluster/docs/...                 # Full formatter tree
cluster/logs/...                 # Sanitized diagnostics
```

S3 output keys include the Argo workflow UID in addition to the GitHub run/attempt. The controller
rejects stale/mismatched results and unsafe archives. Reports stay within the calling TA's artifact
access boundary. On successful RFCT runs pushed to `main`, the workflow downloads the report and creates
or updates one open PR per TA repository and candidate release at
`docs/CIMChanges/<version>/index.md`. Reruns update that PR's branch and description. The PR body and
Jira comment link the baseline/candidate metadata, workflow run, and evidence artifact. A failed RFCT
run on `main` posts a failure update to Jira when an ADDON key is present in the push commit messages.
PR validation runs update Jira but do not publish documentation PRs. The `publish-rfct-cim-docs` job
is advisory to release publication and has its own per-release concurrency group.

### RFCT diagnostics

The scripts emit structured progress records to stderr, leaving JSON/output protocols intact:

| Component | Useful diagnostics |
| --- | --- |
| Planner | Event eligibility, release filters, selected baseline/commit, changed-path counts, skip reasons and fallback warnings |
| Input preparation | Requested/resolved manifests revision, runtime compatibility, package versions/checksums/bytes, source archive totals and staged references |
| Controller | Request checksum, intended/submitted workflow name and UID, phase/node transitions and one-minute waiting summaries, transient retries/recovery, timeout/cancellation, artifact collection and final status |
| Cluster bootstrap | Download/checksum verification, safe extraction totals, worker launch/exit and output archiving |
| RFCT worker | Phase timings, installed versions, corpus hash/transport totals, replay/indexed counts, bounded ingestion progress and comparison/format outcomes |
| Cleanup | Ownership verification, already-absent environments, deletion attempts/completion and refused mismatched ownership |

Controller progress survives in `cluster/controller-events.jsonl`; worker progress survives in
`cluster/logs/worker.log`. Available evidence is uploaded after execution failures as well as success.
Metadata is bounded and credential-redacted. Ordinary log records escape workflow-command markers
and controls; raw event/source contents, environment dumps and credential-bearing command lines
are never diagnostic fields. Cleanup-request failures produce an Actions warning while preserving
the original failure/cancellation reason.

## [Job] publish-rfct-cim-docs

- Runs after successful or failed RFCT comparisons on trusted same-repository PRs to `main` and pushes
  to `main`. It posts a Jira comment with workflow and evidence links for ticket keys found in the PR
  title or pushed commit messages.
- On a successful push to `main`, it updates
  `docs/CIMChanges/<candidate-version>/index.md` on branch `rfct/cim-docs/v<candidate-version>`, then
  creates the documentation PR if none is open for that branch or refreshes the existing PR.
- The PR description includes TA identity, baseline and candidate metadata, result, run URL, and evidence
  link. When a report changes on an existing PR, the job refreshes notifications for reviewers whose
  reviews are pending and requests configured reviewers who are not currently requested. Unchanged
  reports do not generate another reviewer notification.
- Set the repository variable `RFCT_CIM_REVIEWERS` to a JSON array or comma-separated list of GitHub
  usernames for the CIM SMEs. The job mints a short-lived GitHub App token with `contents:write` and
  `pull-requests:write`; it uses the existing Atlassian email/token secrets to post Jira comments.
- Per-release concurrency serializes reruns. Publishing is not a dependency of `pre-publish` and does
  not block release readiness.

### Calling the WFE controller directly

The internal controller action accepts a validated schema-version1 request with S3 references,
checksums, exact source/helper revisions, image digest, run identity and output prefix. Its request
contains no endpoint credentials. This lower-level interface remains available to trusted development
callers; the reusable release workflow uses the automatic build comparison described above.

```yaml
- id: rfct
  uses: splunk/addonfactory-workflow-addon-release/.github/actions/run-rfct@<reviewed-sha>
  env:
    ARGO_SERVER: argo.staging.wfe.splgdi.com:443
    ARGO_HTTP1: "true"
    ARGO_SECURE: "true"
    ARGO_TOKEN: ${{ steps.argo-token.outputs.token }}
  with:
    request-path: ${{ runner.temp }}/rfct/request.json
    request-url: s3://ta-staging-artifacts/rfct/<repository>/<run>/<attempt>/inputs/request.json
    manifests-ref: <resolved-manifests-sha>
    output-directory: ${{ runner.temp }}/rfct/output/cluster
    timeout-seconds: "4200"
```

Always upload the output directory, including `controller.json`, after failures as well as success.

## [Job] pre-publish

**Description:**

- Publish stage works only for develop/main branch hence to verify if when PR is merged it would execute the Publish stage or not this pre-publish stage was added.

- Publish stage would trigger a new release in the repository based on conventional commits. 

- Ideally pre-publish stage should pass in each PR.

- This stage checks the test-results of all the previous jobs executed in the build and fails if there is a failing job which publish stage depends on.

**Action used:** 
- No action used

**Pass/fail behaviour:**

- If this stage is failing and PR is merged to main/develop Publsih stage will not get executed in the pipeline run.

- Release readiness is blocked when `fossa-vulnerability-test` fails, as `pre-publish` depends on it directly via the `needs` dependency.

- For a publish-capable run where the pre-publish conditions are not met, the workflow first requires the `build` job to have succeeded, as that job cannot be overridden. It then verifies that the `publish-override` environment exists and has required reviewers. If either requirement is not met, the override fails. Otherwise, `manual-publish-approval` waits for environment approval before publishing proceeds.

**Troubleshooting steps for failures if any**

- In the logs it outputs a json with the info of stages and their pass/fail status. <br /> 

**Artifacts:**
- No additional artifacts


## [Job] publish

**Description**
- This stage only executes for main and develop branch.

- If the event is not a PR and pre-publish stage result is success Publish stage will get executed.

- It downloads the artifacts which are shown under assets in Releases Page

**Action used:** https://github.com/splunk/semantic-release-action

**Pass/fail behaviour:** 

- It releases a new release tag in the repository and uploads the assets to the release.

- After a manual override approval, publishing verifies that the approved commit is still the current branch tip. Superseded runs fail before creating a tag or release.

**Troubleshooting steps for failures if any**

- This stage depends majorly on Semantic release action so if Publish is failing check for logs or issues raised recently in Semantic release action.

- Validate in the logs there are no errors observed in other steps as well

**Artifacts:**

```
Splunk_TA_snow-7.2.0-_forwarders.spl
Splunk_TA_snow-7.2.0-_search_heads.spl
Splunk_TA_snow-7.2.0.spl
cim_field_report.json
installation-actions.json
installation-update.json
source_code.zip
source_code.tar.gz
```

## Vendor Addon Matrix tests

- For addons like Tomcat, JMX, Nginx where multiple versions are supported for the Vendor platform currently only a single version of Vendor platform was configured while testing which is now parameterised to support test execution against different version of vendor platforms in Github Actions.

- To execute the tests against different versions of Vendor platforms.

- Create a `.vendormatrix` file ref: https://github.com/splunk/splunk-add-on-for-tomcat/pull/311/files#diff-fc231b3bce30bf25a7b22dcb0b120d9bdfa1f04a6e4397b1e0e5057142535d1eR1 

- Provide appropriate values for `VERSION` and `DOCKER_IMAGE` in the file.

- `DOCKER_IMAGE` can be official docker images or some other trusted regitries like bitnami-docker

- Another param is `TRIGGER_UI` if set to `False` UI tests for the given version of stanza would not be considered in matrix.

- i.e UI tests will be executed only for version `10.0` for below configs

- Modinput tests would be executed against all version, 2 splunk version and 3 
vendor version leads to 6 modinput test jobs ref: https://github.com/splunk/splunk-add-on-for-tomcat/actions/runs/1880616588

```
[8.5]
VERSION=8.5.73
DOCKER_IMAGE=8.5.73-debian-10-r58
TRIGGER_UI=False

[9.0]
VERSION=9.0.56
DOCKER_IMAGE=9.0.56-debian-10-r39
TRIGGER_UI=False

[10.0]
VERSION=10.0.14
DOCKER_IMAGE=10.0.14-debian-10-r39
```

- If and when Tomcat releases 11.x or 10.1.x or similar, all the developer/add-on team would have to do is just create a new stanza for the version and respective `DOCKER_IMAGE` to validate the behavior.
