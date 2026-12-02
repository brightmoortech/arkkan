# arkkan Development Guide

## Document Scope

**Audience:** Software developers and LLM agents.

**Purpose:** Enable developers to establish, manage and operate the arkkan development and staging environments efficiently.

**Inclusions:** Repository setup, prerequisites, environment configuration, dependency installation, database provisioning, development workflows, test execution, environment management tools, command examples, troubleshooting and a Quick Reference section near the beginning covering commonly used developer commands and their purposes.

**Exclusions:** End-user operating instructions, software requirements, architectural specifications, coding standards, test strategy, test case definitions, test results and project status.

## Mandatory Rules

**Modify source code only in development.** Use staging to validate a specific committed Git revision. Do not edit source files in staging or discard existing changes to prepare a checkout.

**Never bypass environment verification or test safety controls.** Run automated database tests only against the independently verified staging instance. Do not run concurrent database suites or retain valuable data in staging. Follow [Test Strategy](TEST_STRATEGY.md).

**Never delete persistent storage, overwrite credentials or modify unrelated infrastructure to resolve a setup or test failure.** The only staging storage deletion described in this guide is the explicitly authorized and interactively confirmed `stage.py --rebuild` operation. Stop and investigate if the intended target cannot be verified.

Use the selected checkout's own Python environment and configuration. Protect credentials, prompt content and test evidence. If an operation fails, inspect its diagnostics before retrying; never proceed by weakening safety controls.

## Quick Reference

Run commands from the indicated checkout's repository root unless stated otherwise. Use the local `.venv` interpreter and executable rather than a system-wide installation for development and validation. Detailed prerequisites and procedures follow below.

| Activity | Checkout | Command |
|---|---|---|
| Set up Python and run unit tests | Either | `./scripts/bootstrap.sh` |
| Set up Python without running tests | Either | `./scripts/bootstrap.sh --skip-tests` |
| Refresh the editable package and entry points after metadata changes | Either | `.venv/bin/python -m pip install --no-deps --no-build-isolation -e .` |
| Provision or start PostgreSQL | Either | `.venv/bin/python scripts/manage_environment.py setup` |
| Verify the environment without changes | Either | `.venv/bin/python scripts/manage_environment.py check` |
| Inspect pending database migrations without changes | Either | `.venv/bin/python scripts/init_db.py --check` |
| Initialize or update the verified application database | Either | `.venv/bin/python scripts/init_db.py --apply` |
| Prepare staging at a committed revision | Development | `.venv/bin/python scripts/stage.py --revision REVISION` |
| Prepare staging and run all suites | Development | `.venv/bin/python scripts/stage.py --suite all` |
| Prepare staging and run one suite | Development | `.venv/bin/python scripts/stage.py --suite integration` |
| Run unit tests directly | Either | `.venv/bin/python -m pytest tests/unit -v` |
| Run integration tests directly | Staging | `.venv/bin/python -m pytest tests/integration -v --durations=10` |
| Run end-to-end tests directly | Staging | `.venv/bin/python -m pytest tests/e2e -v --durations=10` |
| Inspect CLI help without database access | Either | `.venv/bin/arkkan -h` |
| Install or reinstall the separate system-wide CLI | Development | `bash scripts/install_arkkan.sh` |

Replace `REVISION` with a commit, branch or tag. `stage.py` defaults to `origin/main` when no revision is specified. For direct database test execution, verify staging first and ensure no other staging operation is running. See [Automated Tests](#automated-tests). For destructive staging rebuilds, consult [Staging orchestration utility](#staging-orchestration-utility); do not use rebuild as a routine preparation step.

## Development Setup

### Repository checkouts

Maintain two independent Git checkouts of the same repository: `develop/arkkan/` for source changes and `stage/arkkan/` for validation. Use the same configured `origin` URL for both. If creating the local checkouts for the first time, clone the repository separately into those directories under the chosen workspace root; do not overwrite an existing checkout. Keep each checkout's `.env`, `.venv` and external PostgreSQL storage independent. See [Technical Requirements](TECHNICAL_REQ.md) for the environment architecture.

### Bootstrap

Use Python 3.12.10 on macOS for Phase 1. From the repository root, run:

```bash
./scripts/bootstrap.sh
```

The bootstrap script creates or reuses `.venv`, verifies its Python version,
installs pinned dependencies, installs the package in editable mode, checks
installed dependency compatibility, and runs the unit tests. Recreate
virtual environments locally rather than copying them between machines.

Python is pinned in `.python-version` and `pyproject.toml`. Installation tools
are pinned in `requirements-bootstrap.txt`, runtime dependencies in
`requirements-runtime.txt`, and test dependencies in `requirements.txt`.
The PostgreSQL driver uses Psycopg 3 with the binary distribution.
These pins identify package versions; they do not guarantee
an offline or byte-identical build.

### Separate installations

Each checkout has its own `.venv` and editable `arkkan` installation. The development installation references the development `src/arkkan/` directory; the staging installation references staging's `src/arkkan/` directory. Changes to development source do not change the staging installation. Staging uses the source of the selected committed revision.

Dependencies are installed normally. Editable installation registers the local package and its CLI entry point without copying the package source into the virtual environment. Keep the corresponding source directory available. Rerun bootstrap when dependency manifests change. To refresh package metadata and CLI entry points using the already installed pinned dependencies, run from the appropriate checkout:

```bash
.venv/bin/python -m pip install --no-deps --no-build-isolation -e .
```

### Optional system-wide CLI installation

For a separate normal (non-editable) CLI installation from development, use the developer installation utility. Run as your normal user with sudo access; pipx and Python 3.12.10 must be installed. The utility expects the source at `~/development/develop/arkkan` and the global executable at `/usr/local/bin/arkkan`.

```bash
bash scripts/install_arkkan.sh --help
bash scripts/install_arkkan.sh
```

Review the installation or reinstallation prompt before confirming. The utility preserves user configuration, profile state and password files. Rerun it when you want the system-wide package to reflect source changes. Use `.venv/bin/arkkan` instead of the global executable for checkout-specific validation. End-user CLI setup and operation belong in [README.md](../README.md).

## Configuration

[`.env.example`](../.env.example) is the shared configuration template. Each
checkout has its own ignored `.env` file. For local provisioning, use literal
`KEY=VALUE` assignments with full-line comments; do not use shell commands,
quotes, interpolation or inline comments. Provisioning requires explicit
connection and infrastructure settings. Paths can be absolute, checkout-relative
or start with `~/`; the provisioning configuration validator resolves them.

The shared [Compose definition](../compose.yaml) pins PostgreSQL 18.7 and binds
external persistent storage to `/var/lib/postgresql`. Development and staging
use independent Compose projects, containers and data directories as specified
in Technical Requirements, under Environment Architecture and Data Architecture.
Provision each PostgreSQL instance through the environment management utility
below. Application database initialization is a separate operation, described
under Application Database Initialization.

For direct Python API connections, the configuration code uses standard
libpq process environment variables. `PGDATABASE` and `PGUSER` are required;
optional values follow libpq defaults when omitted. The resource API configuration helper does not
load `.env` automatically. The provisioning configuration validator does not
open a database connection or alter any files. The CLI instead resolves named
connection profiles from `~/.config/arkkan/cli.config.toml`, with selection state
in `~/.local/state/arkkan/cli.state.toml`. These files do not change provisioning or direct Python API configuration. Use `.venv/bin/arkkan config init -h` and `.venv/bin/arkkan profile -h` for configuration and selection guidance. End-user setup instructions belong in [README.md](../README.md).

## PostgreSQL Environment Provisioning

### Local configuration and credentials

Use the development checkout for changes and a separate staging checkout of a
committed revision for validation. Bootstrap each checkout independently. If `.env` does not already exist, copy `.env.example` to `.env`, then supply values for that environment. Never overwrite an existing local configuration. The environment architecture is defined in [Technical Requirements](TECHNICAL_REQ.md).
The following non-secret values describe the local configuration;
ports and paths remain configurable, not application defaults.

| Setting | Development | Staging |
|---|---|---|
| `ARKKAN_ENVIRONMENT` | `development` | `staging` |
| `COMPOSE_PROJECT_NAME` | `arkkan_develop` | `arkkan_stage` |
| `POSTGRES_CONTAINER_NAME` | `arkkan-db-dev` | `arkkan-db-test` |
| `PGHOST` | `localhost` | `localhost` |
| `PGPORT` | `5441` | `5442` |
| `PGDATABASE` | `arkkan_dev` | `arkkan_test` |
| `PGUSER` | `postgres` | `postgres` |
| `PGPASSFILE` | `~/.pgpass` | `~/.pgpass` |
| `POSTGRES_DATA_DIR` | `~/development/data/arkkan/develop/postgres` | `~/development/data/arkkan/stage/postgres` |
| `POSTGRES_PASSWORD_FILE` | `~/development/data/arkkan/develop/secrets/postgres_password` | `~/development/data/arkkan/stage/secrets/postgres_password` |

Adjust the workspace root, ports, and credential paths for other machines.
Choose the initial PostgreSQL superuser name through `PGUSER`; it is not fixed
by `arkkan`. Stopped Docker containers retain their configured port mappings. The utility
treats those mappings as conflicts even if no process is listening. Do not
remove or reconfigure unrelated infrastructure to resolve a conflict.

The operator supplies two separate credential files outside the repository
checkout and PostgreSQL storage, each with permissions `0600`. Use a single-line password
(with Unix line endings if a newline is present) in the provisioning file and
the corresponding libpq entry in the client password file (`PGPASSFILE`, or
`~/.pgpass` by default). Reuse existing valid credential files; the utility
never creates, changes or synchronizes credentials.

The client password file uses the following format:

```text
host:port:database:user:password
```

Replace the field names with the actual connection values and password. The
local development and staging entries have the following form (replace each
placeholder with its corresponding provisioning password):

```text
localhost:5441:arkkan_dev:postgres:<development_password>
localhost:5442:arkkan_test:postgres:<staging_password>
```

Preserve unrelated entries; the first matching client password-file entry
is used, including wildcard entries. Escape literal colons and backslashes
in password-file fields with a backslash. Set both credential files to
permissions `0600` using `chmod 600` on the respective files. Do not put passwords in `.env`, shell commands, or Git.
On initial provisioning, the passwords must match for each environment.
Changing the provisioning file does not change a stored database password.

Set `POSTGRES_DATA_DIR` to the approved external storage location for the
selected environment, not a directory inside the checkout. Use the designated
Compose project, container, port, database and environment identity in `.env`.
The provisioning utility reads the local file directly without sourcing it as
shell code. Do not set additional libpq environment variables such as
`PGPASSWORD` or `PGSERVICE` for these operations. Select a local Docker context;
remote Docker endpoints are not supported by this local provisioning utility.

### Provision and verify

With Docker Desktop running, execute from the configured checkout after
supplying `.env`, even if the credential files do not yet exist:

```bash
.venv/bin/python scripts/manage_environment.py setup
```

The `setup` command validates paths and checks for infrastructure conflicts
before creating missing PostgreSQL storage and credential-parent directories. Existing
valid directories are reused without changing their permissions. If credentials
are missing, `setup` reports the required file paths and permissions and stops
without starting a container or initializing a database. The current utility
labels this expected first-time prerequisite as `[ERROR]`. Supply the missing
provisioning password file and ensure the matching client password-file entry
is present as described above, even if that client file already exists. Then
rerun `setup`. No manual directory or container creation is required.

Before starting PostgreSQL, `setup` checks the driver and client password-file
entry. For a new database, it verifies that the initial passwords match before
starting the container. It creates or starts the designated container as needed
and verifies password-file SCRAM authentication.

`setup` establishes the immutable environment identity only when provisioning
new empty storage. For an existing cluster, it verifies the stored identity and
uses the current client credential without requiring it to match the original
provisioning password. After `setup` succeeds, verify the environment:

```bash
.venv/bin/python scripts/manage_environment.py check
```

The `check` command verifies the running instance and stored identity without
provisioning or modifying data. Both commands can be rerun against a valid
environment. Neither command deletes containers, persistent storage or
credentials, or modifies credential file permissions.

If provisioning fails, inspect the reported error before taking further action.
An existing cluster with a missing or mismatched identity is rejected, including
when a first provisioning attempt created storage but did not establish the
identity. Do not delete storage or relabel an existing database to bypass this
check. The utility does not perform recovery or password rotation.

### Staging validation

Prepare the staging checkout at the committed development revision. For an
existing clean staging checkout, run `git fetch origin` followed by
`git switch --detach <commit>` (replace `<commit>` with the revision selected
for validation). Confirm the revision and clean working tree using
`git log -1 --oneline` and `git status --short --branch`. Do not use `git pull`
to advance a pinned staging revision. Bootstrap independently, supply its own
`.env`, follow the same `setup` and credential provisioning sequence, then
run `check` before the database test suite. Do not modify source files in
staging.

### Staging orchestration utility

Run from the bootstrapped development checkout, with Docker Desktop running and an existing separate `stage/arkkan` Git checkout configured with its own `.env` and external credential files. Both checkouts must use the same configured `origin` URL. The utility fetches the remote, deploys an exact detached revision, refreshes the staged editable installation, verifies PostgreSQL and initializes the application database. It does not reset or clean the checkout: if it is not clean, prepare a clean staging checkout first.

```bash
.venv/bin/python scripts/stage.py --help
.venv/bin/python scripts/stage.py --version
.venv/bin/python scripts/stage.py
.venv/bin/python scripts/stage.py --suite all
.venv/bin/python scripts/stage.py --revision v1.0 --suite unit
.venv/bin/python scripts/stage.py --suite integration
.venv/bin/python scripts/stage.py --suite e2e
```

Preparation alone is the default. Use `--suite all` for all three suites or `--suite unit`, `--suite integration` or `--suite e2e` for one suite. Replace `v1.0` with an available commit, branch or tag. Use `--stage-dir` to specify an alternate staging checkout that follows the `stage/arkkan` directory convention.

The development bootstrap runs with `--skip-tests --project-root` targeting staging. The selected revision supplies the dependency manifests, package, environment manager, database initializer and tests. Older revisions without compatible provisioning and test contracts are not guaranteed to work.

Both normal and rebuild modes run `scripts/init_db.py --apply` after PostgreSQL verification. Normal mode preserves existing data and applies pending migrations; rebuild initializes fresh storage. Initialization failure prevents testing. Test fixtures manage their own setup and cleanup, so the database state after testing need not match its initialized state.

`--rebuild` is an explicit operator action, not a test or cleanup operation:

```bash
.venv/bin/python scripts/stage.py --rebuild --suite all
```

**Warning:** Rebuild permanently deletes verified staging PostgreSQL storage and retains no backup. It checks the actual staging database identity and container, requires typing `DELETE STAGING` at an interactive terminal, revalidates the target and deletes only the verified cluster directory. It refuses symlinked, nonstandard or overlapping storage, unreadable identity and changed targets. If no existing staging storage or container is present, normal fresh provisioning is sufficient. It does not delete credentials. A failed or partially interrupted rebuild requires operator inspection; there is no force option or automatic recovery. Do not run manual database operations, tests or repository changes concurrently with staging orchestration.

Execution logs are mode `0600`, named with UTC timestamp, resolved commit prefix and a unique suffix, under `~/development/logs/arkkan/stage/` by default. Override with `--log-dir` outside repositories and PostgreSQL storage. Logging begins once the requested revision has been resolved; failures before that point are reported in the terminal. The utility records command results and JUnit case counts, treats failures, skips and missing evidence as unsuccessful, and checks staging before each selected suite. Exit codes: 0 success for the requested scope, 1 failure or rebuild declined, 2 invalid arguments, 130 interrupted. Preparation-only success is not test acceptance.

## Application Database Initialization

Use the development instance for normal development operations. The staging utility initializes staging automatically; when preparing staging manually, apply the same initialization procedure in its own checkout. Verify the intended environment with `manage_environment.py check` before running the initializer.

From the configured checkout, run:

```bash
.venv/bin/python scripts/init_db.py
```

This is a dry run, equivalent to `--check`. It checks PostgreSQL compatibility,
superuser privileges, local environment identity, and all ordered migration
steps without writing to the database. Review the target and the `PENDING`
and `UNCHANGED` results. Apply only after verifying the intended target and reviewing the plan:

```bash
.venv/bin/python scripts/init_db.py --apply
```

The utility reads the checkout's existing `.env` and its configured client
password file. Do not create new credentials for initialization. For operation
without a local `.env`, supply the standard libpq process environment settings
and protected client password file; the target database must already exist.
Never supply passwords on the command line. Conflicting process connection
settings are rejected when `.env` is present.

For migration development, inspect the ordered SQL files in [`sql/migrations/`](../sql/migrations/) and their checks and actions in [`_db_migrations.py`](../src/arkkan/_db_migrations.py). The shared workflow is in [`_migration_workflow.py`](../src/arkkan/_migration_workflow.py); connection prerequisites are in [`_initialization_connection.py`](../src/arkkan/_initialization_connection.py). Follow the approved initialization contract in [Technical Requirements](TECHNICAL_REQ.md).

`--apply` reuses compliant objects and commits each successfully verified
step. It stops on conflicting definitions instead of replacing them. Existing
seed descriptions and role credentials are preserved. After failure, inspect
the reported step and run the dry run again before retrying. Previously
committed steps remain; do not assume an interrupted commit succeeded or failed.
The application roles are created without passwords; the operator sets their
passwords separately before password-authenticated API or CLI use. The script
does not create databases, provision containers, or modify environment identity.

## Manual Development Database Backup and Restore

This procedure creates a logical backup of the entire development database and
restores it to a new, separate recovery database on the verified development
PostgreSQL instance. It does not replace the active database, restore cluster-wide
roles or passwords, or change the configured environment identity. The recovery
database is an inspection copy, not a provisioned application or staging target.
The procedure uses the PostgreSQL 18 client tools already in the pinned image.
The commands below use the validated local development configuration; adjust
only after verifying the corresponding environment settings.

### Back up

From the development checkout, stop application writes for the duration of the
backup and comparison. Verify the environment before proceeding:

```bash
.venv/bin/python scripts/manage_environment.py check
```

If any command fails, stop and inspect the error before proceeding. Use the
local Docker context. The examples use the container's local Unix socket as
its operating-system `postgres` user and the configured database superuser.
If local authentication is unavailable, stop; do not weaken authentication or
change credentials to execute a backup.

Run the following in your shell (use a fresh timestamped filename):

```bash
umask 077
backup_dir="$HOME/development/data/arkkan/develop/backups"
mkdir -p "$backup_dir"
chmod 700 "$backup_dir"
backup="$backup_dir/arkkan_dev_$(date +%Y%m%d_%H%M%S).dump"
```

Confirm the file does not already exist. The subshell below refuses to overwrite
an existing archive. It uses no terminal allocation, preserving the binary dump.

```bash
(set -C; docker exec -u postgres arkkan-db-dev \
    pg_dump --no-password -U postgres -d arkkan_dev --format=custom > "$backup")
```

Only if the command succeeds, inspect the archive catalog:

```bash
docker exec -i -u postgres arkkan-db-dev pg_restore --list < "$backup"
```

A catalog listing is not proof of recoverability. Do not use a partial archive
from a failed backup. Keep backups outside Git and the PostgreSQL data directory;
protect them as sensitive prompt data. This database-level dump does not contain
cluster-wide role definitions, role passwords, host configuration, or credential
files. Recovery onto a different cluster requires separate role and infrastructure
preparation and is outside this local procedure.

### Restore and verify

Use the same shell session and the verified development container. Create a new
empty database using `template0`; the name must not already exist. If creation
fails, stop rather than reusing an existing database. The roles referenced by
this dump already exist on the source cluster.

```bash
docker exec -u postgres arkkan-db-dev createdb --no-password \
    -U postgres --maintenance-db=arkkan_dev --template=template0 \
    arkkan_dev_recovery
```

Restore only into the new recovery database. Do not use `--clean` or `--create`.
The restore is atomic; on failure the new database remains and requires operator
inspection before any retry.

```bash
docker exec -i -u postgres arkkan-db-dev pg_restore --no-password \
    -U postgres -d arkkan_dev_recovery --exit-on-error \
    --single-transaction < "$backup"
```

Inspect both databases using these read-only queries. In each, verify the
`development` identity, three application tables, row counts and the protected
seed slugs. Compare results with writes still stopped; also inspect representative
resource metadata and content if present, without publishing sensitive data.

```bash
(
for db in arkkan_dev arkkan_dev_recovery; do
    docker exec -u postgres arkkan-db-dev psql -X --no-password \
        -U postgres -d "$db" -v ON_ERROR_STOP=1 \
        -c 'SELECT current_database(), environment_type FROM arkkan_env.environment_identity;' \
        -c 'SELECT count(*) FROM arkkan.resource_types;' \
        -c 'SELECT count(*) FROM arkkan.resource_definitions;' \
        -c 'SELECT count(*) FROM arkkan.resource_versions;' \
        -c 'SELECT slug, is_system FROM arkkan.resource_types ORDER BY slug;' || exit 1
done
)
```

If either query sequence fails, stop and inspect before proceeding. Verify the
original environment and its application initialization from the development
checkout:

```bash
.venv/bin/python scripts/manage_environment.py check
.venv/bin/python scripts/init_db.py
```

Expect a successful environment check and all installed migration steps
`UNCHANGED`.
Record the backup and restore exit status and comparison outcome. Resume
application writes only after verification. Keep the recovery database separate:
never point `.env`, initialization, or automated tests at it. Its copied identity
is not independent provisioning evidence. Any eventual removal of the recovery
copy is a separate, explicit operator action after verifying its name and target;
this procedure does not drop any database. Retain the original backup according
to operator needs. For production recovery requirements, consult [Technical Requirements](TECHNICAL_REQ.md).

## Automated Tests

Follow [Test Strategy](TEST_STRATEGY.md) for the mandatory testing rules and [Test Specification](TEST_SPECIFICATION.md) for individual cases. This section describes how to run tests, not their expected or historical results.

### Unit tests

Run from development or staging. PostgreSQL does not need to be running:

```bash
.venv/bin/python -m pytest tests/unit -v
```

Bootstrap runs the unit suite by default. For a focused CLI regression, run:

```bash
.venv/bin/python -m pytest tests/unit/test_cli.py tests/unit/test_cli_write.py tests/unit/test_cli_lifecycle.py tests/unit/test_cli_profiles.py -v
```

### Integration and end-to-end tests

Use the staging orchestration utility from development to prepare the selected committed revision, initialize the database and run the requested suites. For a repeat or focused run directly from an already prepared staging checkout, confirm the revision and clean working tree. Do not change source files or run database operations concurrently with the tests. Verify the environment before and after testing:

```bash
.venv/bin/python scripts/manage_environment.py check
.venv/bin/python -m pytest tests/integration -v --durations=10
.venv/bin/python scripts/manage_environment.py check
```

Run the end-to-end suite separately if required:

```bash
.venv/bin/python scripts/manage_environment.py check
.venv/bin/python -m pytest tests/e2e -v --durations=10
.venv/bin/python scripts/manage_environment.py check
```

For focused Python API integration validation:

```bash
.venv/bin/python -m pytest tests/integration/test_python_api.py -v
```

Apply the same staging verification and isolation procedures to focused database tests. The test harness establishes and resets application objects, roles and test data independently of other tests. The stored environment identity and persistent storage are preserved. A database test run may leave staging without initialized application objects; prepare it again before manual verification. Never use staging for data that must be retained.

### Complete regression and evidence

Prefer `stage.py --suite all` from development for repeatable validation and automatic execution logging. To run all suites directly from an already prepared staging checkout, record its Git revision, verify the target, and choose a new report filename outside the repository:

```bash
.venv/bin/python scripts/manage_environment.py check
.venv/bin/python -m pytest tests/unit tests/integration tests/e2e -v --durations=10 --junitxml=/private/tmp/arkkan-validation.xml
.venv/bin/python scripts/manage_environment.py check
```

Run each command only after the previous one succeeds. If testing fails or is interrupted, retain the output, inspect the failure and verify the staging environment before another run. Do not mistake an incomplete run for acceptance. Retain the actual revision, commands and results according to [Test Strategy](TEST_STRATEGY.md).

### Test execution options and troubleshooting

| pytest option | Purpose |
|---|---|
| `-v` | Show individual test names and results; preferred for long-running suites. |
| `-vv` | Increase output detail when diagnosing failures. |
| `-q` | Reduce output for routine short runs. |
| `--durations=10` | Report the ten slowest setup, execution and teardown activities after the run. |
| `--durations=0` | Report all recorded durations; this is not a timeout. |
| `--setup-show` | Show fixture setup and teardown activity. |
| `-x` | Stop after the first failure. |
| `-k EXPRESSION` | Select tests whose names match the expression. |
| `--collect-only` | List tests without executing test cases. |
| `--junitxml=PATH` | Save execution results to a chosen XML file. |

To inspect the test inventory without running test cases:

```bash
.venv/bin/python -m pytest tests/unit tests/integration tests/e2e --collect-only -q
```

If a database suite appears stalled, first establish whether it is progressing. Use verbose output and duration reporting on a focused run; inspect the process and database activity if necessary. Do not bypass staging verification, remove test isolation or execute a concurrent suite to diagnose slowness. If a port conflict occurs during container recreation, identify the target and port owner before retrying setup. Never remove unrelated infrastructure.

### Manual connection-profile verification

After automated database suites have finished, use read-only CLI operations against the intended development and staging instances as required by [Test Strategy](TEST_STRATEGY.md). Prepare and verify both targets before use. Use the checkout-local CLI to inspect configured profiles and run the same read-only command against each intended connection target:

```bash
.venv/bin/arkkan profile list
.venv/bin/arkkan --profile PROFILE type list
```

Replace `PROFILE` with each of the intended profile names. Use read-only observations that distinguish the targets to verify that the actual operations reached the intended instances. Matching successful listings alone are not proof of cross-instance targeting. If identical data prevents verification, obtain explicit authorization for a temporary staging-only marker as specified in `TECHNICAL_REQ.md` and the manual case in `TEST_SPECIFICATION.md`. Verify staging before creating or removing the marker, compare both profiles, verify the active selection remains unchanged, and verify marker removal. Never modify development solely for this check. Without distinguishing evidence, report the verification as inconclusive. Use the CLI help for profile setup and syntax.

## Project Documentation

- [Functional Requirements](FUNCTIONAL_REQ.md)
- [Technical Requirements](TECHNICAL_REQ.md)
- [Coding Conventions](CODING_CONVENTIONS.md)
- [Test Strategy](TEST_STRATEGY.md)
- [Test Specification](TEST_SPECIFICATION.md)
- [Document Registry](DOCUMENT_REGISTRY.md)
