# Arkkan Vision and Roadmap

**Version:** 0.2 | **Date:** 2026-12-03 | **Status:** Strategic working document for owner review

## Document scope

- **Audience:** Project owner, product and technology strategists, prospective contributors and partners, and architecture consultants.
- **Purpose:** Establish Arkkan's long-term direction, explain its strategic rationale and guide future investment decisions.
- **Inclusions:** Vision, standalone enterprise value, ecosystem, artefact and consumption models, programmable governance, performance intelligence, competitive positioning, strategic hypotheses, evolution roadmaps and open strategic questions.
- **Exclusions:** Detailed functional or technical requirements, implementation contracts, delivery schedules, commercial terms and approved test specifications. The functional and technical requirements govern authorized software development.

## 1. Strategic vision

**Arkkan exists to help users derive the greatest value from whichever LLM best serves their needs.**

Arkkan is envisioned as the open-source, model-independent heart of an ecosystem in which individuals, open-source communities, enterprises and private partners develop, discover, share, manage and consume reusable AI artefacts. These artefacts embody knowledge about how work should be performed, including instructions, methodologies, workflows, organizational practices and constraints.

Arkkan must also deliver meaningful value to private enterprises operating independently of the community. Community participation should amplify enterprise value, not be a prerequisite for it.

The initial software product is a versioned resource repository. The longer-term ambition extends to recipes, an ecosystem of reusable AI methodologies, and intelligence about how artefacts and AI models perform in practical use cases. The software enables this ecosystem; its value may increasingly reside in the knowledge, participation and evidence the ecosystem accumulates.

Arkkan is not intended to compete as a foundation model or an AI inference or execution engine. It complements LLMs and agents by providing independently managed knowledge that they can consume. It should remain useful as models evolve, without tying its users to a specific model provider.

## 2. Strength of strategic direction

The following distinctions govern interpretation throughout this document. A strong direction is an agreed strategic principle, not proof of market demand or authorization to implement every supporting feature.

| Status | Meaning |
|---|---|
| **Foundational** | Explicitly agreed positioning or architectural boundary. Preserve unless deliberately reconsidered. |
| **Directional** | Agreed future ambition or evolutionary direction. The scope, sequencing and means of realization remain fluid. |
| **Hypothesis** | Plausible strategic or competitive assumption requiring evidence. Do not present as an established market fact. |
| **Exploratory** | Unresolved candidate capability, business arrangement or design choice. No commitment implied. |
| **Approved product direction** | Agreed engineering roadmap for the personal deployment; detailed requirements and implementation authorization remain separate. |

| Subject | Status |
|---|---|
| Open-source positioning, model independence, artefact portability and user freedom of model choice | Foundational |
| Resources and recipes; execution remains with the consuming LLM or agent | Foundational |
| Open community and private-partnership ecosystem, including shared and proprietary artefacts | Directional |
| Standalone enterprise value, independent of community adoption | Foundational |
| API-enabled governance: external systems decide; Arkkan enforces authorized artefact lifecycle changes | Foundational strategic boundary; future capability scope remains fluid |
| Version-specific assessments and internal performance histories | Directional |
| AI-assisted analysis of version changes and performance; feedback to artefact development teams | Directional |
| Cross-model artefact evaluation and AI use-case intelligence | Directional |
| Evidence-driven, incremental investment and avoidance of premature complexity | Foundational |
| Declining dependence on generic instructions and growing relative importance of specialized knowledge | Hypothesis |
| Model-provider ecosystem lock-in as an opportunity for an independent alternative | Hypothesis; vendor independence itself is foundational |
| Single, iterative and persistent execution maturity progression | Directional, inherited from earlier exploration; not a software commitment |
| Specific recipe semantics beyond retrieval sequencing; evidence gathering; assessment and analysis methods; enterprise adoption priorities; licensing, governance and commercialization | Exploratory |
| Personal deployment first; revised Phases 2–4 | Approved product direction |

## 3. Ecosystem model

Arkkan serves as a common foundation for participation across open and private environments.

```text
 Open-source community       Enterprises and private partners
           |                              |
           +------ contribute / use ------+
                          |
                       ARKKAN
       Artefact management, discovery and distribution
                          |
                  retrieve artefacts
                          |
                    LLMs and agents
                   Workflow execution
```

Cross-model and use-case intelligence is a complementary strategic ambition that could inform contributors, enterprises and model selection. The diagram deliberately does not identify an evidence source or collection path: both remain open. The enterprise can operate its own Arkkan deployment without connecting to the community.

The community can contribute reusable artefacts, use them in real assignments, and share improvements for others' benefit. Domain experts should eventually be able to discover, use, create, edit and publish public artefacts without installing Arkkan. Public distribution is intended to generate adoption and market pull, rather than merely provide a download site.

Enterprises, consultancies and other private partners can develop and use their own methodologies, contribute artefacts where appropriate, and retain confidential or proprietary knowledge in controlled environments. Partnership terms, contribution incentives and intellectual property arrangements are not yet defined. Public sharing is not a condition of private use.

A potential ecosystem growth loop is contribution → consumption → evidence → improvement → further contribution. This is an intended dynamic, not an established network effect. Evidence gathering, consent, incentives and quality controls remain to be defined. The public community and private deployments should reuse a common product core where practical. Eventual public REST access is envisioned on a best-effort basis without an SLA commitment; private hosted resources are a separate, deferred possibility.

## 3.1 Standalone enterprise value

A private enterprise should be able to adopt and operate Arkkan without participation in the public community, access to community artefacts or access to collective intelligence. Its own proprietary knowledge and internal workflows must provide sufficient reasons for adoption. Community participation is optional and may amplify the value achieved independently.

| Enterprise value opportunity | Intended outcome |
|---|---|
| Institutional knowledge | Capture proprietary methodologies, policies, rules and expertise as reusable artefacts. |
| Operational consistency | Apply organizational standards to AI-assisted workflows. |
| Knowledge governance | Control access, ownership, versioning, approval and distribution. |
| Knowledge retention | Reduce dependence on individuals and their personal prompt libraries. |
| Model independence | Preserve investment in methodologies when changing models or providers. |
| Integration | Allow enterprise applications, agents and governance systems to use and manage artefacts through APIs. |
| Performance and engineering improvement | Build internal assessment history and use it to improve artefacts and engineering practices. |

These are intended value outcomes, not claims of demonstrated enterprise demand or features currently available. Internal assessment and analytical capabilities can deliver value even if no evidence is ever shared externally. Enterprise use cases, adoption drivers, measurable benefits, deployment needs and minimum viable enterprise capabilities remain to be validated. Do not assume every capability is necessary for the first enterprise release.

### 3.2 Programmable enterprise governance

Arkkan's APIs could provide an integration and enforcement point for an enterprise's existing governing layer. External governance systems determine what action is required and why; Arkkan validates authorization and lifecycle rules, applies permitted changes, and enforces their consequences for subsequent retrieval. Arkkan need not become a proprietary policy decision engine.

Illustrative scenarios include disabling a version following a regulatory change, enabling a version after successful evaluation, withdrawing a vulnerable recipe, or promoting an approved version to the default. The external governing layer may be automated or human-directed. These examples do not prescribe approval workflows, policy granularity, or automation mechanisms. Existing resource lifecycle rules remain authoritative; future recipe lifecycle and authorization rules must be defined separately. No API may bypass authorization, immutability or other lifecycle safeguards.

This boundary reinforces the importance of an API-first platform: enterprise systems can govern artefacts without requiring a person to operate the administration UI. The scope and sequencing of future governance interfaces remain open.

## 4. Artefacts and AI consumption

**Resource:** An independently managed, versioned, reusable instruction component. Existing resource categories include Role, Process, Constraints, Rubric, Task, Templates and Extensions. The prompt is the instruction content consumed by an LLM. Resources may express generic or specialized knowledge.

**Recipe:** A reusable artefact that defines, at a minimum, which resources an LLM or agent should retrieve and in what sequence. It can represent a methodology for accomplishing an assignment. Like a Docker image manifest in a limited conceptual sense, it identifies dependencies; unlike Docker, this analogy does not imply a container runtime, deterministic execution, or any particular dependency-resolution protocol. Whether recipes also govern when or how resources are applied, conditional retrieval, workflow control or other behaviours remains open to evolution.

**Other artefacts:** The ecosystem may eventually manage additional kinds of reusable knowledge or evidence. Their definitions and relationships are not decided. A resource specification, test evidence or model-suitability record is a candidate, not an approved new entity.

```text
 User intent and business context
                |
                v
          LLM or agent <------> ARKKAN
                |          1. Retrieve recipe
                |          2. Retrieve indicated resources
                v
      Execute assignment
      and produce outcome
```

The numbered exchanges are initiated by the consuming LLM or agent; Arkkan returns the requested recipe or resource content.

Arkkan manages and supplies artefacts. The consuming LLM or agent interprets the recipe, performs the resource pulls, and executes the assignment. Arkkan does not assemble prompts or orchestrate execution as part of the agreed near-term scope. Any future recipe-level retrieval or authorization mechanism must respect this boundary. Earlier discussions established that access restrictions must apply to each required resource and that unauthorized required resources must not be silently omitted; how this is realized with agent-driven retrieval remains a future design question. No server-side assembly or execution is implied.

Separate reusable methodology from assignment-specific context wherever practical. A generic strategy recipe might be applied to a telecom operator or a bakery with different business inputs. A specialized recipe might encode the requirements of one industry or organization. Portability is an objective, not a guarantee of identical behaviour across models. Model-specific adaptations may be necessary.

## 5. AI intelligence opportunity

Over time, Arkkan could develop a body of knowledge about artefacts, model behaviour and real-world AI use cases across providers such as OpenAI, Anthropic and Google. The intended beneficiary is the user making a choice, not a particular model provider.

Illustrative questions this intelligence could help answer:

- Which LLM is most suitable for a particular workflow or use case?
- Which artefact versions have been tested with which models and under what conditions? Where do they work well or fail?
- Can we switch models without redesigning our recipes? What adaptations are required?
- Does a newer model produce better outcomes using our existing artefacts?
- Which model provides the best balance of quality, cost and execution performance for a specific assignment?
- How does instruction design affect performance? Where do models struggle with instruction adherence, reasoning or complex workflows?
- Which AI use cases are emerging or gaining adoption, and what can be learned across industries?

The ambition is to build actionable intelligence for practitioners, enterprises and potentially model providers. It is not a commitment to collect prompts, customer outputs, telemetry or private business data. **How evidence is gathered remains open.** No collection method, scoring system, benchmarking service, data-sharing policy or monetization mechanism is selected.

A proposed evidence-quality practice is to distinguish observed usage, community feedback and controlled behavioural testing. Popularity is not proof of effectiveness. Any future evaluation should consider model and artefact versions, assignment context and test conditions before drawing conclusions. Confidential information, intellectual property and consent must be addressed before any data collection or sharing design is approved. Basic content-retrieval tracking in the near-term product is not equivalent to this strategic intelligence capability.

### 5.1 Enterprise artefact performance management

An enterprise governing or evaluation layer could record scores and assessment results against specific artefact versions through Arkkan APIs. A history of assessments would enable comparison of performance across versions, models and evaluation conditions, investigation of regressions and improvements, and evidence-informed lifecycle decisions. It could also help assess whether investments in artefact engineering deliver value.

A score should be an independent assessment record rather than a mutable attribute of an artefact version. The same version may receive multiple assessments with different models, evaluation criteria or conditions. This preserves artefact immutability while permitting performance history to accumulate. Context sufficient to interpret and compare results, including the actual artefact versions used (and relevant resource versions for a recipe), model version and evaluation conditions, should be considered in future design. The exact record schema, scoring standards, capture mechanism, provenance, access and retention policies are not defined.

Illustrative history (fictional results, not a proposed scoring standard):

| Recipe version | Model | Assessment | Change |
|---|---|---:|---|
| 1.0 | A | 72/100 | Initial release |
| 1.1 | A | 84/100 | Revised constraints |
| 1.2 | A | 79/100 | Revised process |
| 1.2 | B | 91/100 | Different model |

The history can suggest where to investigate, but does not establish that a change caused a score difference. Comparability requires appropriate evaluation criteria and conditions. Recording an assessment does not itself authorize enabling, disabling or promoting an artefact; any such action remains an authorized governance decision. No evidence collection method is selected by this concept.

### 5.2 Continuous artefact engineering improvement

An additional LLM, acting in an analytical role, could examine variations between artefact versions together with their performance assessments, model and evaluation context. It could identify recurring patterns, possible causes of regressions or improvements, and candidate engineering best practices. Findings would feed back into the development teams responsible for resources and recipes.

```text
 Artefact development teams <--------------------------+
            |                                          |
            v                                          |
 Publish versioned artefacts                           |
            |                                          |
            v                                          |
 Use artefacts; assess performance                     |
            |                                          |
            v                                          |
 Version history and assessment records                |
            |                                          |
            v                                          |
 AI-assisted analysis of changes and results           |
            |                                          |
            v                                          |
 Candidate findings and best practices                 |
            |                                          |
            v                                          |
 Validate findings; update engineering guidance -------+
```

This is a conceptual learning cycle, not a collection architecture or an automated workflow specification. Sources and mechanisms for gathering assessment evidence remain open; the diagram does not assign that responsibility to consuming LLMs. Analysis may be performed by an external system or agent; Arkkan is not the execution or governance decision engine.

Learning could occur at artefact, resource-type, model, use-case or organization level. For example, teams could investigate whether particular constraint structures improve adherence, or whether particular recipe designs work better for a given assignment and model. Correlation is not causation: candidate findings should be validated before adoption as established best practices. Those practices could themselves become versioned resources consumed by AI-assisted artefact development teams, subject to approval and normal governance.

The strategic outcome is organizational learning: improve both AI-assisted workflows and the enterprise's ability to engineer them. This is valuable within a private deployment without community participation. Voluntary, authorized sharing could also contribute to collective intelligence, subject to confidentiality, consent and intellectual property safeguards. No sharing obligation or automatic collection is implied.

## 6. AI evolution, competitive threats and strategic response

### 6.1 Substitution of generic instructions

The owner has observed a shift from early LLMs that needed detailed step-by-step guidance toward models that better infer execution methods from user intent. The strategic hypothesis is that this trend will reduce the value of some generic resources and recipes: users increasingly specify the objective, requirements, scope and desired output (the *what*), while the LLM determines the *how*.

This is a material competitive threat to a business built primarily around generic prompt engineering. It is not evidence that generic resources will disappear entirely. Explicit instructions may still serve reproducibility, consistency, validation or governance needs.

| Artefact category | Hypothesized substitution exposure |
|---|---|
| Generic reasoning instructions and step-by-step execution prompts | Very high |
| Generic methodologies and recipes | High |
| Specialized industry methodologies | Moderate to high; public domain knowledge can also be absorbed into models |
| Proprietary business methodologies | Lower, but not immune |
| Enterprise policies, constraints and governance | Lower |
| Organization-specific workflows and institutional knowledge | Lower |

These are qualitative assessments, not forecasts or measured rankings. The relative importance of specialized artefacts may rise even if their absolute demand does not.

Arkkan's potential response is to evolve from generic execution guidance toward specialized resources and recipes, particularly knowledge that is proprietary, dynamic, prescriptive, validated or governed. An LLM might know how to conduct a financial assessment without knowing how a particular enterprise requires it to be performed. Specialization alone is insufficient if the knowledge is public, stable and easily reproduced.

Generic artefacts can still contribute to early adoption, community participation, recipe engineering experiments and evidence gathering. Do not overinvest in generic libraries solely on the assumption that present-day prompting needs will persist.

### 6.2 Model-provider platform competition

Model providers may incorporate native resource repositories, recipe or workflow management, sharing, evaluation and agent capabilities into their platforms. This creates a distinct threat: substitution of Arkkan's platform, even where specialized artefacts remain valuable. Providers have commercial incentives to retain customers within their ecosystems. That is a structural incentive, not a claim that all providers pursue lock-in or that their platforms lack portability.

| Competitive dimension | Arkkan's intended positioning |
|---|---|
| Model-provider dependence | Model-independent resource and recipe management |
| Switching costs | Portable artefacts and practical support for model choice |
| Evaluation | Cross-model evidence and use-case intelligence |
| Infrastructure control | Open-source positioning, self-hosted options and a potential public community service |
| User interest | Optimize for the user's needs, regardless of model provider |

Open source alone does not ensure a competitive advantage. Native provider features may be more convenient, better integrated, or cheaper for users already in a provider's ecosystem. Arkkan must demonstrate that portability and independent knowledge management offer enough value to justify adoption. Open-source licensing details and the commercial boundary between open and private offerings remain undecided.

Potential defensibility lies in the combination of reusable specialized knowledge, lifecycle and access governance, standalone enterprise learning and performance management, optional community participation, cross-model intelligence and practical portability. Each is a hypothesis to validate, not a guaranteed moat. Model providers may themselves support cross-model tooling; competitors may also offer open-source alternatives.

## 7. Evolution roadmaps

Three related roadmaps describe different kinds of progress. They should not be conflated into a single software feature schedule. The maturity and recipe roadmaps can be explored through real assignments using existing tools; they need not await new Arkkan software features. The product roadmap proceeds in parallel, and investment beyond committed scope is informed by demonstrated needs, community adoption and market opportunities.

```text
 Execution maturity roadmap
           |
           v
 Recipe development roadmap <--- product capabilities
           |                            |
           v                            |
 Experience, evidence and needs         |
           |                            |
           +-- inform investment --> Arkkan product roadmap
```

The product roadmap is a parallel workstream, not a prerequisite for initial recipe experiments. The arrows represent strategic influences, not committed feature dependencies.

### 7.1 Execution maturity roadmap — directional

Execution maturity describes continuity across assignments and sessions, not a requirement that Arkkan execute the work. The following model comes from the earlier Recipe Engineering Roadmap Strategy v0.5 and is retained as a useful evolutionary framework, subject to validation and revision. The levels characterize execution continuity, not model intelligence or a fixed product release sequence.

| Level | Intended capability | Boundary |
|---|---|---|
| M1 — Single execution | Complete one bounded assignment and agreed deliverable. Multiple turns, stages and approvals are permitted. | No persistent project capability required. |
| M2 — Iterative execution | Refine previous outputs using original requirements, approved decisions, feedback, new evidence and revised priorities; revisit affected areas without needless restart. | Selective refinement is an ambition; no orchestration implementation implied. |
| M3 — Persistent project | Sustain a project across sessions and potentially models using durable requirements, decisions, progress, evidence and deliverable versions. | Where and how project state is managed remains open; not a current Arkkan software commitment. |

A recipe need only support the maturity appropriate to its purpose. Demonstrate value at one level before investing in the next. The earlier proposal for adaptive frameworks, including separate importance and analytical depth, remains exploratory rather than a mandatory recipe feature.

### 7.2 Recipe development roadmap — directional

Develop reusable methodologies through practical assignments. Inspect existing artefacts before creating new ones, keep reusable methodology distinct from business context, and use actual results to identify worthwhile improvements. Focus on specialized or organization-specific use cases when they offer greater value than generic execution instructions.

| Evolution | Intended outcome |
|---|---|
| Initial experimentation | Prove that resource reuse and recipe-guided retrieval can support useful bounded assignments. |
| Practical validation | Compare behaviour across assignments and, where justified, models; learn where artefacts need adaptation. |
| Specialized methodologies | Develop domain-specific and proprietary recipes that reflect actual practitioner and enterprise needs. |
| Greater execution maturity | Evolve selected recipes for iterative or persistent assignments when evidence warrants it. |
| Ecosystem expansion | Encourage contribution, reuse, feedback and improvement of artefacts across public and private participants. |

This progression is a proposed organizing framework, not an agreed sequence of projects or a delivery schedule. The earlier roadmap proposed bootstrapping an AI Recipe Development Consultant, a generic strategy recipe and an Arkkan strategy assignment. These remain candidate experiments, not commitments. Its thirteen-stage engineering lifecycle, resource specification contracts, specialized consultant suite, automated testing arrangements and engineering tooling remain exploratory. Developing recipes using AI is distinct from developing software for recipe engineering.

### 7.3 Arkkan product roadmap — approved near-term direction, fluid thereafter

The agreed architecture evolution focuses on a usable personal deployment before enterprise and community infrastructure. This table summarizes the direction agreed on December 3; the technical requirements will define binding scope and acceptance criteria after reconciliation. Phase 1 is already accepted; Phases 2–4 are not yet authorized for implementation under the revised requirements.

| Phase | Product outcome |
|---|---|
| 1 — Existing foundation | Accepted resource lifecycle, PostgreSQL policy enforcement, Python interface, CLI and engineering foundation. |
| 2 — REST-enabled resource platform | Namespace/domain/collection hierarchy, REST application, CLI adaptation, basic content-retrieval tracking, operational logging and local security baseline. |
| 3 — Local administration and portability | Basic resource and collection import/export; web administration UI. |
| 4 — Distributable personal deployment | Docker packaging, installation, startup and upgrade procedures, and tested manual backup/recovery procedures. |

No recipes, advanced intelligence, assessment recording, automated engineering feedback, additional enterprise governance integrations, automated project execution or enterprise identity infrastructure are added to the immediate phases by this vision. Preserve applicable existing requirements, testing and staging safeguards. Backlog and tooling assessment are part of the separate engineering planning work.

Beyond the personal deployment, candidate directions include:

| Direction | Intended outcome | Status |
|---|---|---|
| Team and enterprise adoption | Shared deployment, managed identity, group-based access, private organizational knowledge and governance; sufficient standalone value without community dependence. | Directional; target use cases, minimum viable enterprise capabilities and sequencing open. |
| Programmable governance | External governing systems use authorized lifecycle APIs to manage availability and defaults; Arkkan enforces retrieval and lifecycle rules. | Directional; policy integration, granularity and automation open. |
| Artefact performance management | Record independent version-specific assessments and build internal performance histories. | Directional; evidence collection, scoring standards, APIs and assessment schema open. |
| Continuous engineering improvement | Enable external analytical LLMs or systems to examine changes and assessment history, validate findings and feed engineering guidance back to development teams. | Directional; analysis, validation, feedback mechanisms and software boundaries open. |
| Public community | Accessible discovery, publishing, consumption and improvement of public artefacts using the common core. | Directional; hosting, moderation and publisher arrangements open. |
| Recipe support | Manage and distribute recipes as reusable artefacts for LLMs and agents. | Directional; scope and timing open. |
| AI intelligence | Model/artefact suitability and use-case insights based on evidence. | Directional; evidence mechanisms and implementation open. |
| Potential SaaS | Managed offerings where market need and economics justify them. | Exploratory; tenancy, pricing and operating model open. |

Do not interpret the order of these rows as a committed delivery sequence. Team versus community priority remains a commercial decision. Enterprise capabilities must be evaluated on their own merits, without assuming a successful public community. Assessment history may support later analysis, but neither capability has an assigned release or approved implementation scope. API-based resource lifecycle operations in the near-term roadmap are a foundation, not authorization for additional governance or evaluation features. Invest progressively, using validated workflows, adoption evidence and cost/benefit analysis to justify each expansion.

## 8. Open strategic questions

| Question | Why it matters |
|---|---|
| How far should recipes evolve beyond resource retrieval sequencing? | Determines the artefact boundary and how much control remains with the agent. |
| Which specialized workflows and organizations should Arkkan serve first? | Tests the substitution hypothesis and focuses community and partnership efforts. |
| What standalone enterprise use cases, measurable adoption drivers and minimum viable capabilities should be prioritized? | Establishes value independent of community growth. |
| Which governance decisions and approval mechanisms should enterprises integrate through Arkkan APIs? | Preserves the distinction between external decision-making and authorized enforcement. |
| How should version-specific assessments, scores and evaluation conditions be represented and compared? | Makes performance history interpretable without assuming a scoring standard. |
| How should analytical findings and candidate best practices be validated and fed back to teams? | Enables trustworthy organizational learning without treating correlation as causation. |
| How should evidence be gathered, verified, shared and maintained? | Determines the credibility and feasibility of AI intelligence; no method selected. |
| What makes cross-model portability valuable enough to offset switching and adaptation costs? | Tests the model-independence proposition against native provider conveniences. |
| What open-source license and contribution governance should apply? | Defines rights, obligations, trust and compatibility with private partnerships. |
| How should private artefacts, intellectual property, confidentiality and consent be protected? | Enables enterprise participation without assuming public sharing or data collection. |
| What partnership incentives and commercial offerings are sustainable? | Determines ecosystem economics and whether paid services or hosting are justified. |
| When do community, recipe support, enterprise capabilities and AI intelligence warrant software investment? | Prevents premature engineering and aligns development with demonstrated needs. |

## 9. Relationship to other documents and evolution discipline

This standalone vision is intended to be the strategic reference, not a temporary architecture decision register. The December 3 architecture handover records the current engineering decisions and the six-step documentation/planning process. Its earlier vision summary should be read in light of this document and the latest recipe boundary decision (AD-125); reconcile references, the temporary decision register and document ownership during the authorized documentation work. This document has not yet been registered in the repository document registry. Functional and technical requirements remain the authority for committed capabilities and engineering contracts. The backlog and security backlog record deferred work and risks, not automatic commitments.

Revisit hypotheses as LLM capabilities, market conditions and practical experience evolve. Preserve the foundational principles unless the owner explicitly revises them. Promote exploratory ideas into requirements only after value, scope and acceptance criteria have been established and approved. Do not turn every strategic possibility into a product feature.

**Source basis:** Owner/architect discussion on December 3, 2026, including subsequent standalone enterprise, programmable governance, performance assessment and engineering feedback discussions; Arkkan architecture handover and agreed revised phase roadmap; *Arkkan Recipe Engineering Roadmap Strategy*, v0.5, November 29, 2026 (earlier internal working reference, particularly sections 1–4 and 6). The latter is treated as exploratory rather than an approved specification. No independent market research or controlled model evaluation was performed for this document.
