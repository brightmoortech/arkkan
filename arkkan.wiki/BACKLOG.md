# arkkan Backlog

## Document Scope

**Audience:** Product owners, product managers, software architects, developers and LLM agents.

**Purpose:** Maintain a record of deferred improvements for future evaluation, prioritization and implementation planning.

**Inclusions:** Improvement identifiers, descriptions, rationale, intended outcomes, priorities, target phases where agreed, and disposition.

**Exclusions:** Current implementation requirements, unresolved defects blocking stage acceptance, detailed technical designs, test cases and test results.

## Purpose and maintenance

Record deferred improvements and their intended outcomes without changing approved requirements or authorizing implementation. Functional and Technical Requirements remain authoritative for existing commitments, phase boundaries, and acceptance criteria. This backlog is not a substitute for unresolved defects or unmet mandatory validation criteria.

Add an item when an improvement is identified and deferred; maintain its identifier, scope, source, and disposition as decisions change. Specify and authorize work before implementation. Record completed items only after validation. No delivery priority or implementation phase is assigned unless explicitly approved.

## Environment management

All entries below are deferred; none is implemented by this document.

| ID | Improvement | Intended outcome / proposed acceptance | Source |
|---|---|---|---|
| UX-01 | Distinguish expected operator action from an error. | Missing first-time credentials produce an `[ACTION REQUIRED]` message with paths, permissions and the next action. Return a nonzero exit code while setup is incomplete; do not create credentials or begin database provisioning. | Approved during staging provisioning; current utility reports `[ERROR]` after directory preparation. |
| UX-02 | Report progress during lengthy provisioning. | Provide meaningful progress and completion messages for validation, directory preparation, container provisioning, database readiness, authentication and identity verification. Preserve concise output on safe reruns and never disclose credentials. | Development setup completed successfully but displayed only a final success message after a noticeable wait. |
| UX-03 | Identify the conflicting resource in diagnostics. | Report the conflicting container name and configured host port when another container is configured to use the requested host port. Distinguish a configured Docker conflict from an active host listener where evidence permits. Preserve rejection behavior, including conflicts with stopped containers. | Initial development provisioning was blocked by the stopped automation environment's configured host port; additional Docker inspection was required. |
| UX-04 | Provide an informative verification summary. | Report which configuration, infrastructure, readiness, connectivity, authentication and environment identity checks succeeded or failed. Do not claim checks were performed if they were not; `check` remains read-only. | Both successful environment checks displayed only a final success message. |
| ENV-01 | Comprehensive solution health checks and structured health reports. | Define and validate health criteria and report structure in a future assignment; extend the environment management utility without duplicating its provisioning logic. | Technical Requirements, Environment Provisioning. |
| ENV-02 | Recovery diagnostics and controlled recovery routines. | Define supported recovery scenarios, protections, authorization and verification before implementation. Never silently delete persistent storage, overwrite credentials, or relabel an existing database. | Technical Requirements, Environment Provisioning and Data Architecture / Backup and Recovery. |

The basic manual database backup-and-restore procedure remains a local-development requirement under Technical Requirements; it is not deferred by ENV-02. Production recovery objectives and later phases remain governed by the existing Roadmap.

## Database initialization usability

| ID | Improvement | Intended outcome / proposed acceptance | Source |
|---|---|---|---|
| CLI-014 | Correlate migration assessment and execution results. | Display one row per migration with its identifier, initial assessment and execution result, rather than separate pending and applied lists. In dry-run mode, display assessment only. In apply mode, summarize applied, unchanged, failed and remaining migrations; distinguish unexecuted work from successful execution and preserve existing failure and transaction behavior. | Stage 5 manual validation; revised project-owner decision supersedes the earlier proposal to separate the lists with headings. Priority: Low. Deferred; implementation phase unassigned. |

## CLI profile usability

| ID | Improvement | Intended outcome / proposed acceptance | Source |
|---|---|---|---|
| CLI-015 | Confirm explicit profile overrides. | When `--profile` is explicitly supplied for a database operation, display `Using profile: dev_admin (localhost:5441/arkkan_dev)` using the resolved profile name, host, port and database before executing the operation. Write the confirmation to stderr to preserve normal and JSON stdout. Apply consistently to read and write operations; omit the confirmation when no explicit override is supplied. Preserve the active profile selection. | Approved during Stage 5 manual cross-instance profile verification. Deferred; priority and implementation phase unassigned. |

## Reusable workflow conventions

| ID | Improvement | Intended outcome / proposed acceptance | Source |
|---|---|---|---|
| UX-05 | Standardize workflow status terminology. | Reconcile status labels and their semantics when consolidating reusable generation, provisioning and initialization workflows into pyprojectgen. Preserve existing behavior until that future work is specified and authorized. | Deferred by project owner during WP3 dry-run review; no current status-label changes. |

## Testing and performance improvements

All items are deferred. Priority and implementation phase remain unassigned unless specified.

| ID | Improvement | Intended outcome / proposed acceptance | Source |
|---|---|---|---|
| TEST-01 | Focused end-to-end tests for incremental enhancements. | Provide independently selectable end-to-end test cases for new functionality so targeted validation does not require rerunning unrelated comprehensive workflows. Preserve independent test setup, staging safety, existing coverage and mandatory regression testing for acceptance. | Stage 5 resource type listing validation required selecting a broader CLI workflow. |
| PERF-01 | Improve automated test execution performance. | Measure setup, execution and teardown costs; identify and reduce avoidable overhead. Compare execution times before and after changes under comparable conditions. Never weaken independent test setup, staging safety, test coverage or acceptance criteria to reduce execution time. | Stage 5 recovery: 1,216 unit tests, 85 integration tests and six end-to-end tests passed in separate runs totaling approximately 40 minutes. |
| TEST-02 | Production release upgrade integrity testing. | Establish the first production release as the supported baseline and define supported source-to-target upgrade paths before a subsequent production release is eligible for deployment. Initialize each supported source version independently in verified staging, populate representative records and required configuration, capture complete relevant data and configuration in memory, upgrade to the target version, and compare against the expected preserved or explicitly transformed values. Report exact differences rather than rely on counts or checksums alone. Run the target version's functional regression suite separately. Specify failure and recovery scenarios before implementation. | Project-owner decision during Stage 5 regression: defer formal release-to-release integrity testing until a production release baseline exists; current initialization, dry-run, idempotency, data preservation, security and rollback checks remain required. |

## Phase 4: Production Readiness

| ID | Improvement | Intended outcome / proposed acceptance | Source |
|---|---|---|---|
| REC-01 | Database backup and recovery utilities. | Provide separate backup and restore scripts with an operator-specified backup destination. Default to dry run; require `--apply` to execute. Validate target environment and backup integrity, prevent unintended overwrites, and verify restoration. Specify and test selective data recovery without losing subsequent legitimate transactions, complete database recovery, and full-cluster disaster recovery including required roles and credentials. Keep utilities in arkkan; possible future extraction to a standalone toolbox is not authorized implementation work. Do not include operational maintenance utilities in pyprojectgen. | Project-owner decisions during Stage 2 recovery drill; Technical Requirements, Backup and Recovery and Phase 4 Roadmap. |
