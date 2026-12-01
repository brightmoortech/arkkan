# arkkan Agent Instructions

## Document Scope

**Audience:** LLM agents working on the project.

**Purpose:** Guide agents in identifying, understanding and complying with applicable project instructions before undertaking a task.

**Inclusions:** Mandatory project instructions, governing document references, task-specific reading guidance and rules for maintaining the instruction set.

**Exclusions:** Document registry entries, detailed governance processes, software requirements, coding standards, test strategy, implementation history and project status.

## 1. Governing Instructions

Follow the assigned task, approved requirements and applicable governing instructions. Read the relevant project documents before undertaking work. Follow externally supplied governing instructions, including the Software Developer prompt, Software Architectural Principles and LLM Clarification Process, when applicable.

For project documentation:

- Comply with [DOCUMENT_GOVERNANCE.md](arkkan.wiki/DOCUMENT_GOVERNANCE.md).
- Consult [DOCUMENT_REGISTRY.md](arkkan.wiki/DOCUMENT_REGISTRY.md) to identify document locations before creating, modifying or reviewing documentation. Read each applicable document's Document Scope section and comply with its approved boundaries. For documents awaiting scope metadata migration, use the previously approved scope decisions; consult the user if unavailable.
- Never violate an approved document scope. Follow document governance and the applicable clarification process if no suitable scope exists or ownership is unclear.

This guide and the registry do not authorize implementation, document changes or advancement to another project stage.

## 2. Document Reading Guidance

Select documents according to the assigned objective and scope. The following sequences identify relevant project documents; read other applicable instructions and source documents as required by the task. Use the document registry to locate the listed documents.

| Task | Reading guidance (in order) |
|---|---|
| Understand or use the project | `README.md`; applicable interface or operational sections in `TECHNICAL_REQ.md` if further detail is needed. |
| Analyze requirements or design | `README.md`, `FUNCTIONAL_REQ.md`, `TECHNICAL_REQ.md`; applicable conventions and testing governance. |
| Implement or maintain software | `FUNCTIONAL_REQ.md`, `TECHNICAL_REQ.md`, `CODING_CONVENTIONS.md`, `TESTING.md`, `DEVELOPMENT.md`, `TEST_SPECIFICATION.md`; applicable test execution reports. |
| Design, execute, or review tests | `FUNCTIONAL_REQ.md`, `TECHNICAL_REQ.md`, `TESTING.md`, `CODING_CONVENTIONS.md`, `TEST_SPECIFICATION.md`, `DEVELOPMENT.md`; applicable test execution reports. |
| Evaluate deferred improvements or prepare future work | `BACKLOG.md`; applicable functional and technical requirements and governing documents. |
| Create, modify, or review documentation | `DOCUMENT_GOVERNANCE.md`, `DOCUMENT_REGISTRY.md`, the target document (if it exists), and its applicable authoritative sources. |

## 3. Maintenance Rules

- Maintain the document registry in accordance with the document governance process, including registering new stage execution reports as they are created.
- Update this guide when governing document references, document dependencies or task-specific reading guidance change. Do not update it solely because registered document content changes without affecting these responsibilities.
- Follow the applicable authorization and document governance processes before modifying this guide.
