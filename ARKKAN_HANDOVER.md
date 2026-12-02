# arkkan Development Handover

## Document Scope

**Audience:** LLM agents continuing an unfinished assignment.

**Purpose:** Enable continuity between LLM sessions without losing relevant context.

**Inclusions:** Current assignment, completed work, work in progress, outstanding activities, unresolved decisions, relevant references, recommended next steps and continuation instructions.

**Exclusions:** New requirements, governance rules, duplicated specifications and implementation authorization.

**Date:** 2026-12-01

**Resume point:** Phase 1 complete and accepted by the owner on 2026-12-01. Stages 4–6 are closed using the existing validation evidence; no duplicate Stage 6 execution was required. Consolidated documentation and closure records are prepared; installation and final Git checkpoint remain unverified. Next planned work package: TEST-03 before Phase 2, subject to implementation authorization.

## 1. Project status

arkkan is a versioned prompt-resource repository with PostgreSQL-enforced resource policies, a Python API and a CLI. The functional and technical requirements are authoritative; the handover is a navigation and continuation record, not a substitute for them.

| Phase 1 stage | Current disposition | Evidence |
|---|---|---|
| 1 — Project Foundation | Accepted | [Stage 1 execution report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE1.md) |
| 2 — Database Foundation | Accepted on 2026-11-24, as recorded in historical documentation; recovery drill limitations remain | [Stage 2 execution report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE2.md) |
| 3 — PostgreSQL API | Explicitly accepted on 2026-11-25 | [Stage 3 execution report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE3.md) |
| 4 — Python API | Accepted on 2026-12-01 following CLI validation and cumulative regression | [Stage 4 execution report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE4.md) |
| 5 — CLI | Accepted on 2026-12-01; final regression and manual cross-instance verification passed | [Stage 5 execution report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE5.md) |
| 6 — End-to-End Validation | Accepted on 2026-12-01; existing fresh initialization, successful and failed workflows, regression and documentation evidence reused | [Stage 5 execution report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE5.md), Section 12 |

**Phase 1 is complete and accepted.** The owner explicitly approved closure after agreeing that the previously executed end-to-end and initialization tests satisfy Stage 6. Linux runtime validation is assigned to Phase 2. No production release exists. The final documentation checkpoint and two non-blocking relocation checks remain administrative follow-up, not unfinished Phase 1 functional validation.

## 2. Latest implementation and validation

The tested implementation baseline is `8bfe00e2c21e3762759d8bf5103a0da83f4b8fb3`, supplied by the owner in development and selected for detached staging deployment. The staging commit hash was not separately printed after checkout; verify it before relying on the revision for subsequent work. The owner supplied the execution output; the reviewing assistant did not run PostgreSQL tests on the owner's machine.

| Latest regression (2026-12-01) | Result |
|---|---|
| Unit | 1,236 passed |
| Integration | 85 passed |
| E2E | 6 passed |
| Full regression | 1,327 passed in 152.83 seconds |
| Manual profile override | Passed; active `stage_admin` preserved |
| Real cross-instance targeting | Passed using temporary staging-only type; absent from development; cleanup verified |
| Fixture execution | Function-scoped setup/teardown confirmed by pytest output and targeted S5-025 rerun |

See Stage 5 report Section 11 for exact commands, prior failures, timings and limitations. The test isolation audit found no removed setup, teardown or staging guards. Earlier tests were substantially slower; the cause remains unknown. Do not claim the performance improvement was intentionally implemented or independently measured beyond the supplied results.

Current implementation includes 39 ordered migrations and 17 database operation mappings. The recovery added CLI profiles, corrected offline help and diagnostics, and introduced `type list` (migrations 038 and 039). The two historical upgrade-test failures were corrected by the approved pre-production strategy: test current initialization, idempotency and contracts, defer formal production-version upgrade integrity testing. S3-007 was repurposed; S3-019 retired. The final suite passed after these changes. No product code changed in that test-policy correction.

### Historical checkpoints

Stage 3 tested implementation `da6d921` and documentation `f092375`; Stage 4 validation checkpoint `7e7d5be`, documentation `b5257ca`; earlier Stage 5 cumulative run `44a10aa`, audit correction `acfdab6`. These are historical checkpoints, not the latest acceptance baseline. The stage execution reports retain work-package histories and test evidence. Stage 4's earlier transient port conflict and subsequent targeted retest do not constitute one clean full-suite run at the historical Stage 4 revision.

## 3. Documentation recovery

The Phase 1 closure package contains all 17 registered Markdown documents with original repository paths. It combines the latest staging archive with the later replacement requirements, README, test specification, execution reports and backlog. The final consistency pass corrected remaining references to the renamed `TEST_STRATEGY.md` and aligned manual profile verification instructions with the authorized temporary marker procedure. The handover was updated last. No application code, SQL or executable tests were changed in this documentation package.

| Document | Authoritative purpose / recovery status |
|---|---|
| [AGENTS.md](AGENTS.md) and [registry](arkkan.wiki/DOCUMENT_REGISTRY.md) | Entry point and discovery; read approved document scopes. |
| [Document governance](arkkan.wiki/DOCUMENT_GOVERNANCE.md) | Generic scope, content ownership, relocation and two-pass audit rules. |
| [Functional requirements](arkkan.wiki/FUNCTIONAL_REQ.md) | Functional policies and roles; updated. |
| [Technical requirements](arkkan.wiki/TECHNICAL_REQ.md) | Implementation contracts and stage gates; updated for profiles, version/help, initialization and validation. |
| [README](README.md) | End-user installation, configuration and public interfaces; updated. |
| [Coding conventions](arkkan.wiki/CODING_CONVENTIONS.md) | Engineering and help presentation; updated. |
| [Development guide](arkkan.wiki/DEVELOPMENT.md) | Developer operations and Quick Reference; updated. |
| [Test strategy](arkkan.wiki/TEST_STRATEGY.md) | Safety, isolation and test policy; updated. |
| [Test specification](arkkan.wiki/TEST_SPECIFICATION.md) | 236 automated test functions and one manual case represented by 237 unique identifiers; updated. Function-name traceability does not establish exhaustive behavioral coverage. |
| Stage execution reports | Historical records preserved; Stage 4 acceptance and Stage 5/6 closure evidence added. |
| [Backlog](arkkan.wiki/BACKLOG.md) | Deferred work, including TEST-03 and CLI-014–016; updated. |

The owner must install/review the replacements in the **development** checkout, inspect `git status` and `git diff`, and commit/push only after approval. Do not overwrite newer local modifications. Confirm the final documentation checkpoint separately from the tested implementation revision. The earlier individual deliveries are superseded by the consolidated versions only where the owner has not made newer changes.

### Relocation and audit continuity

The following decisions have durable homes: REL-001 exact API operation and response assertions in test specification (S4-001 and applicable contract cases); REL-002 audit attribution deferred in Technical Requirements, Log Schema (Phase 3); REL-003 help/version/diagnostic tests in Test Specification, CLI help and profile sections; REL-004 help inspection in Test Strategy Section 4; REF-001 renamed testing-document references; REL-008 historical backup evidence in Stage 2 report Section 5; REL-009 production recovery requirements in Technical Requirements, Data Architecture; REL-010 no migration tracking table in Initialization. REL-007 historical inventories are represented in stage reports, including the 1,095-execution correction checkpoint in Stage 5 and older WP counts in Stage 3.

REL-005 (internal API/migration implementation details removed from the development guide) and REL-006 (detailed historical coverage/fixture descriptions removed from the development guide) have been checked against current contract and test descriptions at a summary level; complete line-by-line relocation reconciliation is not established. Preserve these items as outstanding review work rather than claim full closure. The original material remains in the earlier `arkkan-scoped-documents.zip`, `arkkan.wiki/DEVELOPMENT.md`, especially Application Database Initialization, Automated Tests, Python API Integration Validation, and CLI Development and Validation; the historical staging archive `arkkan(20261201-235626).zip` also preserves the pre-closeout handover and repository. Retain these original artifacts until any outstanding unique information is reconciled. Do not restore historical function counts as current requirements. No extra permanent tracking document is authorized.

## 4. Environment and working practices

| Setting | Development | Staging |
|---|---|---|
| Checkout | `~/development/develop/arkkan` | `~/development/stage/arkkan` |
| Container | `arkkan-db-dev` | `arkkan-db-test` |
| Database | `arkkan_dev` | `arkkan_test` |
| Host/port | `localhost:5441` | `localhost:5442` |
| Environment identity | `development` | `staging` |
| CLI profile used in manual testing | `dev_admin` | `stage_admin` |

macOS, Python 3.12.10, pytest 9.1.1, Psycopg 3.3.9 and PostgreSQL 18.7-bookworm are the recorded environment. Both checkouts have independent editable `.venv` installations and ignored `.env` configuration; PostgreSQL storage is external. The owner also installed a separate system-wide pipx CLI. Its installation source was development and its executable was `/usr/local/bin/arkkan`; reinstall it if the owner wants a newly changed CLI to be available system-wide.

The last manual profile inspection reported `stage_admin` active, `dev_admin` configured as default. Both databases successfully returned seven seeded resource types after the staging marker was removed. These observations are historical, not a guarantee of current database or profile state. Automated tests remove application objects during cleanup, so reinitialize the verified staging database before manual use when necessary.

Use the [Development Guide Quick Reference](arkkan.wiki/DEVELOPMENT.md#quick-reference) for commands. The owner prefers complete replacement files with original repository paths, not patches; inspect prior revisions and do not overwrite newer work. For testing, use the checkout-local executable and interpreter, verified staging and a pinned committed revision. Do not launch concurrent database suites or use development/production for automated database tests. Do not reveal credentials.

## 5. Deferred work and decisions

The backlog is authoritative for deferred changes. Do not implement these as part of documentation closeout or claim them already implemented.

- CLI-014: one row per migration showing assessment and execution result, with summary counts; dry-run assessment only.
- CLI-015: explicit profile override confirmation on stderr with resolved profile, host, port and database.
- CLI-016: silence routine successful write output, preserve JSON mode, read output, errors and explicit-profile confirmation.
- TEST-01: independently selectable focused E2E cases. PERF-01: performance investigation without reducing safety, isolation or coverage. TEST-02: formal production release-to-release upgrade testing after a production baseline exists.
- **TEST-03:** dedicated testing infrastructure work package after Phase 1 closure and before Phase 2 development. Structured Python test docstrings generate the Markdown test specification without importing test modules. Test-type IDs `UT-NNNN`, `IT-NNNN`, `E2E-NNNN`, `MT-NNNN`, assigned by developer/LLM finding the highest previously assigned ID and incrementing; no allocator or sequence counter. Preserve retired IDs and historical traceability. Resolve metadata schema, manual and parametrized case representation, retirement record and generation/validation workflow during design. Full details and acceptance criteria are in the backlog.

Phase 2 containerization, Phase 3 audit logging and Phase 4 production readiness remain governed by the Technical Requirements. Do not invent designs for these stages or bring them forward without approval. The same-cluster backup/restore drill is not full-cluster recovery validation; its limitations remain recorded in the Stage 2 report.

## 6. Resume instructions

1. Read the owner-supplied developer prompt, architecture principles, clarification process and [AGENTS.md](AGENTS.md), then use the registry to locate governing documents. The project follows the approved document scopes, mandatory two-pass audits and authorization boundaries. Prioritize compliance over speed; do not repeatedly stop for routine approvals already granted.
2. Inspect the actual development/staging revisions, working trees and any newer owner edits. Review/install the consolidated documentation package in development and verify its checkpoint. Reconcile the remaining relocation checks before declaring the documentation audit fully closed.
3. Phase 1 is already accepted; do not seek duplicate acceptance or rerun tests solely to relabel them Stage 6. Review the closure evidence in Stage 5 report Section 12. Verify the final documentation Git checkpoint; retain the disclosed limitations.
4. Obtain authorization for TEST-03 and design the dedicated work package before implementing it. Do not proceed directly to Phase 2.

External governing instructions were supplied in the owner's prompt library (`llm.software.developer.prompt.md`, `software.architecture.principles.md`, `llm.document.governance.process.md`, `llm.general.clarification.process.md`). Reuse them as provided rather than reconstructing their contents from this handover.
