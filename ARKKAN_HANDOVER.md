# arkkan Development Handover

## Document Scope

**Audience:** LLM agents continuing an unfinished assignment.

**Purpose:** Enable continuity between LLM sessions without losing relevant context.

**Inclusions:** Current assignment, completed work, work in progress, outstanding activities, unresolved decisions, relevant references, recommended next steps and continuation instructions.

**Exclusions:** New requirements, governance rules, duplicated specifications and implementation authorization.

**Date:** 2026-12-03

## Part I. Mandate and assignment

### 1. Architectural mandate

Act as an objective enterprise SaaS architect with ownership of the transition: balance outcomes, cost, time to market, integration risk, maintainability and future evolution. Challenge disproportionate complexity. The owner and AI form the development team; the owner knows Erlang better than Python, but Python was selected for predictable integration and AI-assisted engineering. Do not revisit that choice without material evidence.

### 2. Required reading and document authority

Read the original developer prompt, architecture principles v1.1, clarification process and document governance process (`llm.software.developer.prompt.md`, `software.architecture.principles.md`, `llm.general.clarification.process.md`, `llm.document.governance.process.md`). Identify missing governing sources; do not reconstruct them.

Read [AGENTS.md](AGENTS.md), [document registry](arkkan.wiki/DOCUMENT_REGISTRY.md), [vision and roadmap](arkkan.wiki/ARKKAN_VISION_AND_ROADMAP.md) v0.2, [functional requirements](arkkan.wiki/FUNCTIONAL_REQ.md), [technical requirements](arkkan.wiki/TECHNICAL_REQ.md), [backlog](arkkan.wiki/BACKLOG.md), [README](README.md), [test strategy](arkkan.wiki/TEST_STRATEGY.md) and [test specification](arkkan.wiki/TEST_SPECIFICATION.md). Inspect relevant source, tools, tests, development guide and execution reports as needed.

| Source | Authority |
|---|---|
| Owner and governing documents | Authorization, working practices and document scopes. |
| Vision and roadmap | Strategic direction, distinguishing commitments from hypotheses and exploration. |
| Existing requirements | Approved baseline until revisions are approved. |
| Section 9 decision register | Agreed transition direction; temporary until reconciled into authoritative documents and verified. Escalate material conflicts. |
| Source, tests and reports | Implementation and validation evidence, not authority to change requirements. |
| Backlogs | Deferred work and risks, not implementation authorization. |
| Git | Authoritative repository history. |

### 3. Assignment, plan and completion criteria

Own the transition from accepted Phase 1 to the personal-product direction. This assignment is documentation and planning, not software implementation or six releases.

1. Consolidate decisions and reconcile supersession, conflicts and open matters. Working register complete (section 9).
2. Update functional requirements; preserve unaffected business rules and scope.
3. Update technical requirements: architecture, schema, interfaces, configuration, security, contracts, phase roadmap and acceptance criteria. Preserve unaffected constraints.
4. Reassess the general backlog (retain/revise/retire/incorporate into current scope/transfer to security backlog) and all tools (retain/adapt/retire/add). Record item-level rationale and planning impact. Obtain approval for new priorities/phases.
5. Establish separate security backlog; record deferred risks and capabilities, prioritized by risk and deployment scope with owner approval. Agree filename/scope/registration under document governance.
6. Audit cross-document consistency, including vision, requirements, backlogs, tool dispositions, test strategy, references and REL-005/006 (section 10). Verify installation and registration of the vision using the prepared registry.

**Completion:** Applicable decisions traced to authoritative documents; unaffected policies preserved; item-level backlog/tool dispositions recorded; phases, contracts, configuration, tests and acceptance criteria aligned; relocation issues resolved or explicitly disclosed and agreed; both reviews and corrective verification complete. Obtain owner approval of revised requirements before implementing software.

### 4. Working practices and authorization boundaries

- Resolve one material concern at a time: issue, implication, recommendation, focused question, owner decision, record. Do not dump internal assessments, seek duplicate approvals or prematurely design deferred features.
- Verify current revisions, working trees and owner edits. Use Git for history; no historical ZIP retention. Fresh source transfer only if needed for access.
- Deliver complete replacement files at original paths; respect document scopes. Update affected README, developer guidance, tests and registry at the authorized step; preserve historical evidence.
- Mandatory two-pass review of each deliverable: coverage/correctness/compliance, then quality/consistency/usability. Correct and verify against sources. For implementation, follow approved stage gates, actual execution evidence, staging isolation and Git checkpoints.
- No credential disclosure, unreviewed tooling or commit/push without approval. No reopening Phase 1 or duplicate Stage 6 tests.

## Part II. Project context

### 5. Phase 1 accomplishments and acceptance

Phase 1 delivered a versioned resource repository with PostgreSQL lifecycle enforcement, Python API, CLI and isolated environments. Accepted by the owner on 2026-12-01, including Stage 6 using existing evidence. Detailed evidence remains in execution reports.

| Stage | Delivered capability | Acceptance and evidence |
|---|---|---|
| 1 Project Foundation | Pinned Python dependencies, installable package, bootstrap and automated test foundation; clean virtual environment and dependency checks. | Accepted as recorded in Phase 1 closure; [Stage 1 report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE1.md) preserves earlier checkpoint verification limitations. |
| 2 Database Foundation | Docker PostgreSQL environments, provisioning/check utility, independent persistent storage and environment identity, guarded staging, schema/roles/constraints/seeds and ordered initialization with dry run, idempotency and rollback. Manual same-cluster backup/restore drill. | Accepted 2026-11-24 per historical documentation; [Stage 2 report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE2.md), including drill limitations. |
| 3 PostgreSQL API | Shared response/validation helpers, resource/type create/update, reads and retrieval selection, lifecycle/deletion/bulk operations, runtime grants and private tables/helpers. | Explicitly accepted 2026-11-25; [Stage 3 report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE3.md). |
| 4 Python API | Public wrappers with bound SQL parameters, runtime configuration, per-call connection and transaction, response validation and safe errors; business policies remain in SQL. | Accepted 2026-12-01 following cumulative regression and CLI validation; [Stage 4 report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE4.md). |
| 5 CLI | Installable CLI, help/output/errors, read/write/lifecycle operations, file/stdin content, real role and password-file workflows; recovery added profiles, offline help, concise errors and type listing. | Accepted 2026-12-01; [Stage 5 report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE5.md), especially section 11. |
| 6 End-to-End Validation | Fresh initialization, successful and failed workflows, cumulative regression, manual cross-instance verification and documentation evidence reused. | Accepted 2026-12-01; Stage 5 report section 12. No separate Stage 6 execution claimed. |

The latest accepted implementation includes 39 ordered migrations and 17 database operation mappings (migrations 038–039 added type listing and grants). Tested implementation baseline: `8bfe00e2c21e3762759d8bf5103a0da83f4b8fb3`, identified by the owner in development and selected for detached staging. Staging HEAD was not separately printed after checkout; verify if relying on this historical revision. Do not confuse it with the later documentation commit.

| Latest regression, 2026-12-01 | Result |
|---|---|
| Unit | 1,236 passed |
| Integration | 85 passed |
| E2E | 6 passed |
| Full regression | 1,327 passed in 152.83 seconds |
| Manual profile targeting | Passed; staging-only temporary type absent from development, cleanup verified, active `stage_admin` preserved. Both CLI installations successfully listed the seven seeded types; the staging marker was removed and the seven original types remained. |
| Fixture isolation | Function-scoped setup/teardown and staging guards confirmed by owner-supplied output and targeted S5-025 rerun. |

Owner-supplied evidence only; no independent rerun. Earlier slower timings remain unexplained. Stage 4 revision and transient port-conflict limitations are documented in its report.

**Test-policy correction:** No production baseline; defer formal release-to-release upgrade testing. Preserve clean initialization, idempotency, data/configuration preservation and function contracts. S3-007 repurposed, S3-019 retired; final regression passed after test/specification corrections without product code changes.

**Documentation baseline:** 17 registered Markdown documents reconciled, including renamed TEST_STRATEGY.md and authorized staging-marker verification instructions. Historical test specification: 236 automated functions plus one manual case, not proof of exhaustive coverage. Documentation closeout changed no executable tests, SQL or application code. Prepared registry adds vision as entry 18. Outstanding follow-up: section 10.

### 6. Development and operational environment

| Setting | Development | Staging |
|---|---|---|
| Checkout | `~/development/develop/arkkan` | `~/development/stage/arkkan` |
| Container | `arkkan-db-dev` | `arkkan-db-test` |
| Database | `arkkan_dev` | `arkkan_test` |
| Host/port | `localhost:5441` | `localhost:5442` |
| Environment identity | `development` | `staging` |
| Phase 1 CLI profile | `dev_admin` | `stage_admin` |

Historical environment: macOS, Python 3.12.10, pytest 9.1.1, Psycopg 3.3.9, PostgreSQL 18.7-bookworm; independent editable `.venv`, ignored `.env`, external storage. Separate pipx CLI `/usr/local/bin/arkkan` installed from development. Last verification: `stage_admin` active, `dev_admin` default. Test cleanup removes application objects; reinitialize verified staging before manual use if needed.

Use [Development Guide Quick Reference](arkkan.wiki/DEVELOPMENT.md#quick-reference). Test with checkout-local interpreter/executable, verified staging and pinned committed revision. Never run concurrent database suites or automated database tests on development/production.

### 7. Strategic direction

**Arkkan exists to help users derive the greatest value from whichever LLM best serves their needs.** Vision v0.2 establishes open-source/model independence, standalone enterprise value and community/private partnerships. REST and qualified identity prepare for portability and organizational use; deliver personal product first. Recipes, programmable governance, performance histories, engineering feedback and cross-model intelligence are future directions, not current requirements. See vision for competitive rationale, maturity/recipe/product roadmaps and open evidence/commercial questions.

### 8. Architectural transition and product roadmap

The existing product is a direct PostgreSQL/Python/CLI architecture; the target adds hierarchy and an HTTP application while preserving SQL policy enforcement. This comparison identifies the work to reconcile, not approved detailed design or a code audit.

| Area | Accepted Phase 1 baseline | Agreed direction |
|---|---|---|
| Identity | Globally unique resource slug; three resource tables | Five-component qualified identity, namespace/domain/collection hierarchy; preserve internal UUIDs |
| Access | Direct SQL functions and Python wrappers, CLI uses database profiles | REST-enabled CLI, shared deployable web application; privileged tools retain appropriate database access |
| Security | Database function-only runtime grants | Preserve DB boundary; local HTTP protection now, managed identity/group access later |
| Operations | Native application plus Docker PostgreSQL; provisioning, initialization, staging tooling | Preserve safeguards, assess tool adaptations, package application and database in Phase 4 |
| Observability | Existing diagnostics; planned audit under old roadmap | Basic content retrieval tracking and operational logs first; advanced audit/reporting deferred |
| Portability | Resource lifecycle operations | Basic resource/collection import/export in Phase 3; recipes and community later |

```
CLI / external software ---- REST API ------+
Browser -------------------- web UI --------+--> shared Python application services
                                                  | Psycopg
                                                  v
                                       PostgreSQL functions (policy boundary)
                                                  |
                                     resource tables / retrieval tracking
```

Use Python/FastAPI in one UI/REST deployment. Uvicorn contemplated; supporting libraries and UI choices open. Modular monolith/shared services without HTTP self-calls are recommendations, not approved contracts. Retain Psycopg, no ORM, pinned dependencies, immutable releases, external durable storage and isolation. Assess existing Python code for reuse; privileged tools may retain direct database connections.

Personal HTTP access is local-only, without login/IdP; preserve least privilege, validate inputs, protect against unwanted host/origin requests and protect secrets. Package app and PostgreSQL in Phase 4; publish app port on host loopback only, with separate container listening/network configuration. No Redis, broker, distributed execution or separate frontend infrastructure required.

#### Near-term phase direction

Retained here for engineering continuity; see the companion vision v0.2, section 7, for the broader execution maturity, recipe development and product evolution roadmaps. The table below is the agreed near-term product direction, not authorization to implement revised requirements.

| Phase | Scope | Completion intent |
|---|---|---|
| 1 | Existing local prototype: PostgreSQL, SQL functions, Python wrappers, CLI, testing and isolated environments | Preserve existing engineering baseline; earlier acceptance documented historically. |
| 2 | Resource hierarchy, qualified identifiers, PostgreSQL API changes, FastAPI application, REST contracts, CLI transition, retrieval tracking, operational logging and local security baseline | Fully working REST-enabled CLI with revised model; regressions pass and baseline local security validated. |
| 3 | Basic resource/collection export/import and web administration UI | Usable local management and portability without enterprise scope. |
| 4 | Docker packaging, installation, startup, upgrade and manual recovery procedures | Distributable personal deployment; verified persistence, restart and backup/restore. |

Proposed Phase 2 gates: requirements/contracts; schema/SQL API with integration tests; first end-to-end HTTP retrieval; full REST/CLI operations; retrieval tracking; regression/security/documentation validation. One delivery phase avoids transitional contracts. Early container smoke test recommended; stage details and acceptance criteria require approval. Future sequencing remains open (vision sections 3–8).

### 9. Consolidated decision register

Active decisions grouped by subject with original IDs for traceability. Superseded formulations are inactive; an ID alone does not establish approval.

#### 9.1 Resource model and lifecycle

| Original IDs | Active decision |
|---|---|
| AD-001–005, AD-009–014 | Cross-context/domain discovery and retrieval are supported subject to authorization when implemented. Confidential resources require future restricted access. Domain is a flat knowledge classification; collections organize resources and are future access boundaries. Each collection belongs to one domain; each domain belongs to one namespace; each resource belongs to one collection. Security policies apply to collections, not domains or individual resources. |
| AD-015, AD-068–069, AD-073–081, AD-086 | Preserve immutable internal resource UUIDs. Top entity is **Namespace**, not Organization or tenant. Qualified identity is `namespace/domain/collection/type/slug`. Namespace unique per instance; domain slug unique within namespace; collection slug unique within domain; type slug globally unique per instance; resource slug unique within collection and type; version label unique per resource. Enforce with hierarchical relational constraints, not redundant full-path storage. Type participates in identifier but is not a child entity of collection; globally managed types are shared. |
| AD-073–075, AD-078 | Existing seven protected system types remain (`constraints`, `process`, `rubric`, `role`, `task`, `templates`, `extensions`). User-defined types cannot be deleted while referenced. Type identifiers immutable; retain existing description editing and resource type immutability. |
| AD-018–019, AD-085, AD-100–102, AD-104 | Installation creates protected `default/default/default` hierarchy. Every new namespace automatically gets a protected `default` domain and every new domain a protected `default` collection. Defaults cannot be independently deleted; explicit eligible parent deletion may remove only its empty automatically created default children. Installation default namespace and its default domain/collection are permanently protected. Reserved slug `default` applies only to namespace/domain/collection and is forbidden for type or resource slug. |
| AD-093–096 | No cascading deletion of user content or arbitrary children. Delete hierarchy entities only when empty, with the narrow explicit default-child exception above. Namespace, domain and collection slugs are immutable; the resource’s collection membership and all components of its qualified identity are immutable. Do not infer separate hierarchy-parent reassignment operations from this decision. No resource move, rename, alias or redirect operation; create a copy and retire original under normal lifecycle rules. Preserve existing resource/version immutability, default selection and transaction policies. |
| AD-103 | Use conventional slug syntax; exact grammar to be specified consistently, including periods for publisher prefix, reserved names, delimiters and explicit rejection rather than silent normalization. Version identifiers remain opaque under existing rules, not subject to slug grammar by default. |
| AD-046–047 | Future system administrators manage domains and collections; resource managers use existing authorized collections. Personal deployment uses a single local administrative context. Namespace administration is a proposed extension of the agreed administrator-owned domain/collection model, not a separately approved authorization contract. |

Example: `telecom/ip/troubleshooting/process/diagnosis` and `telecom/optical/troubleshooting/process/diagnosis` are both valid. Within the same collection `process/diagnosis` and `rubric/diagnosis` are distinct. Suggested constraints: namespaces(slug), domains(namespace_id,slug), collections(domain_id,slug), types(slug), resources(collection_id,type_id,slug), versions(resource_id,version label). Keep UUIDs independent of location; exact physical schema is detailed design.

#### 9.2 Application, interfaces and configuration

| Original IDs | Active decision |
|---|---|
| AD-036–038, AD-040–044 | One deployable application for UI and REST; Python + FastAPI. PostgreSQL functions remain authoritative for resource rules and integrity; ordinary runtime roles cannot bypass them with direct table operations. Reuse existing Python code where appropriate; operational CLI transitions to REST. Prioritize predictable integration and AI-assisted development over native distribution. |
| AD-087–089 | Local CLI profile holds preferred namespace/domain/collection and server connection settings. Client expands shortened identifiers with configured defaults, without ambiguous search; resource-specific REST calls use fully qualified identifiers. Do not infer a detailed shorthand grammar or precedence among partially supplied components until specified. Preserve existing explicit > active > default profile resolution, TOML configuration/state separation and safe failure behavior unless a revised contract explicitly changes it. |
| AD-113–114 | Reuse `.env` configuration mechanism for deployment/server settings; maintain a dedicated authoritative Configuration Management section in technical requirements covering all mechanisms, purpose, consumers, locations, parameters, defaults, precedence, validation, secrets and persistence. Compose explicitly passes required environment variables to containers. CLI TOML remains separate. |
| AD-115–117 | Version REST API `/api/v1/`. Extend existing PostgreSQL structured JSON response with stable transport-independent error codes; SQL does not select HTTP status. REST owns HTTP mapping, CLI owns terminal output and exit codes. Exact endpoints, HTTP error codes and serialization contracts require design. |

#### 9.3 Security and future organizational access

| Original IDs | Active decision |
|---|---|
| AD-020–027 | Future permissions granted exclusively to groups; users may join multiple groups. Predefined collection roles Consumer, Manager, Administrator, plus separate system administrator. Effective grants additive; deny by default, no explicit deny. Custom roles deferred. |
| AD-029–034 | Do not build proprietary identity management. Personal mode lightweight with no identity server. Managed team mode uses external identity provider via OIDC/OAuth 2.0, Arkkan retains business authorization. Keycloak is a candidate, not selected dependency. Human and machine authentication mechanisms to be specified later. |
| AD-048–049, AD-091–092 | Personal deployment first. Defer application identity management and multi-user authorization, not baseline security. Local-only exposure, existing restricted database permissions, browser-origin/request protections and secret management. Maintain separate security backlog. |

#### 9.4 Retrieval, operational visibility and recipes

| Original IDs | Active decision |
|---|---|
| AD-006–008 | Individual resource requests and recipe-based consumption are distinct. Future authorization applies to every required resource; preserve the agreed failure intent that an unauthorized required resource invalidates the complete recipe retrieval, rather than silently omitting it. How to realize this with agent-driven individual pulls is unresolved; no server-side atomic batch retrieval or dependency resolution is implied. Recipe implementation deferred. |
| AD-125 | Arkkan manages and provides resources and recipes. A recipe defines at minimum which resources to retrieve and in what sequence; the consuming LLM or agent interprets it, initiates the pulls and executes the instructions. Whether recipes evolve to govern application timing, conditional retrieval or execution flow remains open. Arkkan is not the execution engine; no recipe implementation in the immediate scope. See the companion vision v0.2. |
| AD-039, AD-050–051, AD-053–056, AD-108–110 | Initial release tracks content retrieval, not administrative auditing or dashboards. Existing read-log intent includes pass/fail attempts; precise field contract remains open under AD-052. Store structured records in PostgreSQL with resource/version and source IP. Tracking failure must not block successful retrieval; report failure operationally. Historical records survive deletion of source resource/version. Retain usage records indefinitely initially; configurable retention deferred. Future optional, independently deployed Metabase reporting. |
| AD-111–112 | Basic structured operational logging using Python standard logging, timestamps/severity/request correlation/actionable errors; no secrets or prompt content. Write stdout/stderr, delegate log management to Docker including rotation, retention and future syslog forwarding. |

#### 9.5 Portability and community

| Original IDs | Active decision |
|---|---|
| AD-057–066 | Community creates adoption pull. Access and contributions without installation; public resources only initially; future private hosting deferred. Direct REST retrieval eventually, best effort/no SLA. Common core/codebase, community-specific modules. |
| AD-067, AD-097–099, AD-105–107 | Include basic individual-resource and collection export/import in personal delivery; no synchronization. Cloning uses export/import to a different destination, new UUIDs, original unchanged. Reject existing destination resource identifier conflicts; no merging/overwrite. Explicit confirmation of destination namespace. Destination namespace/domain/collection/type must already exist; no implicit creation. Imported versions start disabled regardless of original state, explicit activation required. Dedicated clone command optional later. |
| AD-070–071, AD-079–084, AD-095–096 | Namespaces locally unique, no publisher registration required. Future community publishing uses registered publisher prefix as part of a single namespace slug (e.g. `brightmoor.consulting`), preserving five path components. Imported public names can preserve publisher association; independent copies may break update relationship. No in-place reassignment (superseded by clone/retire). Publisher/provenance metadata, verification and update mechanisms deferred. Namespace string alone is not proof of origin. Future update operations are not an exception to current conflict-rejecting import; they will require a separately approved contract. |

#### 9.6 Engineering and delivery governance

| Original IDs | Active decision |
|---|---|
| AD-045, AD-118 | Personal product first; combine hierarchy, REST and CLI into one functional delivery phase with component and end-to-end gates. Revised phases in section 8. |
| AD-090 | No existing user resource data migration required; preserve environment and staging safeguards. |
| AD-119 | Document and test manual backup and restoration with standard PostgreSQL utilities in Phase 4; no custom backup software, automated scheduling, replication or failover now. Existing local-development backup requirement remains unless explicitly revised. |
| AD-120 | Existing test framework remains. Per test: aligned + implementation compatible = retain; aligned + incompatible = update; function no longer aligned = drop; new functionality = add. Trace to revised requirements; never drop simply because a test fails. |
| AD-121–124 | Update existing requirements, preserve unaffected content; update roadmap, reassess general backlog, establish separate security backlog, assess all project tools. No implementation until revised requirements approved. |
| Unnumbered final agreement | Decision register is temporary working material, not a permanent competing authority. Once reconciled and verified, approved requirements/backlogs/roadmap are authoritative. |

#### Supersession / unresolved references

- AD-010 originally proposed hierarchical contexts; final decision flat domains. AD-011 single context proposal replaced by Domain model. AD-016 and AD-017 collection-scoped slugs and three-component identity replaced by AD-076–081 five-component identity; AD-076's original Organization term replaced by Namespace. AD-068 Organization hierarchy replaced by Namespace. AD-071 in-place namespace reassignment superseded by AD-095–097 clone/retire. AD-102 temporarily withdrawn then explicitly reinstated; no broad cascading deletion. AD-104 initially ambiguous, corrected to reserve `default` only for namespace/domain/collection.
- AD-028 shared group authorization model for human and service identities remained unresolved; owner stopped excessive detail. AD-035 tenancy model deferral was proposed, with no selection of dedicated vs shared SaaS; later personal scope confirms no implementation now. No tenant ID, tenant provisioning or deployment isolation model is committed. AD-052 exact minimum tracking record fields proposed, not approved as full contract. AD-072 historical provenance after copying was proposed then metadata deferred. Do not turn these into approved detailed requirements.
- A proposal to enforce future collection authorization inside PostgreSQL was discussed but not explicitly closed; existing database enforcement principle remains mandatory. Exact identity propagation and future authorization mechanism are deferred. Modular monolith/shared service boundaries and specific UI libraries are recommendations consistent with approved single-deployment architecture, not independent library commitments.
- Do not silently reduce agreed collection portability scope: individual-resource-first is a recommended staging approach, not removal of collection export/import.

## Part III. Continuation

### 10. Outstanding matters

#### Phase 1 follow-up and evidence limitations

Linux runtime validation remains outstanding (formerly Phase 2); reconcile placement. Stage 2 restored an empty-resource database in the same cluster, not populated data, selective recovery, roles/credentials or full-cluster recovery. Exact recovery commands and final active-environment checks not fully evidenced; consult Stage 2 report sections 5–7. Verify live documentation checkpoint/remote state and installation separately from tested revision.

Non-blocking relocation checks, previously reviewed only at summary level:

- **REL-005:** Internal API/migration details removed from `arkkan.wiki/DEVELOPMENT.md`; reconcile against technical contracts and implementation documentation.
- **REL-006:** Historical coverage/fixture descriptions removed from that guide; reconcile against test specification, strategy and execution reports.

Inspect Git history of DEVELOPMENT.md (Application Database Initialization, Automated Tests, Python API Integration Validation, CLI Development and Validation) and destinations. Recover unique material or justify retirement under governance; verify before closure. Exact original content not yet recovered. If missing from Git, disclose and seek owner direction; no historical ZIP or separate tracking document required. Other relocation destinations are in prior handover history. Do not restore historical function counts as current requirements.

#### Requirements and detailed design questions

No existing user resource data or live product; fresh schema baseline permitted, not destructive environment changes. Preserve initialization/upgrade safety. The baseline-to-target differences in section 8 are not defects. Preserve existing lifecycle transitions, atomic default replacement/force rules, opaque version labels, immutable content, exact selection/fallback policies, metadata discovery, deletion constraints, system types, SQL permissions/transactions and JSON response shape except agreed extensions. Resolve public Python package future (internal server code or REST client); no parallel direct-DB consumer boundary assumed.

Outstanding matters to resolve at their proper stage, not all now:

- Identifier grammar/length, reserved components, URI escaping, version transport; REST routes/operations/responses/error mapping, configuration validation, CLI shorthand and profile migration.
- Hierarchy fields, admin operations, atomic default creation/deletion and protected flags; adapt initialization and specify safe development/staging upgrade or reinitialization.
- Proposed tracking fields (AD-052): UTC timestamp, correlation ID, requested qualified identifier, resolved UUID, requested/selected version including fallback, observed IP, outcome; no content. Validate Docker IP attribution; IP is not identity. Specify semantics and isolate tracking failure from successful retrieval.
- Import/export format/versioning, exportable versions, metadata, collection atomicity, empty resources, validation and conflict semantics. Enforce normal SQL rules.
- Local security design: host/origin, credentials, API exposure, DB access. Security backlog candidates: managed identity, SSO/MFA, service identity, collection groups/roles, authorization, admin audit, publisher verification, abuse/rate limits, tenant isolation.
- Deferred: provenance/update protocol, recipe publication/reference translation and unauthorized dependency handling across individual pulls (AD-006–008, AD-125). No new API implied; no community SLA does not waive security/operations.
- Vision-only: external governance decisions, version-specific assessments independent of immutable versions, performance histories and AI-assisted engineering feedback. No assessment/scoring, analytical or policy engines or evidence collection implementation now; collection/validation remain open.

#### Backlog and tooling reconciliation

Baseline backlog: UX-01–05, ENV-01–02, CLI-014–016, TEST-01–03, PERF-01, REC-01 (15 IDs). Assess current repository version, not historical library copies. **TEST-03 retired:** automatic test-document generation abandoned as disproportionate complexity. BACKLOG.md, prior handover and TEST-03_TEMP_SPEC.md still schedule it before Phase 2. Record retirement, remove prerequisite, reconcile temporary specification/references under governance; do not resume design or implementation.

Observed tools: `scripts/manage_environment.py`, `scripts/init_db.py`, `scripts/stage.py`, `scripts/rebuild_staging.py`, `scripts/bootstrap.sh`, `scripts/install_arkkan.sh`. Inventory remaining test/packaging/config tooling from source. Assess purpose and implementation, including server lifecycle, profile targeting, container validation, migrations and staging safety. No dispositions approved yet. Preliminary candidates: REC-01 against manual recovery baseline; CLI-015/016 against REST profiles.

### 11. Assignment progress and immediate next activity

Step 1 working register complete; steps 2–6 outstanding. Vision v0.2, registry and replacement handover prepared; verify installation and Git status.

December 3 snapshot: `main` at `98a8b0091ff71f1c1487d09bbfecbf7d0caa012e` (Complete Phase 1 acceptance and documentation). Historical only. No comprehensive code audit, live DB tests, requirements changes or implementation during architecture exploration.

After required reading and baseline verification, begin **step 2: functional requirements reconciliation**. Compare current requirements with section 9 and applicable source; present the first material unresolved concern. Continue the approved plan, not architecture exploration. At the next transition update this handover with actual progress and outstanding work, not conversation history.
