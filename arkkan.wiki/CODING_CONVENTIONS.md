# arkkan Coding Conventions

## 1. Purpose and Scope

Define the coding conventions for `arkkan`. Follow `FUNCTIONAL_REQ.md`, `TECHNICAL_REQ.md`, the Software Architectural Principles, and the Software Developer prompt. These conventions do not change approved requirements, API contracts, or implementation stage boundaries. Follow `TESTING.md` for automated testing governance.

## 2. Coding Style

- Follow PEP 8 for Python code.
- Use `snake_case` for Python function and variable names and PostgreSQL identifiers. Use `UPPER_CASE` for Python constants. Use four-space indentation and follow PEP 8 class naming where classes are justified.
- Use descriptive names rather than unnecessary abbreviations. Preserve explicitly specified identifiers and interface names.

## 3. Python Type Annotations

- Annotate all function parameters and return values, including `None` returns.
- Prefer native Python type annotations where practical.
- Do not introduce an additional runtime type-checking framework. Type annotations do not replace required input validation.

## 4. Function Design

- Give each function a clearly defined responsibility.
- Prefer explicit parameters over global variables.
- Avoid mutable default arguments.
- Use classes only when justified by state management or encapsulation.
- Document public functions concisely; use Python docstrings as specified in Section 5.

## 5. Code Comments and Documentation

- Explain non-obvious logic, constraints, and design decisions in comments. Explain why rather than restating what the code does.
- Use concise public Python function docstrings describing purpose, parameters, return values, and error behavior.
- Remove obsolete comments when modifying the associated code.
- Avoid excessive documentation of self-explanatory code.

## 6. Error Handling

- Follow the common JSON response contract in `TECHNICAL_REQ.md` for public API operations. Translate database errors at the Python API boundary as specified there.
- Catch specific exceptions rather than using blanket exception handlers. Do not silently suppress errors.
- Provide concise, actionable error messages without credentials, sensitive content, or raw SQL diagnostics.
- Only executable entry points, such as the CLI and initialization script, may terminate the process. Reusable library functions must return or propagate errors according to their contracts.

## 7. PostgreSQL Coding Conventions

- Use uppercase SQL keywords and lowercase identifiers.
- Explicitly qualify database object references with their schema names where applicable. Follow the required safe `search_path` for privileged functions.
- Use explicit column names rather than `SELECT *`.
- Use parameterized SQL queries in Python.
- Give SQL functions clearly defined responsibilities. Enforce resource business rules in PostgreSQL, not in the Python API or CLI.
- Maintain SQL migrations in numbered files ordered by execution dependency. Follow the initialization and migration requirements in `TECHNICAL_REQ.md`.
- Every completed public PostgreSQL API function must construct its response envelope through `arkkan.api_response(operation_name, result, data, reason)`. Supply the operation-specific JSONB payload for success or a concise, safe reason for error; do not construct the envelope independently or return raw database diagnostics. Test the exact operation name and response shape at the public API boundary. An invalid internal helper call is a programming error, not an ordinary API error response.

## 8. Logging and Diagnostics

- Use Python's standard `logging` module for logging.
- Send diagnostic messages to standard error. Preserve standard output for command results according to the CLI contract.
- Make logging configurable by severity.
- Never log credentials or prompt content. Protect sensitive information in diagnostic messages.
- Defer database audit logging to Phase 3 as specified in `TECHNICAL_REQ.md`. Diagnostic logging does not introduce Phase 3 audit functionality.

## 9. Dependency Management

- Pin all direct and transitive dependencies to exact versions, including applicable build, runtime, development, and testing dependencies.
- Separate runtime dependencies from development and testing dependencies.
- Prefer the Python standard library where practical.
- Introduce third-party dependencies only when justified. Obtain user approval before adding or upgrading dependencies.

## 10. API Boundaries and Encapsulation

### Python

- The supported public Python API consists only of the functions defined in `TECHNICAL_REQ.md`; executable entry points are not resource API functions. Explicitly declare public exports using `__all__` at the public API boundary.
- Distinguish internal functions from public API functions by prefixing internal function names with `_`. Use separate internal modules where appropriate; do not introduce unnecessary modules solely for separation.
- Python naming and export conventions identify the supported interface; they are not security controls.

### PostgreSQL

- Expose specified public SQL functions through the `arkkan_api` schema, with execution permissions restricted to the appropriate roles.
- Keep internal helper functions outside `arkkan_api` and restrict their execution permissions according to `TECHNICAL_REQ.md`. Ordinary API roles must not bypass PostgreSQL policy enforcement.

### CLI and Compatibility

- The CLI accesses resource functionality exclusively through the public Python API. It does not access tables directly or duplicate resource policies. Local argument parsing and input/output handling remain CLI responsibilities.
- Preserve public API contracts unless explicitly authorized to change them. Internal functions may be refactored within authorized scope without changing those contracts.

## 11. Command-Line Interface Conventions

Apply these conventions to the `arkkan` CLI and supporting command-line utilities, including future utilities. Help must describe the actual command contract defined by the applicable requirements; these conventions do not authorize changes to operational commands or their behavior.

### 11.1 Help Layout Standard

| Element | Standard |
|---|---|
| Section order | Usage, Purpose, Options, Prerequisites, Failure Handling, Exit Codes. Include only sections relevant to the command. |
| Section headings | Title case, without decorative separator lines. |
| Section spacing | Two empty lines between sections. |
| Heading spacing | One empty line after each heading. |
| Option spacing | One empty line between option entries. |
| Indentation | Two spaces for section content, option names, and bullet markers; four spaces for option descriptions and continuation lines of bullet text; six spaces for nested argument choices. Align exit codes in a right-aligned column and continuation lines of default values with the value text. |
| Output boundaries | One empty line before the first line and after the last line of help output. |
| Product naming | Always use lowercase `arkkan`, including in headings, descriptions, documentation, and output messages. |
| Help options | `-h`, `--help`. Provide relevant help at every command level where subcommands exist. |
| Version options | `-v`, `--version`. |

Use Usage to show invocation syntax, Purpose to explain the command's objective, and Options to describe supported options and arguments. Use Prerequisites for conditions the user must satisfy, Failure Handling for nonredundant failure behavior, and Exit Codes for the command's actual exit statuses. Help and version requests must not perform the command's operational work.

The following reference layout uses the staging utility to illustrate the standard. Adapt the command name, arguments, descriptions, prerequisites, failure handling, and exit codes to the actual command contract. Preserve the spacing, including the empty lines at the output boundaries.

```text

Usage

  stage.py [OPTIONS]


Purpose

  Prepare the arkkan staging environment for a selected
  version and optionally execute automated tests.


Options

  -h, --help
    Display this help information.

  -v, --version
    Display the utility version.

  --revision REVISION
    Specify the version of arkkan to deploy to staging.
    Accepts a Git commit ID, branch name, or tag.

    Default: Latest commit on origin/main.

  --stage-dir DIRECTORY
    Specify the location of the local arkkan staging repository.

    Default: ~/development/stage/arkkan

  --suite {all,unit,integration,e2e}
    Execute the specified test suite.

      all           All automated tests
      unit          Unit tests
      integration   Integration tests
      e2e           End-to-end tests

    Default: Prepare staging without executing tests.

  --rebuild
    Recreate the staging PostgreSQL instance with empty
    persistent storage. Run database initialization to create
    all required database objects and mandatory seed data.

    Existing PostgreSQL data is permanently deleted.
    Interactive confirmation is required.

    Default: Reuse the existing PostgreSQL instance and
             apply pending database migrations.

  --log-dir DIRECTORY
    Specify the directory for execution logs.

    Default: ~/development/logs/arkkan/stage/


Prerequisites

  - Run from the development installation.
  - Staging must already exist as a separate, configured
    Git repository.


Failure Handling

  - Preparation failures terminate execution.
  - Test suite failures do not prevent subsequent test
    suites from running.


Exit Codes

    0   Successful execution
    1   Execution failure or rebuild declined
    2   Invalid command-line arguments
  130   Execution interrupted

```

### 11.2 Option Description Guidelines

Address the following elements in order, where applicable. Do not include elements that add no useful information.

| Element | Guidance |
|---|---|
| Purpose | Explain what the option does. |
| Accepted values | Identify valid arguments, choices, or formats. |
| Outcome | Explain the result when it is not evident from the purpose. |
| Consequences | Disclose destructive or significant side effects and any required confirmation. |
| Default | Explain what happens when the option is omitted. |

Show argument placeholders or allowed choices next to the option name. For multiple choices requiring explanation, use an indented list. State the default separately where applicable.

### 11.3 Writing Principles and Examples

- Begin descriptions with an action verb. Explain purpose before mechanism.
- Ensure the option name and description are logically connected.
- Use precise, consistent technical terminology. Do not introduce undefined terms or modes.
- Describe destructive consequences explicitly.
- Avoid redundant information across sections and implementation details that do not affect user decisions.
- Write from the perspective of a first-time user who has not read the source code.

Examples from the staging utility illustrate the writing approach. The examples below are abbreviated option descriptions, not substitutes for complete descriptions including applicable defaults and consequences.

| Poor description | Improved description |
|---|---|
| Commit, branch or tag. | Specify the version of arkkan to deploy to staging. Accepts a Git commit ID, branch name, or tag. |
| Existing stage/arkkan checkout. | Specify the location of the local arkkan staging repository. |
| Interactively confirm permanent deletion of storage. | Recreate the staging PostgreSQL instance with empty persistent storage. |
| Select a test suite; implies --test. | Execute the specified test suite. |

### 11.4 Inspection and Acceptance Criteria

Include help output in the mandatory code inspections and automated testing scope, following `TESTING.md`. Verify that:

- A first-time user can understand each option without reading the source code.
- Descriptions, accepted values, defaults, outcomes, and significant consequences match the implemented behavior and approved requirements.
- Destructive operations and confirmation requirements are clearly described.
- Sections, spacing, indentation, and lowercase product naming conform to the layout standard.
- Help is readable, self-contained, and free of redundant descriptions.
- Automated tests exercise the help and version aliases, verify the applicable output conventions, and confirm that these requests do not execute operational work.

Correct identified defects and rerun affected tests according to the established testing and audit processes.
