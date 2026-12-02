# arkkan Test Strategy

## Document Scope

**Audience:** Software architects, developers, QA engineers and LLM agents.

**Purpose:** Define the project’s automated testing strategy, methodology and mandatory testing rules.

**Inclusions:** Test strategy, framework selection, test design principles, organization, isolation, safety, execution policies, reporting, failure management and acceptance criteria.

**Exclusions:** Individual test case specifications, test execution results, environment provisioning instructions and implementation history.

## Mandatory Rules

**Never compromise test isolation, staging safety or coverage to accelerate testing.** Verify the staging target before every automated database test, setup or cleanup as specified in Section 5. No bypass or force option is permitted. Establish an independent test environment for each test case.

**Execute all required automated tests and retain truthful evidence.** Never infer a passing result from code inspection, suppress a failure or weaken a required test to obtain a pass.

**Do not claim stage completion when any required test or acceptance check remains unsatisfied.** Report blockers and their impact. Follow the applicable clarification process when a material decision is required. Continue only independent authorized work. Only the user authorizes stage advancement.

## 1. Governing Requirements

`FUNCTIONAL_REQ.md` and `TECHNICAL_REQ.md` define the requirements and stage acceptance criteria. This document governs testing without changing those requirements or expanding the authorized implementation scope.

## 2. Framework and Organization

Use pytest as the standard automated testing framework, including Python, PostgreSQL integration, and CLI tests.

| Directory | Purpose |
|---|---|
| `tests/unit/` | Individual Python functions and components, including local CLI argument handling without a database connection. |
| `tests/integration/` | PostgreSQL schema, initialization, SQL functions, permissions, and Python API interactions. |
| `tests/e2e/` | Complete CLI and application workflows. |

Each suite must be independently executable. Introduce tests progressively according to the authorized implementation stage. Tests that require PostgreSQL must use the isolated test database defined in Section 5.

## 3. Test Specification and Traceability

Maintain a single test specification document. Assign each test case a unique identifier and map it to its applicable requirement or acceptance criterion.

Maintain traceability between the specification and automated tests so that coverage and gaps can be identified. Update the specification as tests are introduced or changed within the authorized scope. Include positive, negative, boundary, security, and failure scenarios where required by the specifications.

### Test design and expectations

- Derive expected behavior from the approved requirements and technical contracts, independently of the implementation under test. Use explicit expected values and identities when they represent a requirement; do not use hardcoded counts as substitutes for checking the required objects or behavior.
- Verify each required public function by name and parameter signature and exercise its behavior, inputs, outputs, errors and authorization. Verify the current target version's complete function contract independently of historical development checkpoints. Do not derive the expected public function inventory from the implementation's own inventory.
- Use the ordered migration files as the expected input inventory when testing migration discovery, ordering and status reporting. Compare migration identifiers rather than a fixed total. This checks the migration workflow, not functional completeness; function contract tests must establish completeness independently.
- Do not require preservation of PostgreSQL internal object identifiers across versions unless explicitly required. For a required read-only, no-replacement or idempotent operation, a before/after catalog observation may be used to detect unintended object creation, removal or replacement. Do not assert specific database-assigned identifier values.

### Initialization and release upgrade testing

Before the first production release, verify clean initialization of the current version, read-only planning, idempotent reruns on a populated database, preservation of existing data and required configuration during initialization or reconciliation, and failure, rollback and authorization behavior. Test all functions of the current version against their approved contracts. Use deliberately incomplete or conflicting current-version states where required to verify initialization safety and recovery; do not treat such tests as release-to-release upgrade testing.

Defer formal release-to-release upgrade integrity testing until a production release baseline exists. Do not retain tests whose sole purpose is to upgrade from a historical development checkpoint. Preserve any applicable initialization, security, rollback and functional coverage separately. Track the deferred work in the backlog.

Once a production baseline exists, specify supported source-to-target upgrade paths and their preservation or transformation requirements before validating a subsequent production release. Separate upgrade integrity tests from target-version functional tests. For each supported path, arrange a representative populated source-version database in verified staging; capture the relevant data and configuration before upgrading; compare the post-upgrade records and configuration with the expected values. Prefer complete record comparisons that identify differences, accounting explicitly for authorized transformations. Record counts or checksums alone are insufficient to establish integrity. Independently execute the target-version functional regression suite. Define failure and recovery coverage for the supported upgrade paths as part of the future assignment.

## 4. Test Execution

- During development, execute tests relevant to the changes.
- Provide sufficient progress visibility during test execution to distinguish slow execution from stalled execution. Investigate performance using execution evidence; never compromise test isolation, safety or coverage to improve execution time.
- Include CLI help output in mandatory code inspections and automated testing. Follow `CODING_CONVENTIONS.md` for the help presentation and inspection standards and `TEST_SPECIFICATION.md` for individual test cases.
- After each audit correction, rerun affected tests.
- Before stage completion, execute all applicable tests from the current and previous stages to detect regressions.
- Develop and initially test on macOS during Phase 1; run all Phase 1 acceptance tests on macOS at Stage 6. In Phase 2, rerun applicable Phase 1 tests inside Docker and verify deployment initialization, restart behavior, and persistent storage.
- Validate database-related stages in the staging checkout at a specific committed Git revision, independently of ongoing development. Do not modify source code in staging; correct defects in development and deploy the revised commit for validation.

Actual test execution is mandatory. Code inspection does not establish a test pass. Any required test that fails, is skipped, is blocked, or is otherwise not executed prevents stage completion.

## 5. Test Isolation and Safety

- Use the dedicated staging PostgreSQL instance and `arkkan_test` database defined in the Environment Architecture section of `TECHNICAL_REQ.md`, isolated from development and production at the PostgreSQL instance level, including cluster-wide roles.
- Use a shared mandatory safety guard before any automated database test, test setup, or cleanup. Verify the designated staging host, port, database and independently stored `arkkan_env.environment_identity` record; proceed only if the identity is exactly `staging`. Abort the database test, setup, or cleanup before proceeding if any verification fails, including missing, invalid or unreadable identity. No force option or bypass is permitted. Do not assume that a local database is disposable.
- Establish each test case's required test environment independently from scratch. Set up the application schema, data, configuration and other fixtures needed by that case, and perform the required cleanup. Never depend on the state left by another test case. This does not authorize recreating staging infrastructure or deleting persistent storage for each case.
- Preserve the environment identity throughout test resets and cleanup. Keep staging infrastructure stable and automatically establish and reset application schema and test data to known states as required by each suite, including clean application initialization tests. Do not rely on manually maintained test data or previous test executions.
- Restrict infrastructure tests to the designated staging PostgreSQL instance. Before removing or recreating its container, verify the staging target using the mandatory safety guard. Container recreation tests must preserve the configured external persistent storage and verify the persistence and connectivity requirements defined in `TECHNICAL_REQ.md`, under Testing and Acceptance. Never delete persistent storage during tests or cleanup.
- Isolate CLI test configuration, profile state and credentials from the operator's actual files. Use temporary test profiles and state. For database operations, derive the test profiles from the independently verified staging connection settings, and ensure every selectable test profile targets that staging instance using the intended test role. Reverify the target before invoking database operations; fail closed if the target or test profile configuration cannot be verified. Never allow an operator's active or default profile, or inherited connection settings, to redirect an automated test to another database.
- Verify selection of distinct connection targets through unit tests. Keep automated database tests confined to staging; verify actual targeting across development and staging separately using manual read-only comparison operations. If identical data prevents verification, follow the explicitly authorized staging-only temporary marker procedure in `TECHNICAL_REQ.md`, including verified cleanup. Do not introduce an additional PostgreSQL instance solely for automated cross-instance profile testing.
- Use temporary directories for filesystem tests.
- Keep test credentials outside source code and protect credentials and sensitive content in logs and reports.
- Ensure tests are reproducible and do not rely on undocumented environment state.

## 6. Test Evidence and Reporting

Retain one final test execution report per validated stage. Include:

- Execution date and actual commands executed.
- Test case identifiers and outcomes, distinguishing passed, failed, skipped, blocked, and not executed tests.
- Reasons for failed, skipped, blocked, or unexecuted tests, where applicable.
- Git commit identifier corresponding to the tested code.

Intermediate test runs do not require permanent records. Do not fabricate results or report unexecuted tests as passed.

After successful tests and both audits, create and verify the authorized Git checkpoint for the tested code, then finalize the report with that checkpoint identifier. Verify that the checkpoint contains the tested implementation, tests, and configuration. If any of these change after verification, rerun the applicable tests before reporting acceptance. The report references the tested checkpoint, not a later commit that records the report.

## 7. Failure Management

Investigate each test failure using execution evidence to distinguish software defects, test defects, and environmental issues. Correct confirmed defects within the authorized scope, rerun affected tests, and perform applicable regression testing.

After two consecutive unsuccessful attempts to fix the same defect, stop speculative modifications and follow the Deep Debug Process defined in the Software Developer prompt.

Report unresolved failures and their impact. Do not bypass, suppress, or weaken required tests to obtain a passing result.

## 8. Stage Acceptance

A stage is ready for user acceptance only when:

- All requirements and acceptance criteria applicable to the authorized stage are covered by automated tests; applicable tests from previous stages are included in regression testing.
- All required tests have been executed successfully.
- Both mandatory audit-and-correction passes have been completed: requirements and functional correctness; engineering quality and maintainability.
- Material defects have been corrected and affected tests and applicable regression tests rerun successfully.
- The test specification and final stage execution report are current.
- The required Git checkpoint has been created and verified in accordance with the implementation strategy.

The developer verifies compliance and reports actual evidence and outstanding limitations. The user retains final stage acceptance and explicit authorization to advance.
