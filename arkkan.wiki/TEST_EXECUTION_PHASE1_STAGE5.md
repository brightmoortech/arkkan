# arkkan Test Execution Report

## Document Scope

**Audience:** Software developers, QA engineers, project owners and LLM agents.

**Purpose:** Provide verifiable evidence of actual test execution and its outcomes for a specific implementation stage.

**Inclusions:** Tested software revision, test environment, execution date, executed commands, test results, failures, skipped or blocked tests, limitations and retest results.

**Exclusions:** Test strategy, test case definitions, software requirements, implementation instructions, development history and future implementation plans.

## Phase 1, Stage 5: CLI

**Current status (2026-12-01):** Stage 5 accepted; Phase 1 complete and accepted by the owner, including Stage 6 using existing validation evidence. Sections 1–10 retain historical execution evidence; Section 11 records the latest validation; Section 12 records closure.

## 1. Work packages

| Package | Scope | Status |
|---|---|---|
| WP1 | Installable executable, help, output/errors and four read commands | Complete; checkpoint `0489e93` |
| WP2 | Resource/type creation and metadata updates, UTF-8 file/stdin input and clearing | Complete; checkpoint `6b591c7` |
| WP3 | Lifecycle/deletion commands; all 16 command mappings | Complete; checkpoint `dd0bff2` |
| WP4 | Real PostgreSQL CLI workflows, role authorization and password-file authentication | Complete; checkpoint `a226b9e` |
| WP5 | Cumulative regression, corrections and verification | Complete; tested checkpoint `44a10aa` |
| WP6 | Final usage documentation, report, audits and handover | Complete |

## 2. WP1 execution evidence

- Date: 2026-11-26, on the owner's Mac in the development checkout.
- Tested source checkpoint: `0489e9331661f7622b15569a81537f040f9740e0`.
  Tests ran before committing; the checkpoint contains the tested implementation,
  tests and entry-point metadata. The later documentation commit changes none of them.
- Runtime: existing project virtual environment with Python 3.12.10 and pytest 9.1.1.
- Installation refresh succeeded using existing dependencies:

```bash
.venv/bin/python -m pip install --no-deps --no-build-isolation -e .
```

The installed executable was tested from a temporary directory with libpq
variables removed. Help succeeded without requiring database configuration.
This verifies installation into the existing environment, not a fresh-environment
or Linux installation.

Final regression command:

```bash
.venv/bin/python -m pytest tests/unit -q --junitxml=/private/tmp/arkkan-stage5-wp1.xml
```

**Result: 658 passed in 1.27 seconds; zero failures, errors or skips.** This
includes 592 prior-stage unit cases and 66 CLI cases under S5-001–008. An earlier
run passed 653 cases before JSON-content coverage was expanded during review.

| IDs | Verified scope | Outcome |
|---|---|---|
| S5-001–002 | Syntax rejection, option scope, help at each implemented level, no database calls | Passed |
| S5-003–004 | Four read mappings, defaults/modes, literal arguments, exact content and JSON output | Passed |
| S5-005–006 | Human metadata, empty results, API errors, stdout/stderr and exit codes | Passed |
| S5-007–008 | Missing configuration and installed executable help outside the checkout | Passed |

JUnit artifact: `/private/tmp/arkkan-stage5-wp1.xml`; temporary files may be
removed by host cleanup. SHA-256: `eb855f3b9ebf41ec445352706fb696dd188d689fafb8137dfe5030e734390efc`.
Definitions and requirement mappings are in [TEST_SPECIFICATION.md](TEST_SPECIFICATION.md).

## 3. WP1 audits and corrections

Two source passes checked WP1 against the CLI contracts in TECHNICAL_REQ,
CODING_CONVENTIONS and TESTING: first argument routing, output, configuration,
help and isolation; then maintainability, API boundaries, dependency reuse and
regression coverage. No database policies or SQL calls were added to the CLI.

| Finding | Priority | Correction / evidence |
|---|---|---|
| JSON mode needed explicit empty/Unicode/newline content checks in addition to envelope preservation. | Low | Expanded S5-004; final 658-case run passed. |
| Read dispatch used an implicit fallback for the info command. | Low | Made info dispatch explicit and reject unsupported internal commands; regression passed. |

Documentation passes review README, DEVELOPMENT, TEST_SPECIFICATION, AGENTS,
ARKKAN_HANDOVER and the Stage 4/5 reports against the actual commands, source,
JUnit results and owner's sequencing decision. Content review corrects stale
Stage 5 authorization and Stage 4 push status. Quality review checks command
examples, links, progress tables and separation of package completion from
stage acceptance. No unresolved material WP1 finding remains.

## 4. WP2 execution evidence and audits

- Date: 2026-11-26, development checkout on the owner's Mac; existing Python
  3.12.10 / pytest 9.1.1 virtual environment.
- Tested source checkpoint: `6b591c7677f8428220c40caab3eca86c2dd5def8`.
  Tests ran before committing; the source/test checkpoint contains those exact
  files. Subsequent documentation edits do not change the tested implementation.
- Four commands added: `resource add`, `resource update`, `type add`, `type update`.

```bash
.venv/bin/python -m pytest tests/unit -q --junitxml=/private/tmp/arkkan-stage5-wp2.xml
```

**Result: 803 passed in 1.51 seconds; zero failures, errors or skips.** The run
includes 658 prior cases and 145 new WP2 cases (S5-009–018), for 211 CLI cases.
The initial 800-case run passed; audit added three failure/ordering cases.
The installed executable also successfully ran `resource add --help` and
`type update --help`, without a database connection.

JUnit artifact: `/private/tmp/arkkan-stage5-wp2.xml`; temporary files may be
removed by host cleanup. SHA-256: `4b9cf7677ef3efcce7bd6ce9de9d0804276e083f456a3f817e500040da95ddba`.

| IDs | Verified scope | Outcome |
|---|---|---|
| S5-009–011 | Creation defaults, literal values, UTF-8 file/stdin input, preservation and local errors | Passed |
| S5-012–014 | Metadata combinations, null clearing, type operations and invalid syntax | Passed |
| S5-015–016 | Help, human/JSON output, API error envelopes and exit codes | Passed |
| S5-017–018 | Sanitized read failures and syntax rejection before stdin consumption | Passed |

Source pass 1 checked command/API contracts, input preservation, omission versus
null, option combinations and safe errors against TECHNICAL_REQ's CLI section.
It identified a low-priority coverage gap for simulated permission failures and
syntax rejection before stdin consumption; S5-017–018 now cover these paths.
Source pass 2 checked maintainability, typed helpers, public API use, dependency
reuse and prior read-command regressions. Input branching was made clearer;
no unresolved material finding remains. The final unit run includes corrections.

README, DEVELOPMENT, TEST_SPECIFICATION, ARKKAN_HANDOVER and this report completed
content/compliance and separate quality audits. Checks compared actual source,
help, Git revision and JUnit evidence with documentation, verified preservation
of historical results, and distinguished eight implemented commands from pending operations.
The stale WP1 push status and pending creation/update descriptions are updated.
No real database authorization or persistence is inferred from unit doubles.
The quality pass verified command examples, local link targets, test names and
cross-document progress consistency; no additional material finding remained.

## 5. WP3 execution evidence and audits

- Date: 2026-11-26, development checkout on the owner's Mac; existing Python
  3.12.10 / pytest 9.1.1 virtual environment.
- Tested source checkpoint: `dd0bff247b4b9ed7f3a29526fcfbb57c2010e13a`.
  Tests ran before commit; the checkpoint contains the tested source and tests.
- Eight lifecycle/deletion commands complete all 16 CLI mappings. No SQL,
  dependencies, configuration or public Python API contracts changed.

```bash
.venv/bin/python -m pytest tests/unit -q --junitxml=/private/tmp/arkkan-stage5-wp3.xml
.venv/bin/arkkan resource state --help
```

**Final result: 931 passed in 1.77 seconds; no failures, errors or skips.** This
includes 803 prior cases and 128 WP3 cases under S5-019–024 (339 CLI cases total).
The initial run passed 923 cases; review added eight force-scope checks for
previously implemented commands. Installed executable help succeeded without a
database connection and describes the restricted force behavior.

JUnit artifact: `/private/tmp/arkkan-stage5-wp3.xml`; host cleanup may remove it.
SHA-256: `50e03d23644be33ce207ba7a6e54248d05a4e39be4f19b3fb746b496c9afba08`.

| IDs | Verified scope | Outcome |
|---|---|---|
| S5-019–020 | Eight exact API mappings, literal inputs, human/JSON output and error streams | Passed |
| S5-021–022 | Boolean force/default behavior and successful zero counts | Passed |
| S5-023–024 | Invalid syntax/options before calls, force exclusion on all other commands and help | Passed |

Source audit 1 compared command mappings and response fields with TECHNICAL_REQ
CLI and Admin API sections, including `changed_count` for bulk state operations.
It found a low-priority coverage gap: force rejection was checked only for new
commands. Eight cases now verify rejection on the earlier commands as well.
Source audit 2 checked explicit dispatch, public API boundaries, typed helpers,
shared output handling, independent expected test values and regression coverage.
No additional material finding remained. The final run includes the correction.

README, DEVELOPMENT, TEST_SPECIFICATION, ARKKAN_HANDOVER and this report completed
separate content/compliance and quality audits. Content checks reconciled command
syntax, policy descriptions, test names/counts, JUnit evidence, Git checkpoints
and pending work with requirements and implementation. The revised files retain
historical results and the owner's deferred acceptance. Quality checks cover
readability, examples, local links and consistent progress/pickup guidance.
Minor wording/wrapping corrections clarify the overview and WP2 push status;
no material content discrepancy or unresolved quality finding remained.
Database CLI validation was not executed in WP3; WP4 evidence follows.

## 6. WP4 execution evidence and audits

- Date: 2026-11-26, development and staging checkouts on the owner's Mac.
- Python 3.12.10 / pytest 9.1.1; real installed executable and Psycopg/PostgreSQL.
- Initial test checkpoint: `c1db1fcaaa724e305bea1ed2dc6cc0892bbcc85d`.
- Final audited checkpoint: `a226b9e715286b0aa19b857c95333e42a92e7347`.
- No application source, SQL, configuration or dependency changes were required.

Development regression: `.venv/bin/python -m pytest tests/unit -q --junitxml=/private/tmp/arkkan-stage5-wp4-unit.xml`
passed **931 cases in 1.72 seconds**. Staging's editable installation was refreshed
with `.venv/bin/python -m pip install --no-deps --no-build-isolation -e .`.

Initial staging run at `c1db1fc`:

```bash
.venv/bin/python -m pytest tests/e2e -q --junitxml=/private/tmp/arkkan-stage5-wp4-e2e.xml
```

**5 passed in 337.77 seconds**, no failures, errors or skips. Tests exercise all
16 command mappings with actual database calls, both roles and password-file
credentials. Each executable invocation is preceded by staging verification;
child processes use explicit target settings, with no API/driver doubles.
Fixtures reset only known application objects/roles using the existing guarded
helpers. Temporary credentials are protected, checked for preservation and removed.

Final staging run at `a226b9e`:

```bash
.venv/bin/python -m pytest tests/unit tests/e2e -q --junitxml=/private/tmp/arkkan-stage5-wp4-final.xml
```

**936 passed in 345.40 seconds**, comprising 931 unit cases and all five e2e
cases; zero failures, errors or skips. The post-run command
`.venv/bin/python scripts/manage_environment.py check` passed, and staging
remains clean at the tested revision. Earlier-stage integration tests were not
rerun in WP4; cumulative unit/integration/e2e regression remains WP5.

| IDs | Scope | Final outcome |
|---|---|---|
| S5-025 | Literal identifiers, file/stdin/empty content, all reads for both roles, metadata updates | Passed |
| S5-026 | Lifecycle/deletion, force restrictions, atomic rejections, retained definitions and counts | Passed |
| S5-027 | Reader denial for all 12 writes, human/JSON errors, missing-password failure/recovery | Passed |
| S5-028 | Local UTF-8/syntax failure, sanitized errors and data preservation | Passed |
| S5-029 | Injected database failure, rollback, diagnostic sanitization and recovery | Passed |

Source audit 1 checked command coverage, real persistence, role/password-file
behavior, binary input/output and staging isolation. It identified insufficient
proof that metadata clearing changed stored values: `93a5286` sets nonempty
metadata, verifies stored empty strings and revised version information, then
verifies cleared nulls.
Source audit 2 checked helper reuse, cleanup, timeout behavior, credential handling
and maintainability. `a226b9e` compares password-file hashes so assertion failures
cannot print credential contents. All five cases passed again after this fixture
correction, which affects every case. No database policy or safety guard was bypassed.

README, DEVELOPMENT, TEST_SPECIFICATION, ARKKAN_HANDOVER and this report each
received full-file content/compliance and separate quality review passes.
Pass 1 compared the CLI requirements, test source, Git checkpoints and execution
evidence; it clarified historical pending-status wording and corrected the
metadata-audit description to match the actual assertions. Pass 2 checked
commands, test names, local link paths, progress/pickup consistency and readability.
It distinguished Stage 4 regression instructions from Stage 5's added e2e suite
and made S5-025's version-information coverage precise. Final results and
post-run status were rechecked against JUnit and command output. Baseline diffs
preserve historical evidence and owner decisions. No unresolved material finding
remains; stage acceptance and the validation limits below remain unchanged.

Supplementary JUnit files may be removed by host cleanup. SHA-256:

- Development unit: `6447854216d0be098bb15e584398398b9c94a500f11815baebb8c9c1a113da2b`.
- Initial e2e: `5705828b8290ed2fc7a9aee9a7abd115760d6cd01df8c7b73fc1d13870e97d70`.
- Final unit/e2e: `14df1648690436b273a445e4a0c0940aeb252a1b63d2b6e6409e77a687802527`.

## 7. WP5 cumulative regression

- Date: 2026-11-26; owner's Mac, staging checkout.
- Tested checkpoint: `44a10aaebe99cf780f01fe3e5f10752e023bfd14`.
- The checkout was clean and `scripts/manage_environment.py check` passed before execution.
- No source, test, SQL, dependency or configuration changes were required.

```bash
.venv/bin/python -m pytest tests/unit tests/integration tests/e2e -q --junitxml=/private/tmp/arkkan-stage5-wp5-44a10aa.xml
```

**1,021 passed in 2,288.11 seconds (38 minutes 8 seconds)**; zero failures,
errors or skips. JUnit confirms 931 unit, 85 integration and five e2e cases,
covering all 170 specified identifiers. These are 170 test functions expanded
by parameterization into 1,021 executions, not 1,021 function definitions.
This is one complete successful run at the stated revision, including container
persistence, initialization, SQL policy/concurrency, Python API and real CLI workflows.

S2-030 container recreation passed; the earlier Stage 4 port conflict did not
recur in this run. This observation does not establish its original cause.
Post-run `.venv/bin/python scripts/manage_environment.py check` passed, staging
remains clean at `44a10aa`, and development source/tests/SQL/dependencies still
match the tested revision. Application fixtures were reset by the tests;
development database contents were not changed.

JUnit: `/private/tmp/arkkan-stage5-wp5-44a10aa.xml` (subject to host cleanup).
SHA-256: `0f506e81a487a85af7a00ab531ef3ce6ebac351b3e9c3546361c34a5a6915436`.

Requirements/correctness review checked all CLI command mappings, argument
validation, content preservation, metadata clearing, output/error contracts,
permissions and transaction boundaries against the CLI requirements and tests.
A source/specification check matched all 170 unique identifiers, S1-001–006,
S2-001–068, S3-001–032, S4-001–035 and S5-001–029, to executable test functions.
The separate maintainability review checked public API dispatch, helper reuse,
fixture isolation/cleanup, subprocess limits and dependency/entry-point metadata.
No new material source finding or code correction was identified.

README, ARKKAN_HANDOVER and this report received full-file content/compliance
and separate quality audits. Content checks compared the CLI requirements,
source/specification inventory, Git revision, JUnit counts and actual commands;
progress and pickup instructions now identify WP6 while preserving earlier
results and deferred acceptance. Quality checks verified local links, commands,
terminology, readability and cross-document status. Minor pickup wording was
clarified; no unresolved material finding remains. Final outcome and environment
status were rechecked after execution, and baseline diffs preserve unrelated
content. Test definitions and development commands remain unchanged, so their
documents need no WP5 edit.

## 8. WP6 documentation closeout

WP6 changes only README, DEVELOPMENT, AGENTS, ARKKAN_HANDOVER and this report.
The CLI reference now includes an owner walkthrough for target selection,
initialization prerequisites, credentials, creation/reads, metadata clearing,
reader denial, local rejection and scoped cleanup. DEVELOPMENT provides the
cumulative staging recipe and explains the 170 functions / 1,021 executions.
The registry and handover identify final status and the pending owner decisions.
No new automated test result is claimed; WP5 remains the cumulative evidence.
The tested implementation, tests, SQL, dependencies and configuration are unchanged.

Both documentation audit passes read all five changed files in full. Pass 1
compared CLI and initialization requirements, functional lifecycle policies,
TESTING, CLI/API source, the test specification, Git checkpoints and WP5 JUnit
evidence. It corrected stale progress/push status and removed a draft reference
to a specific initialization diagnostic that the API does not provide. Pass 2
checked reader flow, shell context, command syntax, links, terminology and
cross-document acceptance status; it clarified the repository-root prerequisite
and report wording. Corrections were reread and baseline diffs preserve historical
results, unrelated content and owner decisions. No material finding remains.
These were distinct passes by the coding assistant, not separate reviewers.

WP6 verification on 2026-11-26: the documented `--collect-only -q` command
collected 1,021 tests; an AST inventory confirmed 118/47/5 test functions in
12/3/1 unit/integration/e2e files. Installed `resource state --help` succeeded.
Local Markdown paths and heading anchors and `git diff --check` passed.
The retained WP5 JUnit checksum and 1,021/0/0/0 test/failure/error/skip counts
were rechecked. Git comparison against `44a10aa` found no changes to application
source, tests, SQL, dependencies or Compose configuration. No database operations
or manual walkthrough were executed for this documentation package; fresh-setup
verification remains Stage 6. No new test definitions require specification edits.

## 9. Remaining validation and limitations

WP1–WP3 used local doubles; WP4 adds actual CLI database evidence separately.
The existing Stage 4 integration evidence is not relabeled as CLI evidence.

All six work packages, command mappings and cumulative regression are complete.
Stage 5 is ready for owner acceptance; Stage 4 acceptance remains deferred until
owner CLI validation. No owner results or acceptance are inferred. Stage 6
fresh-setup and complete Phase 1 validation remain separate, unauthorized work.
WP4/WP5 reset staging application fixtures;
development database contents were not changed. Linux execution and owner manual
validation are not established by these macOS tests.


## 10. Independent audit corrections (2026-11-29)

The owner supplied CLI-001 (major credential disclosure) and CLI-002 (major
Unicode output failure) against `88722af02ec815b8ae612856f923bed532165356`.
The independent run reported 338 unit passes and one deselection on Python
3.13.5, with no PostgreSQL rerun. These are owner-supplied results, not this
assistant's executions. Both defects reproduced independently on Python 3.12.10:
separate/equals `--password` forms echoed a dummy value on stderr with exit 2;
human and JSON Unicode content under ASCII stdout exited 1 with UnicodeEncodeError.

| Finding | Root cause | Correction and traceability |
|---|---|---|
| CLI-001 | argparse includes rejected values in errors; prior tests checked rejection but not confidentiality. | A shared parser flag detects attempted password arguments and substitutes safe password-file guidance only on errors, including nested parsers. Valid literal identifiers remain unchanged. S5-030–032 and strengthened S5-028. |
| CLI-002 | Text output inherited stdout encoding; prior unit capture streams used Unicode-compatible encoding. | Configure UTF-8 stdout/stderr with exact newline handling, flush before exit, and handle output failures safely without retrying API calls. S5-033–035; all real CLI workflows now start with ASCII output settings. |

Source audit 1 checked confidentiality at root/group/operation levels, nested
failure paths, literal identifiers, Unicode content and full response equality,
stream/exit semantics and public API boundaries against TECHNICAL_REQ's CLI and
Security sections. It found a closed-descriptor edge case: opening the null sink
can reuse the descriptor being repaired. Cleanup now keeps that descriptor open;
S5-035 verifies both stdout and stderr failures. Source audit 2 reviewed helper
scope, shared parser construction, stream ownership, buffering/shutdown, explicit
subprocess limits and fixture isolation. It removed a redundant test finally
block. No dependencies, database policies, requirements or public operations changed.

Development regression on Python 3.12.10:

```bash
.venv/bin/python -m pytest tests/unit -q --junitxml=/private/tmp/arkkan-cli-audit-unit.xml
```

**1,005 passed in 8.95 seconds**, zero failures/errors/skips. Tested source and
tests are committed as `acfdab6`; six new functions add 74 parameterized executions.
The initial focused CLI run passed 138 executions before closed-descriptor
coverage was added. The complete suite inventory at that historical correction checkpoint was 1,095 executions: 176 functions in 16 files, comprising 124 unit functions (1,005 executions), 47 integration functions (85 executions) and five end-to-end functions (five executions). This is historical collection information, not a claim that every execution passed at that checkpoint.

Staging's initial `manage_environment.py check` reported its container stopped.
An initial unit/e2e run at `acfdab6` produced **1,005 passed and five setup errors
in 9.60 seconds**, no test failures/skips; all five e2e guards refused the stopped
target before application setup. That run used
`--junitxml=/private/tmp/arkkan-cli-audit-acfdab6.xml`. The subsequent corrected
run uses a distinct filename to retain the failed-run evidence.


### Checklist reassessment

The supplied checklist uses equal weights and 1/0.5/0 scoring. Its baseline is
26.5/28 (94.64%) forward and 22.5/24 (93.75%) reverse. REQ/CAP labels below are
external audit identifiers, not new project requirements. The three baseline
partial items were REQ-22/26/27 and CAP-19/22/23. All other baseline items scored 1.
The following evidence mapping retains the supplied granularity and portability
assessment by inspection; final scoring is contingent on the corrected run.

| Requirement | Assessed item | Implementation / test evidence |
|---|---|---|
| REQ-01 | `resource get` | `_cli.py` parser and public API dispatch; S5-003–004,025. |
| REQ-02 | `resource list` | `_cli.py` parser and public API dispatch; S5-003,005,025. |
| REQ-03 | `resource default` | `_cli.py` parser and public API dispatch; S5-003,005,025. |
| REQ-04 | `resource info` | `_cli.py` parser and public API dispatch; S5-003,005,025. |
| REQ-05 | `resource add` | `_cli.py` parser and public API dispatch; S5-009–011,025. |
| REQ-06 | `resource update` | `_cli.py` parser and public API dispatch; S5-012,014,025. |
| REQ-07 | `type add` | `_cli.py` parser and public API dispatch; S5-013,025. |
| REQ-08 | `type update` | `_cli.py` parser and public API dispatch; S5-013,025. |
| REQ-09 | `type delete` | `_cli.py` parser and public API dispatch; S5-019,026. |
| REQ-10 | `resource delete-version` | `_cli.py` parser and public API dispatch; S5-019,026. |
| REQ-11 | `resource delete-obsolete` | `_cli.py` parser and public API dispatch; S5-019,026. |
| REQ-12 | `resource cleanup` | `_cli.py` parser and public API dispatch; S5-019,026. |
| REQ-13 | `resource delete` | `_cli.py` parser and public API dispatch; S5-019,026. |
| REQ-14 | `resource state` | `_cli.py` parser and public API dispatch; S5-019,021,026. |
| REQ-15 | `resource state-all` | `_cli.py` parser and public API dispatch; S5-019,022,026. |
| REQ-16 | `resource state-matching` | `_cli.py` parser and public API dispatch; S5-019,022,026. |
| REQ-17 | Installable executable | pyproject console entry point; S5-008 and real installed e2e executable. |
| REQ-18 | macOS/Linux portability | Standard-library/Psycopg implementation inspected; macOS execution only. Native Linux remains unexecuted and Phase 2 validation is pending. |
| REQ-19 | Exclusive public Python API access | `_read_response`, `_write_response`, `_lifecycle_response` call only public functions; S5-003,009,012,013,019. |
| REQ-20 | libpq connection configuration | Unchanged `_config`/`_api`; S1-002–006, S4-008, S5-007,027. |
| REQ-21 | PostgreSQL authorization | No CLI role gate or direct SQL; S5-027 real reader denial for all 12 writes. |
| REQ-22 | Credential confidentiality/rejection | Shared parser diagnostics; S5-030–032 and S5-028. Password-file authentication remains S5-027. |
| REQ-23 | Literal values | Dispatch remains unchanged; S5-003,009,013,020,025,032. |
| REQ-24 | Validation/option scope | Existing argparse behavior retained; S5-001,014,018,023,028,031. |
| REQ-25 | Help at all levels | S5-002,015,024; S5-034 also checks help output failure. |
| REQ-26 | Human/exact content output | UTF-8 stream setup with no newline translation; S5-004–005,010,016,019,025,033–035. |
| REQ-27 | Complete JSON output | Existing full-envelope serialization retained; S5-003–004,006,016,019,025,033. |
| REQ-28 | Streams/normal exit codes | S5-001,006,011,014,016,019,023,027–028,030,033–035; no retry on output failure. |

Reverse mapping: CAP-01–16 map one-to-one to REQ-01–16 above. The eight shared
capabilities map as follows; inspection found no additional operational commands.

| Capability | Requirement mapping | Evidence |
|---|---|---|
| CAP-17 — executable/installation | REQ-17,18 | Entry point, installation/help and portability inspection above. |
| CAP-18 — dispatch/authorization | REQ-19,21 | Public API mappings and real role tests above. |
| CAP-19 — connection/credentials | REQ-20,22 | Runtime settings, real authentication and corrected diagnostic tests. |
| CAP-20 — arguments/validation | REQ-23,24 | Literal routing, syntax and option-combination tests. |
| CAP-21 — help | REQ-25 | Root, groups and all operation help tests. |
| CAP-22 — human output | REQ-26 | Exact UTF-8 content/metadata/error and output-failure tests. |
| CAP-23 — JSON | REQ-27 | Full success/error envelope equality under all tested encodings. |
| CAP-24 — exits/errors | REQ-28 | Existing normal exits and new controlled output-failure exits. |

This checklist groups many behaviors per command and is not exhaustive atomic
requirements traceability or a code-coverage measurement. It cannot establish
absence of all defects. Owner acceptance and Stage 6 authorization remain separate.

## 11. Stage 5 regression and manual verification (2026-12-01)

### Evidence and environment

- Final tested commit: `8bfe00e2c21e3762759d8bf5103a0da83f4b8fb3`, identified by the owner in development and selected for detached staging deployment. The owner supplied terminal results; no independent execution on the reviewer's machine is claimed. The post-checkout commit hash was not separately supplied.
- macOS (Darwin), Python 3.12.10, pytest 9.1.1; staging database `arkkan_test` at localhost:5442; development database `arkkan_dev` at localhost:5441.
- The CLI recovery added profile support, offline help and concise errors, and the new `type list` operation. Migrations 038 and 039 install the SQL function and reconcile access. There are 17 database operation mappings in the current baseline.

### Execution and retest results

| Execution | Result | Duration |
|---|---|---|
| Recovery baseline unit tests | 1,216 passed | 31.24 s (staging) |
| Recovery baseline integration tests | 85 passed | 1,964.08 s |
| Recovery baseline e2e tests | 6 passed | 396.28 s |
| Type-list development unit suite | 1,236 passed | 33.15 s |
| Type-list targeted integration | 3 passed | 155.86 s |
| S5-025 targeted e2e | 1 passed, 5 deselected | 115.83 s |
| Full regression before test-policy correction | 1,326 passed, 2 failed | 154.99 s |
| Development unit suite after correction | 1,236 passed | 32.06 s |
| Final staging full regression | 1,327 passed, no failures reported | 152.83 s |
| Final targeted S5-025 with fixture tracing | 1 passed | 8.98 s |

The final full suite comprised 1,236 unit, 85 integration and 6 e2e executions (91 database-suite cases confirmed by setup-plan collection). The earlier type-list e2e filter selected no tests; no pass is attributed to that filter. The final regression command was `.venv/bin/python -m pytest tests -v --durations=10`.

### Failure and correction evidence

S3-007 and S3-019 failed because historical upgrade tests expected 24 and 20 additional SQL functions respectively; the actual counts were 25 and 21. The existing-function preservation assertions passed, but subsequent assertions in those failed runs were not reached. The owner approved deferring formal production-version upgrade testing until a production baseline exists, retaining clean initialization, idempotency, data/configuration preservation and contract-based function tests. S3-007 was repurposed for current-version reruns; S3-019 retired. The final regression passed after the test and specification corrections. No application code change was made for that correction.

### Test isolation investigation

The owner supplied `--setup-plan -v` output for all 91 integration/e2e cases, demonstrating function-scoped guards and applicable preparation fixtures. The actual S5-025 run used `--setup-show --durations=0`, reporting setup 0.81 s, call 7.25 s and teardown 0.14 s, versus earlier 13.01 s, 99.54 s and 3.25 s. The fixture source review reported that real initialization, cleanup and staging safety checks remained in place. These results support continued fixture execution and isolation; the underlying cause of the performance improvement remains unconfirmed.

### Manual profile verification

Initial read operations failed after automated tests cleaned the staging application objects. The owner ran `scripts/init_db.py --check` (all 39 pending) and `--apply` (39 applied) on staging. Development check reported migrations 001–016 unchanged and 017–039 pending; subsequent explicit development reads succeeded. Identical initial results alone did not establish target isolation.

| Manual verification | Observed outcome |
|---|---|
| Staging editable CLI and system-wide CLI `type list` | Seven seeded types in alphabetical order; system flags and descriptions displayed |
| `--profile dev_admin` and `--profile stage_admin` | Both returned successful results after initialization |
| Temporary staging-only type `profile_verification_test` | Created successfully with explicit staging profile |
| Development `type list` after marker creation | Seven types; marker absent |
| Staging `type list` after marker creation | Eight types; marker present and non-system |
| `arkkan profile current` | Active selection remained `stage_admin`, localhost:5442, `arkkan_test`, postgres |
| Staging marker deletion and listing | Deletion succeeded; seven original types remained |
| Missing required `-t` on `resource list` | Concise error and relevant help command; no full usage dump |

These are owner-reported real cross-instance results, distinct from automated parameter/role-selection coverage. No claim of automated two-instance testing is made. The staging marker was removed; no development marker was observed.

### Acceptance disposition

The Stage 5 technical validation gate is supported by the successful automated regression and manual evidence above. Native Linux execution remains unverified and is assigned to Phase 2 in the revised technical requirements. The three deferred CLI usability items (migration presentation, explicit profile confirmation and silent successful writes) are not implemented or counted as passed requirements. Formal owner acceptance is recorded separately in Section 12; it is not inferred from test results. Final documentation checkpoint verification remains outstanding.

## 12. Phase 1 acceptance disposition (2026-12-01)

The owner explicitly approved closure of Phase 1 after agreeing that the existing end-to-end validation satisfies Stage 6. Stages 4, 5 and 6 are accepted. Stages 1–3 were previously accepted. This disposition reuses actual execution evidence; no separate Stage 6 run or additional test results are claimed.

| Stage 6 validation gate (Technical Requirements, Phase 1 Implementation Strategy) | Evidence reused |
|---|---|
| All Phase 1 acceptance tests pass on macOS | Final full regression: 1,327 passed, 152.83 seconds (Section 11). |
| Fresh setup | S2-060 clean initialization and dry run; independent application setup in database fixtures; manual staging initialization applied all 39 migrations. |
| Representative successful workflows | S5-025 creation, reads and metadata; S5-026 lifecycle and deletion; PROF-016 staging selection and role isolation; manual two-instance profile verification and cleanup. |
| Representative failed workflows | S5-027 reader denial/authentication; S5-028 local failures preserve database; S5-029 database failure rollback. |
| Setup and usage documentation | Consolidated README and Development Guide prepared and reviewed; repository installation/checkpoint not independently verified. |

The cumulative suite includes 1,236 unit, 85 integration and six E2E test executions. The tested revision is the owner-supplied `8bfe00e2c21e3762759d8bf5103a0da83f4b8fb3`; staging HEAD was not separately printed after checkout. The documentation-only closure changes do not alter executable tests, SQL or application code. Linux runtime validation, production recovery and formal production upgrade testing remain deferred as specified. The cause of the speed improvement remains unconfirmed. Two historical documentation relocation checks remain open as described in the [handover](../ARKKAN_HANDOVER.md). Final repository installation and Git checkpoint verification remain outstanding; no commit or push is claimed.
