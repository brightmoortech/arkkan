# arkkan Coding Conventions

## Document Scope

**Audience:** Software developers, code reviewers and LLM agents.

**Purpose:** Ensure consistency, readability and maintainability across the codebase and its user-facing interfaces.

**Inclusions:** Naming, formatting, code organization, function design, comments, error reporting, logging, dependency management, encapsulation, CLI help formatting and writing standards.

**Exclusions:** Functional requirements, technical architecture, command-specific contracts, actual help content, development procedures, testing governance, test results and documentation governance.

## 1. Mandatory Rules

**Follow these conventions without sacrificing compliance for implementation speed.** Follow `FUNCTIONAL_REQ.md`, `TECHNICAL_REQ.md`, the Software Architectural Principles and the Software Developer prompt. These conventions do not authorize changes to approved requirements, API contracts or implementation stage boundaries. Follow `TEST_STRATEGY.md` for automated testing governance.

- Never introduce unauthorized conventions or change approved interface contracts. Use the applicable clarification process when a material conflict or missing convention requires a user decision.
- Never misrepresent implemented functionality in user-facing output.
- Verify compliance with the applicable conventions before delivering code. Correct mandatory rule violations before delivery; report blockers rather than silently making exceptions.

Unless explicitly expressed as a preference or qualified by the applicable conditions, instructions in this document are mandatory. Engineering principles requiring judgment and recommendations expressed as preferences do not override mandatory rules.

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
- Provide concise, actionable error messages without credentials, sensitive content, or raw SQL diagnostics. Follow the CLI-specific error reporting conventions in Section 11.5.
- Only executable entry points, such as the CLI and initialization script, may terminate the process. Reusable library functions must return or propagate errors according to their contracts.

## 7. PostgreSQL Coding Conventions

- Use uppercase SQL keywords and lowercase identifiers.
- Explicitly qualify database object references with their schema names where applicable. Follow the required safe `search_path` for privileged functions.
- Use explicit column names rather than `SELECT *`.
- Use parameterized SQL queries in Python.
- Give SQL functions clearly defined responsibilities. Enforce resource business rules in PostgreSQL, not in the Python API or CLI.
- Maintain SQL migrations in numbered files ordered by execution dependency. Follow the initialization and migration requirements in `TECHNICAL_REQ.md`.
- Every completed public PostgreSQL API function must construct its response envelope through `arkkan.api_response(operation_name, result, data, reason)`. Supply the operation-specific JSONB payload for success or a concise, safe reason for error; do not construct the envelope independently or return raw database diagnostics. An invalid internal helper call is a programming error, not an ordinary API error response.

## 8. Logging and Diagnostics

- Use Python's standard `logging` module for logging.
- Send diagnostic messages to standard error. Preserve standard output for command results according to the CLI contract.
- Make logging configurable by severity.
- Never log credentials or prompt content. Protect sensitive information in diagnostic messages.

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

Apply these conventions to the `arkkan` CLI and supporting command-line utilities, including future utilities. Derive help from the approved command contract and actual implementation. Do not use these conventions to change operational commands or their behavior.

**Mandatory help rules:** Never invent or misrepresent command behavior. Never omit material restrictions, destructive consequences or applicable defaults. Always use approved terminology and formatting. Always inspect the actual rendered output from the intended user's perspective; source inspection and passing tests alone are insufficient. Report discrepancies and resolve them within the authorized scope before delivery.

### 11.1 Help Structure

Use the following section order, including only applicable sections.

| Section | Required content when applicable |
|---|---|
| Usage | Valid invocation syntax, including applicable global options and required or optional arguments. |
| Purpose | Explain why a user would use the command, what it accomplishes and its practical benefit. |
| Commands | Top-level commands and their descriptions in root help. |
| Subcommands | Subcommands and their descriptions in command-level help. |
| Options | Supported options and arguments, their meanings, accepted values, defaults and restrictions. |
| Prerequisites | Conditions specific to executing the command; do not repeat general installation or authentication prerequisites. |
| Failure Handling | Significant command-specific failure behavior not already explained elsewhere. |
| Exit Codes | Actual exit statuses and their meanings. |

Use Commands only at the root and Subcommands only at command level. Include neither in individual subcommand help. For a standalone utility, include only relevant sections.

### 11.2 Help Formatting

| Element | Standard |
|---|---|
| Section headings | Title case, without decorative separator lines. |
| Section spacing | One empty line between sections. |
| Heading spacing | One empty line after each heading. |
| Command descriptions | Align descriptions beside command or subcommand names; align continuation lines with the descriptions. |
| Option spacing | One empty line between option entries. |
| Indentation | Two spaces for section content, option names and bullet markers; four spaces for option descriptions and continuation lines of bullet text; six spaces for nested argument choices. Align continuations of default values with their value text. |
| Exit codes | Right-align numbers in one column and align descriptions in a separate column. |
| Output boundaries | One empty line before the first line and after the last line. |
| Product naming | Always use lowercase `arkkan`, including in headings, descriptions, documentation and output messages. |

Use uppercase placeholders for variable arguments, square brackets for optional elements, braces with comma-separated alternatives for a required choice, and a vertical bar for alternative forms where appropriate. Distinguish commands, subcommands, options and arguments consistently. Use `SUBCOMMAND` for a required subcommand placeholder; do not present a required element as optional. Wrap long descriptions and usage lines without obscuring the syntax. Include global options only on invocation forms that actually accept them.

### 11.3 Help Writing Standards

- Write from the perspective of a first-time user who has not read the source code. Explain the user's objective and practical benefit, not merely the internal action. Begin command and option descriptions with an action verb where appropriate; explain purpose before mechanism.
- Use precise, consistent technical terminology. Use the approved definitions for distinct terms, including default, active and selected profiles; do not use them interchangeably. Ensure names and descriptions are logically connected; do not introduce undefined terms or modes. Preserve approved terminology rather than substituting synonyms that change meaning.
- Keep end-user help deployment-independent. Do not assume particular environments, infrastructure or an operating model; describe supported capabilities. For developer utilities with an explicitly defined environment, describe the actual command contract.
- Make help sufficiently self-contained: include relevant contextual information, configuration paths and related commands where they help the user understand or use the command. Leave detailed installation, initial configuration and authentication procedures to the end-user guide or applicable developer guide. Avoid repeated generic prerequisites and implementation details that do not affect the user.
- Separate statements when combining purpose, restrictions or overrides would make them difficult to understand. Avoid redundant descriptions across sections.
- Describe applicable restrictions, option dependencies, significant side effects, destructive consequences and required confirmation explicitly.

For each option or argument, address the following elements in order where applicable. Omit elements that add no useful information.

| Element | Guidance |
|---|---|
| Purpose | Explain what the option or argument enables the user to accomplish. |
| Accepted values | Identify valid arguments, choices or formats. |
| Outcome | Explain the result when it is not evident from the purpose. |
| Consequences | Disclose destructive or significant side effects and any required confirmation. |
| Default | Explain what happens when the option is omitted. |

Show argument placeholders or allowed choices next to the option name. For choices requiring explanation, use an indented list. State defaults separately where applicable.

### 11.4 Help Behavior

- Support `-h` and `--help` at root, command and individual subcommand levels, and for standalone utilities. Provide relevant help at each level.
- Use `-v` and `--version` for version requests where supported by the approved contract.
- Provide help without requiring a configuration file, state file or database connection. Help and version requests must not perform operational work.
- Guide users to the next relevant help level, using the actual invocation syntax.

### 11.5 CLI Error Reporting

- Identify what failed and, where applicable, the offending setting or configuration file location. Provide concise, actionable corrective guidance supported by the command contract.
- For syntax errors, show a concise error and the relevant help command. Do not automatically print usage or full help.
- Distinguish configuration and other local failures from syntax errors. Do not report missing or invalid configuration as invalid command syntax or automatically display usage for these failures.
- Follow the applicable exit-code and output-stream contracts. Never disclose credentials, sensitive content or raw SQL diagnostics.

Help explains how to use commands; error messages identify failures and guide recovery. Detailed initial setup belongs in the applicable user or developer guide.

### 11.6 Reference Example

The following fictitious standalone utility illustrates formatting only. It is not an actual `arkkan` command or an approved interface contract. Adapt the sections, syntax, descriptions and exit codes to the actual utility; preserve the formatting, including output boundary blank lines.

```text

Usage

  example [--format {text,json}]
  example -h | --help

Purpose

  Display a summary of available records so you can review
  them or use the results in another program.

Options

  -h, --help
    Display help information.

  --format {text,json}
    Select the output format.

      text   Human-readable summary
      json   Machine-readable output

    Default: text.

Exit Codes

    0   Successful execution
    1   Execution failure
    2   Invalid arguments

```

For a command group, use the same formatting and align subcommand descriptions. For example, this excerpt illustrates hierarchy and continuation alignment only:

```text
Usage

  example record SUBCOMMAND [ARGS]

Subcommands

  list       List available records.
  export     Export records in a format suitable for
             processing by another program.

  Use example record SUBCOMMAND -h for subcommand help.
```

### 11.7 Inspection Criteria

Inspect the rendered help at every applicable level. Verify the actual syntax, command names, descriptions, accepted values, defaults, outcomes, restrictions, consequences and exit statuses against the approved requirements and implementation. Verify that a first-time user can understand why and how to use the command without reading its source code. Check section order, spacing, alignment, indentation, terminology, capitalization and output boundaries. Correct misleading, redundant or confusing information and formatting defects before delivery. Follow `TEST_STRATEGY.md` for automated testing and acceptance governance.
