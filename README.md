# arkkan

## Document Scope

**Audience:** End users, system administrators and developers consuming the public API.

**Purpose:** Enable users to understand, install, configure and operate arkkan.

**Inclusions:** Product overview, system requirements, installation, configuration, initialization, CLI and Python API usage, examples and troubleshooting.

**Exclusions:** Internal architecture, development procedures, implementation plans, project status, test cases, test results, audit findings and development history.

## Overview

`arkkan` is a centralized repository for versioned prompt resources, designed
for authorized applications to discover and retrieve reusable prompt content.
Consuming applications assemble resources into prompts; `arkkan` does not
assemble prompts.

**Current status:** Phase 1, Stage 2 (Database Foundation) was accepted on
November 24, 2026. Stage 3 implements all 16 PostgreSQL API operations and their
role permissions and was accepted on November 25, 2026. See the
[Stage 3 execution report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE3.md) for validation
evidence. Stage 4 implements all 16 Python API functions and is ready for owner
acceptance. The [Stage 4 execution report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE4.md)
records successful coverage of all 677 tests across cumulative execution and a
targeted rerun, including the transient staging failure. Stage 4 acceptance is
deferred until the owner can validate through the CLI. Stage 5 WP1–WP3 provide
all 16 CLI operation mappings, including lifecycle changes and deletion. WP4
adds real executable validation in staging. WP5 cumulative regression passed
all 1,021 parameterized test executions at `44a10aa`. WP6 documentation closeout
is complete. Independent audit corrections for password diagnostics and Unicode
output are recorded in the Stage 5 report; owner acceptance remains pending.

For development setup and automated testing, see [DEVELOPMENT.md](arkkan.wiki/DEVELOPMENT.md).

## Features

## System Requirements

## Installation

## Configuration

## Initialization

## Getting Started

## CLI Reference

Use the following commands to manage and retrieve resources and resource types.

Install or refresh the executable from the project root in the existing virtual
environment:

```bash
.venv/bin/python -m pip install --no-deps --no-build-isolation -e .
.venv/bin/arkkan --help
```

For a new environment, first follow the [development setup](arkkan.wiki/DEVELOPMENT.md#development-setup)
to install the pinned build and runtime dependencies. Activate `.venv` to use
`arkkan` from `PATH`, or use its absolute executable path from another directory.
No system Python changes are needed.

The CLI uses the same process connection settings and protected password file
as the Python API below; it does not load `.env` automatically. Set `PGDATABASE`
and `PGUSER`, plus `PGHOST`, `PGPORT` and `PGPASSFILE` as needed. The target must
already be initialized. PostgreSQL enforces the selected role's permissions.
There is no password option or setup subcommand.

| Command | Purpose |
|---|---|
| `arkkan resource get SLUG` | Print default-version content. |
| `arkkan resource get SLUG -v VERSION` | Print the specified available version's content. |
| `arkkan resource get SLUG -v VERSION -m MODE` | Select with `strict`, `version_priority` or `default_priority`. |
| `arkkan resource list -t TYPE` | List resource metadata for a type. |
| `arkkan resource default SLUG` | Show the default version identifier. |
| `arkkan resource info SLUG` | Show metadata and all version states, without content. |
| `arkkan resource add SLUG VERSION` | Create a version; accepts `-t TYPE`, `-n NAME`, `-d DESCRIPTION`, `-f FILE`, `-i VERSION_INFO`, `-s STATE`. |
| `arkkan resource update SLUG` | Set or clear resource/version metadata as described below. |
| `arkkan type list` | List all resource types in slug order, showing system status and descriptions. |
| `arkkan type add TYPE` | Create a custom type; optional `-d DESCRIPTION`. |
| `arkkan type update TYPE` | Supply exactly one of `-d DESCRIPTION` or `--clear-description`. |
| `arkkan type delete TYPE` | Delete an unused custom type. |
| `arkkan resource delete-version SLUG -v VERSION` | Delete one obsolete version, keeping the resource. |
| `arkkan resource delete-obsolete SLUG` | Delete all obsolete versions of a resource, keeping its definition. |
| `arkkan resource cleanup` | Delete obsolete versions across all resources, keeping definitions. |
| `arkkan resource delete SLUG` | Delete an empty resource or one whose versions are all obsolete. |
| `arkkan resource state SLUG -v VERSION -s STATE` | Change one version's state; optional `-F` allows default removal without replacement. |
| `arkkan resource state-all SLUG -s STATE` | Change all versions atomically. |
| `arkkan resource state-matching SLUG -g STATE -s STATE` | Change versions matching source state `-g` to target state `-s`, atomically. |

Append `-j` to any available operational command for the complete API response
JSON. Without it, `resource get` writes only content, preserving empty content
and existing newlines; other commands print concise metadata. Human-readable
API errors go to standard error; JSON API errors go to standard output with
exit code 1. Success exits 0; syntax/local input errors exit 2. `-m` requires
`-v`; options belong to their own command. `-h` and `--help` work at each
implemented command level without connecting.

CLI output uses UTF-8, including redirected content, JSON, metadata and errors,
regardless of `PYTHONIOENCODING`. Rejected `--password VALUE` and
`--password=VALUE` arguments are never echoed in parser diagnostics; use a
protected password file. Output write/flush failures return 2 with a safe stderr
diagnostic when stderr is usable. Output can be partial, and a database mutation
may already have committed: verify its outcome before retrying.

Creation and updates require an administrator account. For `resource add`, `-t`
is required for a new resource and optional for an existing one; PostgreSQL
validates type matching. `-n` and `-d` apply only to a new resource definition.
The default state is `disabled`; a disabled version cannot be retrieved. New
versions may also use `enabled` or `enabled_default`, subject to database policies.
Omitted `-f` supplies empty content. `-f FILE` reads the complete UTF-8 file;
`-f -` reads UTF-8 standard input. Neither changes source files or normalizes
newlines. Unreadable input and invalid UTF-8 exit 2 before calling the API.

For `resource update`, use `-n NAME`, `-d DESCRIPTION` and `-i VERSION_INFO`.
Use `--clear-name`, `--clear-description` or `--clear-info` to clear the
corresponding field. Each clear option conflicts with its setter. Omitted fields
remain unchanged; an empty string is stored as empty, not null. `-v VERSION`
is required exactly when using `-i` or `--clear-info`. Supply at least one update.
Content is immutable; create another version to change it.

Lifecycle and deletion commands require administrator permissions. PostgreSQL
checks transitions, default preservation and deletion eligibility. `-F` is valid
only on `resource state`; it permits removing a default without replacement and
does not bypass other lifecycle rules. Bulk state commands have no force option.
Counts of zero are successful results for bulk changes and obsolete-version cleanup.
Deleting the last version keeps its resource definition; use `resource delete`
to remove an eligible definition explicitly. Protected or referenced types cannot
be deleted.

Examples below write to the configured database; choose the intended target
and administrator credentials first. They are usage examples, not recorded test runs.

```bash
arkkan resource add example v1 -t task -f prompt.txt -s enabled_default
arkkan resource update example -d ''
arkkan resource update example --clear-description
arkkan resource update example -v v1 -i 'Initial version'
arkkan type list
arkkan type add custom -d 'Custom resources'
arkkan type update custom --clear-description
```

WP1–WP3 have local unit coverage; WP1 also verifies executable installation.
WP4 exercises real CLI database workflows, permissions and password-file use;
see the [Stage 5 execution report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE5.md).

### Manual CLI validation

Use the development database for owner testing. First follow
[Application Database Initialization](arkkan.wiki/DEVELOPMENT.md#application-database-initialization):
verify the target, review the dry run, and apply pending migrations deliberately.
Provisioning alone creates the environment identity, not the application tables.
Initialization creates login roles without passwords; a privileged operator must
set their passwords separately (for example, with interactive `psql` `\password`)
and maintain matching entries in the protected client password file. Reuse existing
credentials when already configured. Do not use the setup superuser for CLI testing.

After initialization, use a separate shell from setup commands. For the documented
local development instance, run from the repository root and select the target
and existing password file:

```bash
export PGHOST=localhost PGPORT=5441 PGDATABASE=arkkan_dev
export PGUSER=arkkan_admin
export PGPASSFILE="$HOME/.pgpass"
source .venv/bin/activate
arkkan resource list -t task -j
```

Adjust the password-file path to your existing file; it needs matching entries for
both `arkkan_admin` and `arkkan_user`, with permissions `0600`. The initial list
should succeed even when empty. Connection failures require checking the selected
target and credentials. If authentication succeeds but API calls fail, review
the initialization dry run and role permissions.

The following walkthrough writes one resource. Choose an unused slug; these examples
use `cli-review-example`. Run commands individually and inspect each result before
continuing. They are suggested manual checks, not additional execution evidence.

```bash
printf '%s\n' 'Example prompt' | arkkan resource add cli-review-example v1 -t task -f - -s enabled_default
arkkan resource get cli-review-example
arkkan resource info cli-review-example -j
arkkan resource update cli-review-example -d ''
arkkan resource update cli-review-example --clear-description
arkkan resource info cli-review-example -j
PGUSER=arkkan_user arkkan resource get cli-review-example -v v1
PGUSER=arkkan_user arkkan resource update cli-review-example -d denied
```

The reads should return the supplied content; metadata should show the description
cleared to null. The reader update should fail with exit code 1 and leave metadata
unchanged. Inspect `echo $?` immediately after a command to see its exit code.
For local rejection, `arkkan resource get cli-review-example -m strict` should
exit 2 because `-v` is missing, without connecting.

To remove only this example, return to the administrator shell and run:

```bash
arkkan resource state cli-review-example -v v1 -s disabled -F
arkkan resource state cli-review-example -v v1 -s obsolete
arkkan resource delete-version cli-review-example -v v1
arkkan resource info cli-review-example -j
arkkan resource delete cli-review-example
```

The info command should show the retained definition with no versions, before the
last command removes it. Avoid global `resource cleanup` for this walkthrough:
it acts on obsolete versions across the database. For automated validation of
all work packages, follow the [cumulative staging recipe](arkkan.wiki/DEVELOPMENT.md#stage-5-cumulative-validation).
Automated tests reset staging application data and must not overlap manual testing.

## Python API Reference

Install the package in the project virtual environment using the
[development setup](arkkan.wiki/DEVELOPMENT.md#development-setup). Run consuming
Python programs with that environment's interpreter. All 17 public operations
are exported from `arkkan`; underscore-prefixed modules are internal.

The read functions are:

```python
from arkkan import (
    get_resource_content,
    get_resource_info,
    get_resource_version_default,
    list_resource_types,
    list_resources_matching_type,
)

response = get_resource_content("example")  # Default version only.
response = get_resource_content("example", "v1")  # Strict version lookup.
response = get_resource_content("example", "v1", "version_priority")
```

Set `PGDATABASE` and `PGUSER` in the process environment, with `PGHOST`, `PGPORT`
and `PGPASSFILE` as needed. Use an authorized `arkkan_user` or `arkkan_admin`
account and its protected client password file. The Python API does not load
`.env` automatically. The target database must already have the Stage 3 SQL API
initialized; importing the package does not initialize or connect to it.

Functions return the decoded common JSON response defined in
[Technical Requirements](arkkan.wiki/TECHNICAL_REQ.md#common-api-contracts).
Check `response["result"]` before accessing `response["data"]`; errors include
`reason`. Content retrieval also accepts `strict` and `default_priority` modes.
Omitting `version` selects the default; explicitly passing `None` is invalid.
Supplying `mode` requires `version`. Slugs and versions are passed unchanged.
Unsupported Python argument types return an error response; malformed Python
call signatures (missing, extra, duplicate or unknown arguments) raise `TypeError`.
Each call owns its connection and transaction; calls cannot be grouped into a
caller-managed transaction. A successful mutation commits before returning;
rejected operations roll back. A commit failure can leave the outcome uncertain:
verify the database state before retrying. There is no automatic retry.

```python
response = get_resource_info("example")
if response["result"] == "success":
    metadata = response["data"]
else:
    reason = response["reason"]  # Safe diagnostic; decide how the caller handles it.
```

`get_resource_info(slug)` returns metadata and all version states without content;
`get_resource_version_default(slug)` identifies the default version;
`list_resources_matching_type(type_slug)` returns resource metadata for a type,
including resources with no versions. `list_resource_types()` returns all registered
resource types in slug order with their stored descriptions and system-type flags.
See the technical requirements for full
response payloads and PostgreSQL selection policies. See
[the Stage 4 report](arkkan.wiki/TEST_EXECUTION_PHASE1_STAGE4.md) for validation results and revisions.

Resource and resource-type administration functions are also exported from
`arkkan` and require `arkkan_admin` permissions, enforced by PostgreSQL:

```python
from arkkan import (
    add_resource, update_resource,
    add_resource_type, update_resource_type, delete_resource_type,
)

response = add_resource("example", "v1", type_slug="task", content="Prompt text")
response = update_resource("example", {"description": None})
response = update_resource("example", {"version_info": "Revised"}, version="v1")
```

`add_resource` defaults to empty content and the `disabled` state. Supply a type
for a new resource; PostgreSQL validates existing resources and type matching.
`update_resource` takes a dictionary of string keys and string/null values:
omitted fields remain unchanged, `None` clears a field, and `""` stores an empty
string. Supply `version` when changing `version_info`; PostgreSQL rejects unknown
keys, empty changes and invalid version combinations. The caller's dictionary is
not modified. `add_resource_type(slug, description=None)` creates a custom type;
`update_resource_type(slug, description)` sets or clears its description;
`delete_resource_type(slug)` requests deletion of an unused custom type.

The complete resource creation signature is
`add_resource(slug, version, type_slug=None, name=None, description=None, content="", version_info=None, state="disabled")`.
The metadata update signature is `update_resource(slug, changes, version=None)`.
Content is immutable; create a new version to change it. New disabled versions
must be enabled before content retrieval; default-only retrieval requires an
`enabled_default` version. Changing metadata does not change availability.

These functions use the same configuration and response/error conventions as
reads. They call the existing SQL API; protected-type, immutability and lifecycle
rules are enforced there.

Lifecycle and deletion functions use the same response conventions and require
`arkkan_admin` permissions:

| Function | Purpose |
|---|---|
| `set_resource_state(slug, version, target_state, force=False)` | Change one version; force permits default removal without replacement only. |
| `set_resource_state_all(slug, target_state)` | Change every version atomically, subject to transition and default policies. |
| `set_resource_state_all_with_guard(slug, source_state, target_state)` | Change versions matching the source state atomically. |
| `delete_resource_version(slug, version)` | Delete one obsolete version, keeping its resource. |
| `delete_resource_version_all(slug)` | Delete a resource's obsolete versions, keeping its definition. |
| `clean_up()` | Delete obsolete versions across all resources, keeping definitions. |
| `delete_resource(slug)` | Delete a resource only if empty or all its versions are obsolete. |

Import these functions from `arkkan`. Bulk state changes have no force option.
Supply an actual boolean for `force`, not a string or integer. Explicit `None`
is passed as SQL NULL and rejected by PostgreSQL. PostgreSQL enforces lifecycle,
default-preservation and deletion rules; these wrappers do not duplicate them.

## Examples

## Security and Access Management

## Backup and Recovery

## Troubleshooting
