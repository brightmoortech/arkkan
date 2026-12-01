# Document Governance

## Document Scope

**Audience:** Document authors, reviewers and LLM agents.

**Purpose:** Ensure documents are created, maintained and reviewed within their approved scope and meet established quality standards.

**Inclusions:** Generic document scope definition and enforcement, registry requirements, authorization rules, content ownership, duplication rules, drafting standards, mandatory audits and delivery acceptance criteria.

**Exclusions:** Project-specific document definitions, filenames, repository structures, software requirements, coding standards and testing governance.

## Mandatory Rules

**Never violate an approved document scope or sacrifice compliance for speed.** Follow the authorization, scope enforcement and delivery gates in this process. Do not treat an assigned task as permission to change a document's scope.

**Never discard information that must be retained.** When removing out-of-scope material, follow the content relocation procedure in Section 3.

**Never claim an audit or verification was performed without evidence.** If a mandatory rule cannot be satisfied, report the blocker, consult the user where a decision is required, and continue only independent authorized work. Do not deliver the affected document as final while a material blocker remains.

## 1. Application of This Process

Govern the creation, modification, review, and delivery of project documentation. Compliance with instructions, approved decisions, established processes, and correctness takes priority over completion speed. Apply this process to every authorized document creation or modification, including changes to this process and the designated document registry.

For review-only assignments, apply the two audit criteria to the existing document and report findings and recommended corrections without modifying it. Obtain authorization before making corrections. The final-file delivery gate applies when creation or modification is authorized; review-only reports must still identify checks performed, evidence, findings, and limitations.

The assigned task, approved document scope and applicable source documents determine the permissible content and changes. This process does not authorize changes to requirements, software, other documents, or project stages.

## 2. Authorization and Baseline

- Distinguish review, approval of a proposal, and authorization to create or modify a document. Review comments alone do not authorize regeneration or modification.
- Before modifying an existing document, read its complete current version, establish its baseline, inspect available repository status and uncommitted changes, and identify the authorized changes and affected documents. Preserve unrelated content, approved decisions, and user changes.
- For a new document, establish its approved scope and location in accordance with Section 3, and identify applicable sources. Do not create additional documents merely for process completeness.
- Read applicable requirements, decisions, and governing documents before drafting. Resolve conflicts using established document authority and the applicable clarification process; never silently reinterpret requirements.
- If required source material or the current baseline is unavailable, disclose the limitation. Do not proceed with changes that require an unavailable baseline or source, and do not claim checks that depend on unavailable evidence have passed.

## 3. Document Scope Definition and Enforcement

Every project must designate a document registry and establish its location before documentation work begins. The registry lists document names, locations and brief purposes for discovery; it must not duplicate the full scope definitions of other documents.

Every document must contain a **Document Scope** section immediately after its title, using four mandatory attributes:

- **Audience:** Who the document is written for.
- **Purpose:** Why the document exists.
- **Inclusions:** What information belongs in the document.
- **Exclusions:** What information must not appear in the document.

The approved scope in the document itself is authoritative. Apply this structure to all documents, including the governance process, registry and temporary documents. Human readers may skip the section; agents must read and comply with it before using, reviewing or modifying the document.

Obtain explicit user approval for the scope and location of a new document before creating it. Register the new document's name, location and brief purpose before creation. When establishing the initial registry, obtain approval for its own scope and location first, then include its own entry when creating it.

### Scope enforcement

- Before creating, modifying or reviewing a document, consult the registry and read the document's approved scope, or the user-approved scope for a new document. Verify that each intended change falls within both that scope and the authorized task. Never create or modify a document without an approved scope.
- Never place information outside a document's approved scope, even if doing so appears convenient or beneficial. Task authorization does not override document scope.
- If no approved scope accommodates the information, the approved scope cannot be established or is ambiguous, scopes conflict, or overlapping scopes make content ownership unclear, consult the user through the applicable clarification process before proceeding with the affected content. Do not invent a scope or place information in an unsuitable document.
- Obtain explicit user approval before creating or deleting a document, changing any of its four scope attributes, or relocating content when ownership is unclear. Routine in-scope updates already authorized by the assigned task require no additional approval.
- Maintain the registry when documents are added, deleted, renamed, relocated or their listed purposes change. Do not silently repurpose a document or expand its scope.
- During an authorized migration of existing documents to this structure, the previously approved scope definitions govern until embedded in the documents. If those definitions are unavailable, consult the user before modifying the affected document. Do not infer scope from existing content. A migration does not authorize unrelated content changes.

### Content ownership and duplication

- Maintain one authoritative document for each category of information. Establish ownership and precedence within the relevant scope definitions where necessary.
- Other documents may reference or summarize authoritative information when necessary for their own approved purpose and audience. Such summaries must remain consistent with the authoritative source and must not establish new requirements, policies or interpretations.
- If documents conflict, identify the applicable authoritative source and resolve the conflict using established document ownership and precedence. If it cannot be resolved, consult the user. Do not silently change requirements or propagate an unresolved conflict.

### Content relocation

Before removing out-of-scope information that may need to be retained, establish a temporary relocation register. Record a stable identifier, source document and section, exact original content, proposed destination, and status for each item. Preserve the original information until its disposition is verified.

Check whether the destination already contains the information; do not duplicate it. Consult the user if ownership is unclear or no appropriate scope exists. Obtain applicable authorization before modifying the destination. Close an item only when its preservation in the appropriate authoritative source is verified, or the user explicitly approves discarding it. Pending relocations must remain visible and must not be represented as completed.

Maintain the register in the working conversation unless an authorized location is specified. Carry outstanding items and their original content into any authorized handover. Do not create a permanent tracking document solely for this purpose.

Scope compliance is mandatory in both audit passes and at the final delivery gate.

## 4. Drafting Standards

- Write for the intended audience. Preserve established terminology, document structure, and section purposes unless changes are authorized.
- Make instructions self-contained and understandable without conversation history. Use references or audience-appropriate summaries of authoritative sources in accordance with Section 3.
- Keep functional requirements separate from technical specifications. Distinguish implemented functionality from planned functionality.
- Avoid unnecessary historical commentary, repetition, complexity, and explanations. Retain history and evidence where the document's purpose requires them.
- Verify commands, configuration examples, filenames, paths, and references against available sources and implementation evidence. Do not imply that an unexecuted command or test was executed.
- Update only documents affected by authorized changes. Apply established document-specific rules, including approved structure and intentionally blank sections.

### Documents targeting LLM agents

When LLM agents are a key intended consumer, write instructions that can be applied directly without relying on conversation history. Keep documents intended for human readers appropriate to their audience.

- Place a **Mandatory Rules** section immediately after Document Scope where applicable. State the overarching non-negotiable obligations, critical prohibitions and approval gates within that document's scope.
- Use explicit imperative language. Distinguish mandatory rules (required), engineering or other applicable principles (high-priority guidance requiring judgment), and recommendations (preferred practices where applicable). Do not describe an obligation as optional or a recommendation as mandatory.
- Keep detailed domain-specific rules in their relevant sections. Emphasize critical constraints selectively; avoid repeating rules owned by another document. Reference applicable governing instructions instead.
- State what the agent must do when a mandatory rule cannot be satisfied, including reporting blockers and consulting the user where a material decision is required. Do not allow silent exceptions.
- Make instructions specific, unambiguous and verifiable. Use examples where they materially improve understanding; distinguish illustrations from binding requirements.

## 5. Audit Pass 1: Content Accuracy and Compliance

After creating or modifying the actual file, reopen and read it in full. Compare its content against applicable authoritative sources, approved decisions, the assigned scope, and implementation or execution evidence where relevant.

Check:

- Coverage of all applicable requirements and agreed changes; completeness for the document's intended purpose.
- Factual accuracy, evidence, and clear distinction between confirmed facts, assumptions, proposals, and planned or implemented functionality.
- Consistency with applicable requirements, decisions, instructions, and related documents; no invented requirements or unsupported claims.
- Verify that any removed information requiring retention is recorded in the relocation register or has a verified disposition. Do not claim pending relocations are complete.
- Authorization and scope compliance: verify all content against the approved Audience, Purpose, Inclusions and Exclusions in the Document Scope section, including ownership and any summaries of authoritative information. For an existing document, compare the original and revised versions to verify that every authorized change is included and unrelated content and user changes are preserved.

Record specific findings, identifying the affected document section and the applicable authoritative source and section or other supporting evidence. Correct issues automatically within the authorized scope. If a correction requires a material user decision or additional authorization, identify the issue and use the applicable clarification process; do not assume approval. Independent authorized corrections may continue.

Reopen the corrected file and verify the corrections before starting Audit Pass 2.

## 6. Audit Pass 2: Document Quality

Reopen and independently review the complete corrected file afresh from the intended reader's perspective against the criteria below. Independence means a distinct review using these criteria, not reliance on the first audit conclusions; it does not require a separate reviewer.

Check:

- Clarity, conciseness, readability, and suitability for the intended audience. For documents targeting LLM agents, verify that mandatory rules are prominent, unambiguous, enforceable and distinguishable from principles and recommendations.
- Consistent terminology, internal logic, organization, section purposes, and logical flow.
- Self-contained instructions, appropriate separation of content, and absence of unnecessary duplication or complexity.
- Scope compliance from the intended reader's perspective: verify that content serves the approved purpose and audience, respects inclusions and exclusions, and belongs in this document.
- Accuracy and consistency of commands, configuration examples, filenames, paths, cross-references, and formatting.

Record specific findings, identifying the affected document section and the applicable authoritative source and section or other supporting evidence. Correct issues within scope and verify the corrections. If a correction affects a previously verified requirement, decision, or factual statement, repeat the affected Pass 1 checks. Repeat affected checks until material findings are resolved.

## 7. Final Verification and Delivery Gate

Before presenting any created or modified document as final:

1. Reopen the actual final file and verify that all corrections are present. For modifications, compare it with the original baseline again to confirm preservation and authorized scope.
2. Confirm both distinct audit passes were performed against the actual file, not merely the draft plan or an earlier version. For multiple files, verify each file and relevant cross-document consistency.
3. Confirm compliance with the approved document scope and the authorized task, including the required Document Scope section and any necessary registry updates. Confirm all material findings are resolved and applicable checks have supporting evidence. Verify preservation of removed information and report outstanding authorized relocations without claiming their destinations have been updated. If a material issue remains, report the blocker rather than deliver the document as final or claim that the audits passed.
4. Provide a concise audit summary identifying the document reviewed, the sources or evidence consulted, the checks actually performed, material findings and corrections for each pass, and any outstanding limitations. If no findings are identified, state this and identify the concrete checks supporting that conclusion. Distinguish passed, failed, blocked, and not applicable checks; explain blocked or not applicable checks where material.

An assertion that an audit passed is not evidence of its execution. Do not fabricate findings, test results, source comparisons, or verification. Do not claim independent reviewers or tools were used unless they actually were. Retain audit evidence in the conversation unless an applicable process specifies another location; do not create an additional audit file without authorization.

Document delivery does not itself constitute user acceptance, repository commit authorization, or permission to advance a project stage.
