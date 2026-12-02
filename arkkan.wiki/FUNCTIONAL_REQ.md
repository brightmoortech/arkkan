# `arkkan` Functional Requirements

## Document Scope

**Audience:** Product owners, product managers, software architects, developers and LLM agents.

**Purpose:** Define what arkkan must do and the business rules governing its behavior.

**Inclusions:** Product scope, functional capabilities, resource concepts, lifecycle policies, business rules, user roles and access policies.

**Exclusions:** Technical architecture, technology selection, database schemas, API signatures, CLI syntax, implementation plans, testing procedures, test results and operating instructions.

## Mandatory Rules

- Enforce the resource lifecycle, immutability, default-version and access policies defined below. Reject operations that violate them without partial changes.
- Do not permit ordinary application roles to bypass these policies through direct access to stored resource data.
- Do not assemble prompts within arkkan. Prompt selection and assembly remain the responsibility of consuming applications.
- If a requirement is ambiguous or conflicts with another approved requirement, report the conflict and obtain clarification before changing the behavior.

## Overview

`arkkan` is a PromptDB that serves as a centralized repository for prompt resources, making them available for discovery and retrieval by authorized applications.

`arkkan` enforces a set of access and administration policies to ensure the integrity of the prompt resources and to minimize risk to running software. Consuming applications select and assemble resources into complete prompts; `arkkan` does not assemble prompts.

In Arabic, "arkkan" means **"pillars," "supports," or "corners"** and is the plural of *rukn* (ركن). The PromptDB will be the backbone of software systems.

## What is a Prompt Resource
Prompts are broken down into different independent Resource modules. Each Resource has a type that defines its role and purpose. The LLM or the runtime software constructs the prompt in real time by pulling the relevant Resource modules together.

A Resource consists of **Resource Metadata**, which identifies and describes it, and **Resource Versions**, which hold its versioned content and lifecycle state.

### Resource Metadata

Resource Metadata includes the slug, name, description, and type. The slug and type cannot change after creation. The optional name and description may be updated or cleared. A new resource and its initial version are created together; adding a version to an existing resource must not modify its metadata.

### Resource Types

| Resource Type | Description                                                                                                                                                                                                                                         |
| ------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Constraints   | Describes a set of constraints that the LLM must comply with.                                                                                                                                                                                       |
| Process       | A process defines a set of instructions that guide the LLM how to complete a specific repetitive task. It has a clear start, logic flow, input/outputs, and an end step. Examples include: *requesting user clarification*, *user driven Q&A*, etc. |
| Rubric        | A rubric resource defines a reusable structured scoring guide with criteria.                                                                                                                                                                        |
| Role          | Defines the expertise, responsibilities, and expected behavior that the LLM must adopt when performing a task. For example, a software architect or a paralegal expert.                                                                               |
| Task          | Defines the objective that the LLM must achieve. It binds all the applicable resources. It is the highest order resource.                                                                                                                           |
| Templates     | These are template documents that the prompt may instruct the LLM to load and complete such as report generation.                                                                                                                                   |
| Extensions    | A generic catch-all extension to the prompt.                                                                                                                                                                                                        |

Resource types are controlled values managed by `arkkan` administrators. The types above are the initial values. Administrators may add new types and delete unused administrator-created types. The seven predefined types cannot be deleted. Type identifiers cannot be renamed; type descriptions may be updated for clarity or correctness. Authorized users and administrators can discover registered resource types as described in Resource Discovery and Retrieval.

## Resource Versions
A Resource may have multiple versions. Versions are introduced due to enhancements, upgrades, and general maintenance. To minimize risk, clients can continue to request the same version of a Resource while it remains available, rather than automatically switching to a newer version.

Resource version identifiers are assigned by the `arkkan` admin and are unique within a particular Resource. Version identifiers are nonempty text values with no required numbering convention or implied ordering, and cannot change after creation.

A version has content, version information, and a lifecycle state. Content cannot change after creation; changes require a new version. Content may be empty in any state. Version information is an optional description of the changes, improvements, or corrections introduced in a resource version, and may be updated or cleared.

Each Resource Version has a lifecycle state that determines whether it is available for use. The states and their governing rules are defined in the Resource States section.

New versions may be created as `disabled` (the default), `enabled`, or `enabled_default`, subject to the state policies. They cannot be created as `obsolete`.

## Resource States
Resource states are used to manage a Resource version lifecycle.

### State Definitions and Transition Paths

| State           | Definition and Read Policies                                                                                         | Allowed State Transition                     |
| --------------- | -------------------------------------------------------------------------------------------------------------------- | -------------------------------------------- |
| enabled         | - Deployed and active. <br>- Content can be retrieved and used by the clients. <br>- The version is not the default; retrieval requires a specified version. | - enabled_default<br>- disabled              |
| enabled_default | - Deployed and active. <br>- Content can be retrieved and used by the clients. <br>- A Resource version is not required.     | - enabled<br>- disabled                      |
| disabled        | - Provisioned but not active.<br>- Content cannot be retrieved by the clients, even if the version is specified.             | - enabled<br>- enabled_default<br>- obsolete |
| obsolete        | - Ready for being deleted. <br>- Content cannot be retrieved by the clients, even if the version is specified.               | - disabled                                   |

### State Transition Policies

1. A Resource may have zero or one version in the `enabled_default` state.
2. Creating or promoting a version as `enabled_default` automatically demotes any existing default version to `enabled` as part of the same operation.
3. Removing an existing default without assigning a replacement requires explicit force authorization. Force overrides only this default-preservation rule, not other lifecycle policies.
4. Only Resource versions that are `obsolete` can be deleted. Administrators may delete an individual obsolete version or clean up obsolete versions within one resource or across all resources. Deleting the last version does not delete the Resource.
5. A Resource can be deleted if all of its versions are `obsolete`, including when it has no versions. Deleting the Resource and its versions is an all-or-nothing operation.
6. All state changes, including bulk changes, must comply with the state transition policies; invalid operations are rejected without partial changes. A transition to the same state is not permitted.

## Resource Discovery and Retrieval

Authorized users and administrators may:

- List all registered resource types, including protected system types and unused custom types, in ascending slug order. Include each type’s slug, stored description and system-type status.
- Discover resources by type, including resources with no versions or no available versions. A registered type with no resources returns an empty result.
- Inspect resource metadata and the identifiers and states of all its versions, including unavailable versions, without retrieving their content.
- Identify the default version of a resource. A resource may have no default.
- Retrieve available version content using the selection policies below.

A version is available only when `enabled` or `enabled_default`. Missing, deleted, disabled and obsolete versions are unavailable. Metadata discovery does not make unavailable content accessible.

| Selection policy | Required behavior |
| --- | --- |
| Default only | Retrieve the default version; fail if none is available. |
| Strict version | Retrieve the specified version; fail if unavailable. |
| Version priority | Prefer the specified version; fall back to the default if unavailable. |
| Default priority | Prefer the default; fall back to the specified version if no default is available. |

If no eligible version exists under the selected policy, reject retrieval. Return the selected version's identity and state with its content so the consumer can identify any fallback. Empty content is a valid successful retrieval.

## Security

### Roles

| Role | Functional permissions |
| --- | --- |
| `superuser` | Privileged deployment and database administration, including schema management and unrestricted data administration. |
| `arkkan admin` | Discover and retrieve resources; administer resource types, metadata, versions and lifecycle states within the applicable policies. |
| `arkkan user` | Discover and retrieve resources; no resource administration or modification. |

Ordinary application roles must use the authorized operations provided by arkkan. They must not have direct access to resource tables or authority to modify the database structure. The privileged deployment role retains its administrative authority. Authorization must be enforced by arkkan's access boundary, not by trusting the consuming application.
