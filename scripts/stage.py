#!/usr/bin/env python3
"""Prepare the arkkan staging environment for a selected
version and optionally execute automated tests."""

import argparse
import fcntl
import logging
import os
import shlex
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree

_VERSION = "1.2"
_SUITES = ("unit", "integration", "e2e")
_LOG = logging.getLogger("arkkan.stage")
_TOOL_ROOT = Path(__file__).resolve().parents[1]


class _StageArgumentParser(argparse.ArgumentParser):
    def format_help(self) -> str:
        # Preserve the approved layout independently of terminal width.
        return """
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

"""


def _parser() -> argparse.ArgumentParser:
    parser = _StageArgumentParser(allow_abbrev=False)
    parser.add_argument("-v", "--version", action="version", version=f"stage.py {_VERSION}")
    parser.add_argument("--revision", default="origin/main")
    parser.add_argument(
        "--stage-dir", type=Path, default=Path.home() / "development/stage/arkkan",
        metavar="DIRECTORY",
    )
    parser.add_argument("--suite", choices=("all", *_SUITES))
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument(
        "--log-dir", type=Path, default=Path.home() / "development/logs/arkkan/stage",
        metavar="DIRECTORY",
    )
    return parser


def _child_environment() -> dict[str, str]:
    # Prevent an inherited development Python path or Git repository override.
    excluded = {"PYTHONPATH", "PYTHONHOME", "PYTHONUSERBASE", "VIRTUAL_ENV",
                "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
                "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
                "GIT_NAMESPACE", "GIT_CONFIG", "GIT_CONFIG_COUNT",
                "GIT_CONFIG_PARAMETERS", "PYTEST_ADDOPTS", "PYTEST_PLUGINS"}
    return {key: value for key, value in os.environ.items() if key not in excluded}


def _git(root: Path, *args: str, optional: bool = False) -> str | None:
    result = subprocess.run(
        ["git", "-C", str(root), *args], env=_child_environment(),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        encoding="utf-8", errors="replace", check=False,
    )
    if result.returncode:
        if optional:
            return None
        # Remote diagnostics may contain authentication details.
        raise ValueError(f"Git {args[0]} failed; inspect the staging checkout and remote access.")
    return result.stdout.strip()


def _resolve_revision(root: Path, revision: str) -> str:
    if not revision or revision.startswith("-"):
        raise ValueError("Invalid Git revision.")
    if revision.startswith("origin/"):
        revision = f"refs/remotes/{revision}"
    if not revision.startswith("refs/") and not (len(revision) in (40, 64) and all(c in "0123456789abcdefABCDEF" for c in revision)):
        candidates = {
            result for ref in (f"refs/remotes/origin/{revision}", f"refs/tags/{revision}")
            if (result := _git(root, "rev-parse", "--verify", "--end-of-options",
                               f"{ref}^{{commit}}", optional=True)) is not None
        }
        if len(candidates) > 1:
            raise ValueError("Ambiguous branch/tag; specify origin/<branch> or refs/tags/<tag>.")
        if candidates:
            return candidates.pop()
    commit = _git(root, "rev-parse", "--verify", "--end-of-options", f"{revision}^{{commit}}", optional=True)
    if not commit:
        raise ValueError("Requested revision is not available in staging after fetch.")
    return commit


def _require_clean(root: Path) -> None:
    # No reset, clean, or local-change recovery: staging is a disposable checkout.
    if _git(root, "status", "--porcelain"):
        raise ValueError("Staging checkout is not clean; prepare a clean staging checkout and retry.")


def _preflight(root: Path, tool_root: Path, log_dir: Path) -> None:
    from arkkan._environment import _read_environment, _validate_configuration

    if (root == tool_root or root.name != "arkkan" or root.parent.name != "stage"
            or not (root / ".git").is_dir() or (root / ".git").is_symlink()):
        raise ValueError("Select a separate staging checkout at stage/arkkan, not development.")
    if _git(root, "rev-parse", "--show-toplevel") != str(root):
        raise ValueError("Staging path must be the root of its own Git checkout.")
    if _git(root, "config", "--get", "remote.origin.url") != _git(tool_root, "config", "--get", "remote.origin.url"):
        raise ValueError("Development and staging must use the same origin URL.")
    settings = _validate_configuration(_read_environment(root / ".env"), root)
    if settings["ARKKAN_ENVIRONMENT"] != "staging":
        raise ValueError("The checkout .env must designate staging.")
    if (log_dir.is_relative_to(root) or log_dir.is_relative_to(tool_root)
            or log_dir.is_relative_to(Path(settings["POSTGRES_DATA_DIR"]))
            or any((parent / ".git").exists() for parent in (log_dir, *log_dir.parents))):
        raise ValueError("Execution logs must be outside repositories and PostgreSQL storage.")
    _require_clean(root)


@contextmanager
def _execution_log(directory: Path, commit: str) -> Iterator[Path]:
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    fd, filename = tempfile.mkstemp(prefix=f"{stamp}_{commit[:7]}_", suffix=".log", dir=directory)
    with os.fdopen(fd, "w", encoding="utf-8", buffering=1) as stream:
        handler = logging.StreamHandler(stream)
        _LOG.addHandler(handler)
        try:
            yield Path(filename)
        finally:
            _LOG.removeHandler(handler)
            handler.close()


def _run_child(root: Path, args: list[str]) -> int:
    _LOG.info("Command: %s", shlex.join(args))
    with subprocess.Popen(
        args, cwd=root, env=_child_environment(), stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
    ) as process:
        try:
            assert process.stdout is not None
            for line in process.stdout:
                _LOG.info("%s", line.rstrip("\n"))
            status = process.wait()
        except KeyboardInterrupt:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            raise
    _LOG.info("Command exit status: %s", status)
    return status


def _required(root: Path, args: list[str]) -> None:
    if _run_child(root, args) != 0:
        raise ValueError("Required command failed; see execution log. Stopping.")


def _test_result(report: Path, status: int) -> bool:
    try:
        tree = ElementTree.parse(report).getroot()
        cases = list(tree.iter("testcase"))
        skipped = sum(case.find("skipped") is not None for case in cases)
        failed = sum(case.find("failure") is not None for case in cases)
        errors = sum(case.find("error") is not None for case in cases)
    except (OSError, ElementTree.ParseError):
        _LOG.error("No valid test evidence; suite failed or was not executed completely.")
        return False
    _LOG.info("JUnit: %d cases, %d failures, %d errors, %d skipped", len(cases), failed, errors, skipped)
    return status == 0 and bool(cases) and not (failed or errors or skipped)


def _run_suites(root: Path, python: str, suites: tuple[str, ...],
                tool_root: Path, log_dir: Path, commit: str) -> int:
    outcomes: dict[str, bool] = {}
    with tempfile.TemporaryDirectory(prefix="arkkan-stage-tests-") as temporary:
        for suite in suites:
            _preflight(root, tool_root, log_dir)
            if _git(root, "rev-parse", "HEAD") != commit:
                raise ValueError("Staging revision changed before a test suite.")
            _required(root, [python, str(root / "scripts/manage_environment.py"), "check"])
            report = Path(temporary) / f"{suite}.xml"
            status = _run_child(root, [python, "-m", "pytest", f"tests/{suite}",
                                       "-ra", "--show-capture=no", f"--junitxml={report}"])
            if status in (-2, 130):  # actual signal/interruption, not collection errors
                raise KeyboardInterrupt
            outcomes[suite] = _test_result(report, status)
    for suite, passed in outcomes.items():
        _LOG.info("Suite %s: %s", suite, "PASS" if passed else "FAIL/INCOMPLETE")
    return 0 if all(outcomes.values()) else 1


@contextmanager
def _stage_lock(root: Path) -> Iterator[None]:
    # The lock lives in Git metadata, never in tracked source or the log folder.
    with (root / ".git/arkkan-stage.lock").open("a", encoding="utf-8") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Another staging orchestration run is active.") from None
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def _execute(args: argparse.Namespace, tool_root: Path) -> int:
    root = args.stage_dir.expanduser().resolve()
    log_dir = args.log_dir.expanduser().resolve()
    _preflight(root, tool_root, log_dir)
    with _stage_lock(root):
        _preflight(root, tool_root, log_dir)
        return _execute_locked(args, tool_root, root, log_dir)


def _execute_locked(args: argparse.Namespace, tool_root: Path, root: Path, log_dir: Path) -> int:
    _LOG.info("Fetching staging origin (prune and tags).")
    _git(root, "fetch", "--prune", "--tags", "origin")
    commit = _resolve_revision(root, args.revision)
    with _execution_log(log_dir, commit) as log_path:
        _LOG.info("Execution log: %s", log_path)
        _LOG.info("Started (UTC): %s", datetime.now(timezone.utc).isoformat())
        _LOG.info("Staging checkout: %s; selected commit: %s", root, commit)
        result = 1
        try:
            if _git(root, "ls-tree", "-r", "--name-only", commit, "--", ".env", ".venv"):
                raise ValueError("Selected revision tracks local configuration or virtual environment files.")
            _git(root, "switch", "--no-overwrite-ignore", "--detach", commit)
            if _git(root, "rev-parse", "HEAD") != commit or _git(root, "symbolic-ref", "-q", "HEAD", optional=True) is not None:
                raise ValueError("Cannot verify detached staging revision.")
            _preflight(root, tool_root, log_dir)
            # Use the maintenance tool's installation procedure with the selected
            # revision's pinned manifests; historical bootstrap versions run tests.
            _required(root, ["/bin/bash", str(tool_root / "scripts/bootstrap.sh"),
                             "--skip-tests", "--project-root", str(root)])
            _preflight(root, tool_root, log_dir)
            python = str(root / ".venv/bin/python")
            initializer = str(root / "scripts/init_db.py")
            manager = str(root / "scripts/manage_environment.py")
            if not all(Path(script).is_file() for script in (initializer, manager)):
                raise ValueError("Selected revision lacks required database preparation scripts; rebuild not attempted.")
            if args.rebuild:
                _required(root, [python, "-u", str(tool_root / "scripts/rebuild_staging.py"), str(root)])
            _required(root, [python, manager, "setup"])
            _required(root, [python, manager, "check"])
            # Apply verifies all migration steps, including a final read-only plan.
            _required(root, [python, initializer, "--apply"])
            suites = _SUITES if args.suite == "all" else (args.suite,) if args.suite else ()
            _require_clean(root)
            if suites:
                _LOG.info("Selected suites: %s", ", ".join(suites))
                result = _run_suites(root, python, suites, tool_root, log_dir, commit)
                # Confirm the tested checkout and environment remain usable.
                _required(root, [python, manager, "check"])
                _require_clean(root)
                if _git(root, "rev-parse", "HEAD") != commit:
                    raise ValueError("Staging revision changed during execution.")
            else:
                _LOG.info("Preparation complete; no automated tests requested.")
                result = 0
            return result
        except KeyboardInterrupt:
            result = 130
            _LOG.error("Interrupted; no further actions will be taken.")
            return result
        except (ValueError, OSError, ImportError) as error:
            result = 1
            if isinstance(error, ValueError):
                _LOG.error("%s", error)
            else:
                _LOG.error("Preparation or execution prerequisite failed; check the environment.")
            return result
        finally:
            _LOG.info("Finished (UTC): %s; final exit status: %d", datetime.now(timezone.utc).isoformat(), result)


def _main() -> int:
    args = _parser().parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        return _execute(args, _TOOL_ROOT)
    except KeyboardInterrupt:
        _LOG.error("Interrupted.")
        return 130
    except ValueError as error:
        _LOG.error("%s", error)
        return 1
    except (OSError, ImportError):
        _LOG.error("Prerequisite unavailable; check Git, the development Python installation and log directory.")
        return 1


if __name__ == "__main__":
    raise SystemExit(_main())
