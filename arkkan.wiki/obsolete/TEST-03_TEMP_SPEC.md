# TEST-03 — Temporary Design Specification

## Document Scope

**Audience:** Project owner and LLM developers reviewing and implementing TEST-03.

**Purpose:** Preserve the agreed requirements and design decisions for TEST-03, support implementation planning and subsequent review.

**Inclusions:** Approved design decisions, existing applicable backlog constraints, proposed but unresolved decisions, migration and acceptance workflow, and documentation restructuring.

**Exclusions:** Product functionality changes, Phase 2 development, finalized YAML schema, implementation code, new test execution evidence (historical baseline summaries are included), and permanent project governance.

**Status: OBSOLETE -- DO NOT READ -- SKIP DOCUMENT**

## Mandatory Rules

- This is a temporary review record, not a new permanent project document or implementation authorization. Do not add it to the repository or registry without authorization.
- Distinguish approved requirements from open proposals. Do not advance to another clarification question until the current material decision is explicitly approved or deferred by the owner. Questions, exploratory feedback and silence are not approval.
- Follow the supplied developer prompt, architecture principles, clarification processes and project governance. Prioritize compliance and quality over speed.
- Do not implement until explicitly authorized. Obtain owner acceptance of the complete unit-test pilot before migrating other test types.
- Do not introduce unnecessary fields, files, dependencies, infrastructure or procedures. Justify each data element by its purpose, consumer and consequence of omission; omit information that serves no purpose.

## 1. Objective and baseline

TEST-03 is a dedicated testing infrastructure work package after Phase 1 and before Phase 2. Replace independently maintained test specifications with authoritative metadata in test source, from which human-readable Markdown is generated. Preserve existing test behavior, scenarios, assertions, coverage, isolation, independent setup/teardown and staging safety. Reproduce the recorded Phase 1 regression results; replace obsolete execution documentation as specified in Section 8. No product functionality changes. TEST-03 completion does not authorize Phase 2.

The backlog and handover establish the original direction. The approved decisions below refine that direction, including removal of requirement references and legacy ID fields, numbered variants, source-local retirement records, four generated documents instead of one, and a new consolidated Phase 1 execution report in place of legacy reports. Reconcile affected permanent documentation during authorized implementation; do not silently retain superseded rules.

## 2. Test specification authoring requirements

The primary audience for generated Markdown is human. An LLM can also consume the specification within the test source alongside the code. The reader must be able to see the scope, scenario, actual inputs, outcomes and directly tested functions, and assess what was and was not tested without reading the implementation.

### 2.1 Content contract (conceptual; concrete schema is an engineering deliverable)

| Information | Required meaning and inclusion rules |
|---|---|
| Test ID | Permanent identifier in the namespace for the test type. |
| Classification | Explicit mapping of each tested Software Component to one or more Functional Domains actually verified within that component. Use only approved vocabulary values; do not infer coverage from incidental calls. |
| Scenario | Specific use case or operation under test, with sufficient context to understand it independently (e.g., table creation during initialization). A component/domain combination may contain multiple scenarios, whether sequential or independent. |
| Functions under test | Module-qualified names of functions directly and explicitly tested. Exclude incidental calls, fixtures, setup helpers and functions merely invoked indirectly. |
| Test intent | Identify the variation of the scenario being exercised, such as success path, error path or boundary condition. Include for each variant. |
| Relevant inputs | Exact input values or conditions that matter to the behavior and expected result. Exclude incidental test data, whether hardcoded or randomly generated. |
| Specific preconditions | Include only starting conditions specific to the case or variant that are necessary to understand its behavior; omit when none apply. Exclude general infrastructure readiness and routine setup. |
| Expected results | Only conditions that actually determine test pass/fail. Do not claim outcomes that the test does not verify. |
| Variants | Explicit numbered variations of the same test case with intent, relevant inputs, applicable specific preconditions and expected results. |
| Retirement status | Mark retained specifications of retired cases or variants so the script can recognize them and exclude them from generated coverage. Exact representation is an engineering responsibility. |

Do not add a separate procedure section, legacy ID field, explicit requirement-document references, generic preconditions, filler, or redundant data that can reliably be derived. A separate Context field was proposed earlier but not approved; the scenario must establish the necessary context without proliferating fields. Do not add a title that duplicates the scenario. For a case without variants, capture its intent, relevant inputs, specific preconditions when applicable, and pass/fail conditions at case level. For cases with variants, define common information once and record variant-specific differences without obscuring the effective inputs or expected results of any variant.

### 2.2 Mandatory LLM authoring rules

- Inspect the actual test implementation, including relevant parameter sets and assertions, before describing it. Use applicable requirements to audit correctness and coverage, without embedding brittle requirement-document references.
- Describe what the test actually verifies, not what it is intended to verify. If a test is deficient, report the deficiency rather than writing a stronger specification than its assertions support.
- Use precise, concise technical language and exact technical identifiers. Make each specification self-contained for a human reader.
- Include meaningful values and conditions only; never insert generic statements merely to populate a field.
- Run `categories` to obtain both approved vocabularies and their definitions, and `schema` to obtain the current metadata contract before authoring. Reuse approved values and obtain owner approval before adding a component or domain.
- Follow the YAML formatting conventions defined in TEST_STRATEGY.md. The LLM audits formatting and semantic correctness against code; the script validates structural compliance, not prose quality or formatting style.
- Do not manually edit generated specifications.

### 2.3 Classification model and governance (approved)

The single-dimensional category model is superseded. Classification uses two controlled vocabularies with explicit component-to-domain mapping. A test may cover several components and several domains per component, but only relationships justified by behavior explicitly verified by that test may be recorded. Independent component and domain lists are not permitted because they obscure which domain is tested in which component.

**Approved Software Components**

| Component | Definition |
|---|---|
| Environment | Infrastructure, containers, storage and operating environments. |
| Database | Database schema, SQL functions, triggers and persistence. |
| Application | Application logic and programmatic interfaces. |
| Scripts | Deployment, administration, development and testing utilities. |
| CLI | Command-line user interface. |

Web UI is deferred until implemented; it is not an approved active classification value.

**Approved Functional Domains**

| Domain | Definition |
|---|---|
| Configuration Management | Configuration settings, profiles and parameter management. |
| Lifecycle Management | Installation, provisioning, initialization, upgrades and removal. |
| Security Management | Authentication, authorization, confidentiality and security controls. |
| Fault Management | Failure detection, error handling, diagnostics and recovery. |
| Performance Management | Latency, throughput, capacity and resource utilization. |
| Data Integrity | Data validity, consistency, immutability and transactional integrity. |
| Business Functionality | Product capabilities, operations and business rules. |
| Operational Management | Monitoring, logging, auditing and operational administration. |
| Usability | User interaction, navigation, help and presentation. |

Illustrative approved mapping structure (not a claim about an existing test):

```yaml
classification:
  Database:
    - Security Management
    - Data Integrity
  Application:
    - Data Integrity
```

The generated document must preserve the mapping explicitly, for example:

| Software Component | Functional Domains |
|---|---|
| Database | Security Management, Data Integrity |
| Application | Data Integrity |

This example records security coverage only for Database, not Application. The `categories` command displays both vocabularies separately with their definitions. The script is their sole authority and rejects unapproved values and invalid mapping structures. TEST_STRATEGY.md defines the governance and discovery process without duplicating the vocabulary. New components and domains require owner approval. The initial vocabularies and mapping are approved; no additional taxonomy approval is pending.

## 3. Identifier rules

| Test type | Case ID format | Example variant |
|---|---|---|
| Unit | UT-NNNN | UT-0001.01 |
| Integration | IT-NNNN | IT-0001.01 |
| End-to-end | E2E-NNNN | E2E-0001.01 |
| Manual | MT-NNNN | MT-0001.01 |

Each test type has an independent namespace with four-digit, zero-padded case numbers starting at 0001. Cases without variants use the parent ID only. Variants use a two-digit, zero-padded suffix starting at 01, independent within the parent case. Explicit numbered variants and their order-independent mapping are approved. The retirement decisions preserve used identifiers. Allocate new variant numbers above the highest previously allocated suffix in that case, including retired variants; never reuse a retired suffix.

Case IDs are permanent, independent of phase, functional area and filename. Editing, renaming or moving a case within its type does not change its ID. Reclassification retires the old ID and assigns a new one in the destination namespace (existing backlog rule). Allocate new case IDs by finding the highest previously assigned ID, including retired cases, and incrementing it; do not reuse or renumber IDs. No automatic ID assignment utility or persistent sequence counter. The inventory reports allocation information; the developer or LLM assigns IDs.

For executable variants, explicitly associate each parameter set with its permanent variant ID, using pytest parameter identification. Do not derive IDs from parameter position or execution order. Reordering, inserting or retiring variants must not change existing variant IDs. Documented active variants and executable variants must correspond one-to-one. Example (illustrative IDs only):

```python
@pytest.mark.parametrize("value", [
    pytest.param(None, id="UT-0003.01"),
    pytest.param("", id="UT-0003.02"),
    pytest.param(" ", id="UT-0003.03"),
])
```

Structural validation can establish identifier correspondence for supported representations; semantic auditing must confirm each variant describes its actual scenario. Inspect stacked decorators, dynamically constructed parameter sets and other existing patterns before finalizing the extraction contract; preserve all existing execution scenarios. If necessary, refactor parameter declarations without changing their effective values or combinations. Do not claim that static validation guarantees runtime behavior it cannot establish.

Every automated test must expose its permanent case ID in pytest execution results, including tests without variants. Variant execution results must expose their full variant IDs, which include the parent ID. The mechanism for exposing non-parametrized IDs is an implementation decision; preserve test behavior and verify execution output.

### 3.1 Retirement

- Retired variant: remove executable parameter set, retain its specification in the original test docstring and mark it retired.
- Retired case: remove executable test function, retain its structured specification as a marked comment in the same source file.
- Retired manual case: retain its specification in the manual YAML source and mark it retired.
- Retired IDs remain reserved; include them in uniqueness checks and inventory. Exclude retired cases and variants from generated Markdown. No separate retirement register.
- If a whole case is retired, preserve its variant identifiers as part of the retained specification; count them as retired in inventory. Exact comment markers, status representation and handling of retired parent cases are to be finalized in the schema.

## 4. Architecture and authoritative sources

Use YAML embedded in Python test function docstrings. Extract without importing or executing test modules. Use Python AST for docstrings and source tokenization for retired specification comments; parse YAML with an established library. The YAML dependency is justified by nested lists and variants rather than custom syntax and parser maintenance. Exact library/version and integration into existing dependency management remain implementation details to establish.

Manual tests have a dedicated YAML file under tests/, with the common metadata contract wherever applicable. Exact filename is not yet selected. The generator includes active manual cases in their own generated document.

The standalone development script must operate independently of arkkan runtime, PostgreSQL, Docker and test execution. It must be usable by the LLM in its own supported development environment. It must execute on macOS and Linux, including the LLM Linux environment, using Python 3.12 and compatible later versions available there; do not enforce an exact interpreter version for this utility. Keep dependencies minimal, explicitly declared and pinned per project conventions. Use portable paths and avoid OS-specific commands. Verify compatibility by actual execution and report any untested environment. It is not a development checkpoint tracker; Git and existing project documentation remain authoritative for progress. No source-writing or auto-correction mode.

The script is the single authority for test metadata format, field definitions, identifier rules, classification vocabularies and structural validation. The schema must expose field purpose, meaningful inclusion/exclusion criteria and constraints, so an LLM can author compliant metadata without guessing. Its discovery commands expose the rules it enforces; avoid duplicated internal definitions as an engineering responsibility. TEST_STRATEGY.md governs authoring, semantic quality, formatting conventions, workflow and audits and directs developers/LLMs to the script for the current contract. No separate schema or classification vocabulary file and no parsing of Markdown for machine rules.

## 5. Script interface and behavior

Approved command names (script filename and optional case-ID argument syntax not finalized):

| Command | Purpose |
|---|---|
| inventory | Report active and retired case and variant counts per type, highest allocated case ID and next available case ID. Optional case ID provides active/retired variant counts, highest allocated variant ID and next available variant ID. |
| categories | Display the approved Software Component and Functional Domain vocabularies separately, with their definitions. |
| schema | Display supported fields, definitions, required/optional status, permitted values, constraints and a compliant YAML example. |
| validate-source | Check source metadata structural compliance without modifying files. |
| validate-document | Check source compliance and verify generated Markdown matches the source, without modifying files. |
| generate-document | Validate applicable sources and generate corresponding Markdown documents. |

Keep inventory concise; the generated specifications already provide detailed active coverage. Inventory must account for retired IDs not visible in Markdown. The script reports the next identifier rather than assigning it.

`inventory`, `validate-source`, `validate-document` and `generate-document` require an explicit `--suite {all,unit,integration,e2e,manual}` argument. There is no default; missing selection produces a concise error. The script discovers all applicable source files in the selected suite; individual-file input is not supported. Explicit `all` processes all suites. During the unit pilot select `unit` for suite-scoped operations; the other suites may still lack migrated metadata. Do not treat that temporary migration state as acceptance of missing specifications. Functional subdivision within suites is deferred. `categories` and `schema` expose global rules. Follow existing invocation conventions: run from the repository root with the local `.venv/bin/python` interpreter in the project environment; locate repository paths relative to the script as existing scripts do. The LLM must also be able to execute it in its Linux environment. All commands produce concise, structured plain text; no JSON output mode.

### 5.1 Validation and error handling

Enforce programmatically what can be validated deterministically:

- Missing/malformed YAML or required metadata, unexpected fields, data types and structure.
- Approved component/domain values and explicit mapping structure; identifier syntax, namespace, uniqueness and retirement rules.
- Correspondence between documented active variants and executable variants; retired variants must not execute as active variants.
- Coverage of applicable test sources (missing specifications must be reported).
- For document validation, synchronization between source metadata and generated output.

Formatting style (field order, indentation conventions, quoting and list representation beyond YAML validity) is audited by the LLM, not the script. Semantic correctness is also an LLM audit responsibility.

Scan all applicable sources and report all independently detectable errors in one run, with filename, line number and clear explanation. Isolate malformed metadata so subsequent specifications can still be processed. If Python parsing fails, report it, skip that file and continue with remaining files; avoid misleading secondary errors based on incomplete extraction. Any incomplete or failed applicable validation prevents generation; leave existing generated documents unchanged. Return a non-zero exit code on failure. Never automatically fix source specifications.

### 5.2 Generation

Generate deterministic Markdown; do not rewrite unchanged documents. Do not include generation timestamps that cause unnecessary Git differences. For `--suite all`, validate all selected sources before writing any generated document. Each document must include its governance-compliant Document Scope (Audience, Purpose, Inclusions, Exclusions) and a notice that it is generated from source specifications, must not be edited directly, and is regenerated after modifying the source. This is an instruction, not a filesystem restriction.

Four separate documents, no central index. Separate test types because integration and end-to-end scope can span multiple components and domains. Display explicit component-to-domain relationships without duplicating test cases. Use stable ordering by permanent ID as the proposed engineering layout; review presentation during the unit pilot. Exclude retired specifications from all generated documents.

## 6. Wiki organization (approved scope expansion)

Include the entire wiki restructuring within TEST-03. The following tree shows the intended final state, not the intermediate unit-pilot state:

```text
arkkan.wiki/
├── specifications/
│   ├── FUNCTIONAL_REQ.md
│   ├── TECHNICAL_REQ.md
│   └── BACKLOG.md
├── governance/
│   ├── CODING_CONVENTIONS.md
│   ├── DOCUMENT_GOVERNANCE.md
│   └── DOCUMENT_REGISTRY.md
├── tests/
│   ├── TEST_STRATEGY.md
│   ├── TEST_SPECIFICATION_UNIT.md
│   ├── TEST_SPECIFICATION_INTEGRATION.md
│   ├── TEST_SPECIFICATION_E2E.md
│   ├── TEST_SPECIFICATION_MANUAL.md
│   └── TEST_EXECUTION_PHASE1.md (proposed filename; final consolidated report)
└── environment/
    └── DEVELOPMENT.md
```

Update affected links, paths, AGENTS.md, document registry, scripts and governance references. Keep generic DOCUMENT_GOVERNANCE.md generic. Each generated document needs its own scope; registry must identify the documents and their scope locations. TEST_STRATEGY.md is the authoritative home for the authoring prompt, classification governance, semantic authoring and audit rules, YAML formatting conventions, generation/validation workflow and audit obligations. Reference the script for authoritative metadata, identifier and classification rules; the `schema` command provides a compliant YAML example. Avoid duplicating machine-readable rules. Do not create a separate permanent authoring prompt or category register.

Replace the former TEST_SPECIFICATION.md with the four generated documents when migration is complete and coverage preservation has been verified. No central index. Do not carry forward legacy IDs, mappings or compatibility records. The new final Phase 1 execution report replaces the five existing stage execution reports only after successful full regression, audit and owner acceptance. Historical reports are not rewritten; their previous versions remain in Git history, subject to verification of the repository baseline before deletion. The later owner decisions (Questions 35–38) supersede the backlog’s original requirement to preserve active traceability to legacy IDs. Update the affected backlog, registry and references during authorized implementation. Preserve any still-applicable unique information required by approved document scopes; do not retain obsolete information merely for historical continuity.

## 7. Approved development workflow

1. Obtain the current schema and categories from the script, then develop and modify test code and specifications through their normal iteration cycle.
2. Use inventory as needed to determine identifier allocation.
3. Use validate-source as needed during development; correct source issues.
4. Once the test source stabilizes, run generate-document for the relevant test type(s).
5. Run validate-document to verify synchronization.

Do not regenerate documentation throughout test-source churn. Do not automatically invoke document generation or validation during pytest execution or introduce extra acceptance gates merely by assumption. This does not prohibit an implementation mechanism for displaying permanent IDs in pytest results. Existing mandatory testing and audit requirements continue to apply.

## 8. Approved first full-cycle pilot (unit tests)

1. Obtain implementation authorization before modifying repository files. Finalize the concrete metadata contract using the approved classification model.
2. Update TEST_STRATEGY.md with approved instructions and conventions.
3. Implement and test the generator.
4. Migrate unit test specifications, including permanent IDs and explicit variant mappings, while preserving actual test behavior. Include the generator’s own applicable tests in the new specification; distinguish them from migrated tests for regression comparison.
5. Exercise all six script commands in the applicable scope.
6. Execute the unit tests to verify migration has not altered behavior.
7. Generate and validate TEST_SPECIFICATION_UNIT.md.
8. Perform both mandatory audit passes, rerun affected checks and regenerate/revalidate if corrections affect the specification. Present the final generated document and evidence for owner review and acceptance.

Do not migrate integration, end-to-end or manual test specifications until the owner accepts the unit pilot. Correct deficiencies before extending the workflow. The proposed engineering sequence places wiki relocation before unit migration and document generation (Section 9); preserve valid document references throughout.

### 8.1 Final migration and Phase 1 acceptance

After pilot acceptance and applicable authorization, migrate remaining test types, complete four-document generation/validation and wiki restructuring, and execute all automated test suites. Preserve the existing scenarios, assertions and coverage; identifier and metadata changes must not alter tested behavior. Investigate any differences before acceptance. Do not silently repair unrelated test or product defects as part of migration; report material findings for scope decisions.

Use the existing Phase 1 execution documents as the pre-migration baseline. No additional pre-migration test run is required. The Stage 5 execution record reports 1,327 passed in the final staging full regression (152.83 seconds); this is historical evidence, not a newly verified run. Reconcile the migrated existing tests against that recorded baseline; distinguish additional tests of the new generator from migrated tests so the new tooling does not obscure the comparison. Do not require identical elapsed times. Verify actual results, test isolation, independent setup/teardown, staging safety, coverage completeness and documentation scope compliance. Do not execute destructive tests outside the approved staging environment.

Generate one final Phase 1 execution report with the new identifiers and actual execution evidence, using the existing reporting conventions where applicable. Do not report manual tests as executed unless actual execution evidence supports that claim. Follow existing testing and document governance, including scope, audit and reporting obligations. The proposed filename TEST_EXECUTION_PHASE1.md is an engineering proposal, not a separately approved naming requirement. Apply document governance approval requirements to the new report and generated specifications, including their scopes and registry entries. The five old stage reports are removed only after the replacement report has been generated, audited and accepted; verify Git preservation before removing them. Verify the disposition of still-applicable manual test evidence and unique information under the governance content-relocation rules before deletion. No legacy identifier mapping or compatibility record is required. Update all affected references and the registry.

Perform mandatory audits, report actual execution evidence and outstanding issues, and establish only authorized Git checkpoints. Do not advance to Phase 2 without owner approval.

## 9. Readiness and remaining work

### Proposed implementation plan

The following sequence is an engineering plan, not authorization to modify the repository. It applies the approved unit-first pilot and existing governance.

| Step | Work | Verification / deliverable |
|---|---|---|
| 1. Establish baseline | Inspect checkout status, relevant requirements, test sources and parameter patterns, existing tooling and dependencies. Confirm staging safeguards and archived execution evidence. | Identify actual baseline and environmental limitations; preserve existing changes. No redundant pre-migration regression run. |
| 2. Establish contract | Define concrete YAML fields, retirement markers, explicit variant mappings and pytest ID visibility; encode the approved component/domain vocabularies. Prepare affected strategy and registry changes; update TEST_STRATEGY.md before authoring migrated specifications. | Contract satisfies Section 2; schema and categories discovery provide sufficient authoring guidance. |
| 3. Build and test utility | Implement six commands, static extraction, validation, inventory and deterministic rendering. Add focused automated tests covering valid/invalid metadata, error isolation, mapping, retired IDs and selected suites. | Run utility tests on available supported environments; report platform limitations. Verify no source changes or document writes on validation failure. |
| 4. Reorganize wiki | Apply approved directories and update affected references, scripts and registry. Retain existing combined specification and historical reports until replacement conditions are met. | No broken references; governance scopes preserved. |
| 5. Complete unit pilot | Migrate existing unit specifications and executable IDs, including newly added utility tests. Verify meaning against assertions. Exercise discovery, inventory, source validation, unit execution, generation and document validation. | Generate the complete unit document; reconcile existing unit results against historical evidence, separately identify new tests, complete both audits and present the result for owner acceptance. |
| 6. Complete migration (after pilot acceptance and applicable authorization) | Migrate integration, end-to-end and manual tests; generate and validate the corresponding documents; reconcile references and remove superseded combined specification after coverage verification. | All four generated documents complete and compliant; retired IDs excluded from documents but reserved in source. |
| 7. Final Phase 1 verification | Execute all automated suites using approved staging safeguards, reconcile migrated results to the recorded 1,327-pass baseline and identify new utility tests separately. Generate consolidated execution report; conduct both audits and rerun affected checks. | Actual execution evidence, no unexplained differences, report ready for acceptance. |
| 8. Close work package | After report acceptance, remove superseded stage reports subject to governance and Git preservation; verify final documentation and repository integrity; create only authorized checkpoint. | Final evidence and outstanding limitations reported. No Phase 2 advancement. |

The proposed timing of wiki relocation is an engineering choice to avoid generating documents in obsolete locations; verify dependencies before changes. No implementation or pilot execution has occurred as part of this specification update.

**Clarification is complete.** The owner directed that further questions be limited to material issues necessary for development. Questions 1–38 are resolved; Question 39 is withdrawn. Functional requirements are sufficient for implementation planning. No implementation authorization has been granted.

### 9.1 Outstanding approval gates

- Classification approval is complete; only new vocabulary values require further approval.
- Obtain implementation authorization for the agreed work package and unit pilot.
- Obtain owner acceptance of the complete unit pilot before migrating the remaining test types.
- Obtain acceptance of the final consolidated Phase 1 report before removing the five existing stage reports. Observe existing checkpoint and stage authorization rules.

### 9.2 Engineering work, not additional clarification questions

- Define the concrete YAML schema, meaningful field criteria, optional fields, retirement markers and shared versus variant-specific content; expose the contract through the script. Define formatting conventions and representative examples in the appropriate authoritative locations.
- Inspect actual parametrization patterns and implement reliable static extraction and variant mapping. Verify runtime ID visibility and correspondence with specifications; reject unsupported representations rather than guessing. Define ID exhaustion behavior without changing the approved format.
- Select the script filename, manual YAML filename, inventory case-ID argument syntax, output presentation and deterministic Markdown layout consistent with project conventions and approved requirements. Review representative output in the unit pilot.
- Design generator tests, including negative cases, selected-suite behavior, retired IDs, error isolation, unchanged output and synchronization. Test the utility on available supported platforms and disclose any unverified platform.
- Plan wiki relocation and reference updates around the unit pilot, preserving valid references and existing specifications for suites not yet migrated. Verify the repository baseline and execution environment before modifying project files. Keep the existing reports available until their approved replacement gate is satisfied.

Investigate independently. Ask the owner only if a material requirement, authorization, or acceptance ambiguity remains after reviewing available evidence. Do not turn routine engineering choices into approval questions.

## 10. Clarification decision register

The detailed requirements above are the consolidated record. This register tracks question status and superseded proposals; it is not an implementation authorization.

| Question | Decision/status |
|---|---|
| 1 | Human primary audience; LLM uses source metadata and code. Confirmed. |
| 2 | Category, scenario, variants, inputs, expected results and module-qualified tested functions. Confirmed. |
| 3 | Separate test types; multiple categories permitted where justified. Confirmed; category-first grouping rejected. |
| 4 | Direct and explicit function coverage only. Confirmed. |
| 5 | Relevant exact input values only; omit incidental data. Approved. |
| 6 | Omit explicit requirement references due to maintenance cost. Confirmed. |
| 7 | Explicit variant intent. Approved. |
| 8 | Only case/variant-specific meaningful preconditions. Confirmed. |
| 9 | Only pass/fail conditions as expected results. Confirmed. |
| 10 | Omit separate procedure. Confirmed. |
| 11 | Controlled vocabulary; new values require owner approval. Approved; subsequently refined into two mapped dimensions. |
| 12 | Precise, concise, self-contained, evidence-based writing. Approved. |
| 13 | Four-digit type-specific case IDs. Approved. |
| 14–15 | Numbered variants, order-independent mapping and source-local retirement; retired excluded from generated documents. Confirmed through discussion. Exact representation is an engineering responsibility. |
| 16 | TEST_STRATEGY.md authoritative for prompt, metadata, identifiers and categories. Originally approved; metadata, identifier and category authority superseded by Questions 29–30. |
| 17 | YAML with AST extraction and tokenization for retired comments. Approved; earlier custom text recommendation superseded. |
| 18–19 | Four self-explanatory commands approved; extended to six by Questions 29–30. Earlier generate/check and validate/check naming superseded. Structural-only script validation; formatting audited by LLM; no write mode. |
| 20 | Concise inventory and optional case-level variant details. Explicitly approved after premature advancement was corrected. |
| 21 | Dedicated manual YAML source under tests/. Approved. |
| 22 | Four generated documents, one per test type; no index. Approved. Single-document and central-index proposals superseded. |
| 23 | Entire wiki reorganization included in TEST-03. Approved. |
| 24 | Collect errors, isolate parsing failures, fail safely and never auto-correct. Approved. |
| 25 | Selective/all generation and validation; deterministic output; no unchanged rewrites; generated notice and document scope. Approved. All-only generation rejected. |
| 26 | Generate and validate after source stabilizes, not during churn. Approved. Earlier assumed stage-specific workflow superseded. |
| 27 | Full unit-test pilot and owner acceptance before other types. Approved. Bulk-first migration superseded. |
| 28 | Inspect all test types and propose initial controlled categories for approval. Approved; initial vocabularies and mapping subsequently approved (see Section 2.3). |
| 29 | Script is sole authority for categories and definitions, exposed through `categories`; no separate YAML category file or Markdown parsing. Approved. Broader authority over test file format and rules approved. |
| 30 | `schema` command exposes current metadata contract and compliant example. Approved. |
| 31 | Original internal schema design question withdrawn as an engineering responsibility. Replacement: mandatory `--suite {all,unit,integration,e2e,manual}` for four suite-scoped commands, no default, explicit all, no individual-file input. Approved. Future functional groups deferred. |
| 32 | Follow existing script invocation conventions. Resolved. |
| 33 | Concise structured plain-text output; no JSON mode. Approved. |
| 34 | Permanent test case IDs visible in pytest results for all automated tests, including non-parametrized cases. Approved. |
| 35 | No legacy ID mappings or compatibility records. After migration run all suites and generate a final Phase 1 execution report. Owner direction supersedes historical mapping proposal. |
| 36 | Replace five Phase 1 stage reports with one final Phase 1 report after successful migration, testing, audit and acceptance. Preserve prior versions through Git. Approved. |
| 37 | Reproduce existing results; preserve scenarios, assertions and coverage. Confirmed. |
| 38 | Use existing test execution documents as baseline; no additional pre-migration run required. Confirmed. |
| 39 | Proposed report filename and reporting-format confirmation withdrawn; routine engineering detail, not a new approval requirement. Clarification closed. |

Additional cross-platform decision (between Questions 30–31): macOS and Linux support, including the LLM environment and compatible newer Python versions.

Additional pre-clarification decisions: no legacy ID fields; no filler; justify every data item; define field-specific content criteria; explicit variant mapping independent of ordering; document mandatory LLM rules in TEST_STRATEGY.md.

Additional classification decisions after Question 39: single-dimensional categories rejected; Software Component and Functional Domain vocabularies approved; Web UI deferred; independent lists superseded by explicit component-to-domain mapping; `categories` remains the discovery command. No implementation authorization was granted by these design approvals.

## 11. Source and status notes

Basis: current conversation through approval of the component-to-domain classification mapping and subsequent audit request; supplied general developer prompt, architecture principles and both clarification processes; archived arkkan BACKLOG.md, ARKKAN_HANDOVER.md, DOCUMENT_GOVERNANCE.md and DOCUMENT_REGISTRY.md. This temporary record documents design, not implementation evidence. The handover reports Phase 1 accepted; final Git checkpoint remains unverified and REL-005/006 remain outstanding, separate from TEST-03 unless explicitly brought into scope. No project files have been modified by creating or auditing this record.
