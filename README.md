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

## Features

- Store immutable versions of reusable prompt resources and manage their lifecycle.
- Discover resource types, resource metadata and default versions.
- Retrieve content through the CLI or Python API using explicit selection policies.
- Manage resources using PostgreSQL-enforced administrator and reader permissions.
- Select named database connections independently of the current working directory.

## System Requirements

Python 3.12.10, PostgreSQL 18 and access to an initialized arkkan database.
The CLI and Python API have been validated on macOS. Linux runtime validation
remains pending. No Docker installation is required on a client connecting to
an existing database.

## Installation

From the source repository root, install the CLI into a pipx-managed environment
using Python 3.12.10 (pipx must already be installed):

```bash
pipx install --python python3.12 .
arkkan --version
```

Ensure the pipx executable directory is on `PATH`. To install the Python API
instead, use Python 3.12.10 in your consuming application's virtual environment
and run `python -m pip install /path/to/arkkan` using the source directory's path.
The package declares its runtime dependencies.

For repository-specific editable installations and the optional system-wide
installation utility, see [DEVELOPMENT.md](arkkan.wiki/DEVELOPMENT.md#development-setup).

## Configuration

Create the CLI configuration template:

```bash
arkkan config init
```

This creates `~/.config/arkkan/cli.config.toml` without overwriting an existing
file. The template contains a commented example and no selected default.
Edit it to define profiles for your actual database instances and accounts.
For example:

```toml
[profiles.reader]
host = "localhost"
port = 5432
database = "arkkan"
user = "arkkan_user"

[profiles.admin]
host = "localhost"
port = 5432
database = "arkkan"
user = "arkkan_admin"

[general]
default_profile = "reader"
```

The host and port are illustrative. Each profile requires `database` and `user`;
`host` defaults to a local socket and `port` to 5432. Profile names are user-defined.
The `[general]` table and default selection are optional. Edit the TOML file to
add, remove or change profiles. Never put passwords in this file.

Store credentials in the PostgreSQL password file (`~/.pgpass` by default,
or the path designated by `PGPASSFILE`). On macOS, restrict the file to your
account with `chmod 600 ~/.pgpass` (adjust the path if using a different file).
The entries use `host:port:database:user:password` format; use the actual
connection values and credentials provided by your database administrator.
Do not enter passwords as CLI arguments. The CLI isolates connection-target
settings from inherited libpq environment variables; it retains password-file
and transport settings. The Python API uses separate process configuration
as described below.

### Profile selection

| Command | Purpose |
|---|---|
| `arkkan config init` | Create the configuration template. |
| `arkkan profile list` | List profiles, connection details and active/default indicators. |
| `arkkan profile current` | Display the effective profile and its selection source. |
| `arkkan profile use PROFILE` | Persist an active profile. |
| `arkkan profile reset` | Clear the active selection and fall back to the configured default, if any. |
| `arkkan --profile PROFILE type list` | Override the selection for this operation only. |

Database operations choose the explicit override first, then the active profile,
then the configured default. Without any selection, they fail with guidance.
The active selection is stored in `~/.local/state/arkkan/cli.state.toml`;
manage it with the profile commands rather than editing it. Configuration and
profile commands operate locally without connecting. Put `--profile` before
`resource` or `type`; it does not persist the selection.

## Initialization

The database administrator must initialize the target before clients can use it.
For a locally provisioned repository environment, follow the verified target,
dry-run and apply procedure in [Application Database Initialization](arkkan.wiki/DEVELOPMENT.md#application-database-initialization).
The initializer creates application objects in an existing database; it does not
create the database or set login passwords. An authorized administrator must
configure role credentials separately (for example, with interactive `psql`
`\password`) before password-authenticated use. Clients of an existing initialized
instance do not need to run initialization.

## Getting Started

After configuring a profile and credentials, run:

```bash
arkkan profile list
arkkan profile current
arkkan type list
arkkan resource list -t task
```

If no profile is selected, run `arkkan profile use PROFILE` with a configured
profile name. An empty resource list is a valid result. Use `arkkan --help`
and command-specific `-h` for available syntax. Confirm the intended profile
before performing mutations.

## CLI Reference

Use the following commands to manage and retrieve resources and resource types.
The selected profile must point to an initialized database; PostgreSQL enforces
its account permissions.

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
and existing newlines; other commands print concise metadata or mutation confirmations. Human-readable
API errors go to standard error; JSON API errors go to standard output with
exit code 1. Success exits 0; syntax/local input errors exit 2. `-m` requires
`-v`; options belong to their own command. `-h` and `--help` work at each
implemented command level without connecting. `arkkan -v` and `arkkan --version`
also operate offline.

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

### Example resource lifecycle

With the example `admin` and `reader` profiles configured, choose an unused slug.
Run each command individually and inspect the result before continuing.

```bash
printf '%s\n' 'Example prompt' | arkkan --profile admin resource add cli-example v1 -t task -f - -s enabled_default
arkkan --profile reader resource get cli-example
arkkan --profile reader resource info cli-example -j
```

To remove only that example:

```bash
arkkan --profile admin resource state cli-example -v v1 -s disabled -F
arkkan --profile admin resource state cli-example -v v1 -s obsolete
arkkan --profile admin resource delete-version cli-example -v v1
arkkan --profile admin resource delete cli-example
```

Avoid global `resource cleanup` when removing a single example; it operates
across all resources in the selected database.

## Python API Reference

Install the package in your consuming application’s Python 3.12.10 virtual
environment as described in Installation. Run programs with that interpreter. All 17 public operations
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
`.env` automatically. The target database must already have the SQL API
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
response payloads and PostgreSQL selection policies.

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

See the CLI lifecycle example and Python API examples above.

## Security and Access Management

Use a reader account for discovery and retrieval, and an administrator account
for mutations. PostgreSQL enforces authorization; CLI profile names are not
roles and do not grant privileges. Keep password files private. Confirm the
target and account before writes. Do not use the database setup superuser for
routine application access.

## Backup and Recovery

Database backups and restoration are the responsibility of the database operator.
For the local development environment, see [the backup and restore procedure](arkkan.wiki/DEVELOPMENT.md#manual-development-database-backup-and-restore).

## Troubleshooting

| Symptom | Action |
|---|---|
| CLI not found | Check installation and `PATH`; run `arkkan --version`. |
| Configuration file missing | Run `arkkan config init`, then edit the template. |
| No profile selected | Run `arkkan profile list` and `arkkan profile use PROFILE`, or configure a default. |
| Unknown or stale profile | Check the TOML file; use an existing profile or reset the active selection. |
| Database connection failure | Check `arkkan profile current` (or the explicit override), server availability and matching password-file entries. |
| Database operation failed | Ask the administrator to verify installed API migrations and inputs. |
| Access denied | Select an account authorized for the operation. |
| Invalid arguments | Follow the command-specific help reference in the error message. |

Do not automatically retry a write after a commit or output failure: the change
may already have committed. Verify the outcome first.

