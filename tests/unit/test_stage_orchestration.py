"""Staging orchestration tests use disposable Git repositories and test doubles."""

import argparse
import importlib.util
import logging
import os
import stat
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

_ROOT = Path(__file__).resolve().parents[2]


def _load_script(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, _ROOT / "scripts" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


stage = _load_script("stage")
rebuild = _load_script("rebuild_staging")


def _git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(root), *args], text=True, stderr=subprocess.PIPE).strip()


@pytest.fixture
def workspace(tmp_path: Path) -> dict[str, Any]:
    tmp_path = tmp_path.resolve()
    tool = tmp_path / "develop/arkkan"
    tool.mkdir(parents=True)
    root = tmp_path / "stage/arkkan"
    root.parent.mkdir()
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "--bare", str(remote)], check=True, capture_output=True)
    _git(tool, "init", "-b", "main")
    _git(tool, "config", "user.name", "Test")
    _git(tool, "config", "user.email", "test@example.invalid")
    (tool / ".gitignore").write_text(".env\n.venv/\n__pycache__/\n.pytest_cache/\n", encoding="utf-8")
    (tool / "version.txt").write_text("first\n", encoding="utf-8")
    (tool / "scripts").mkdir()
    (tool / "scripts/init_db.py").write_text("# test initializer\n", encoding="utf-8")
    (tool / "scripts/manage_environment.py").write_text("# test manager\n", encoding="utf-8")
    _git(tool, "add", ".")
    _git(tool, "commit", "-m", "initial")
    first = _git(tool, "rev-parse", "HEAD")
    _git(tool, "tag", "v1", first)
    _git(tool, "remote", "add", "origin", str(remote))
    _git(tool, "push", "-u", "origin", "main", "--tags")
    subprocess.run(["git", "clone", "-b", "main", str(remote), str(root)], check=True, capture_output=True)
    (tool / "version.txt").write_text("second\n", encoding="utf-8")
    _git(tool, "commit", "-am", "second")
    second = _git(tool, "rev-parse", "HEAD")
    _git(tool, "push", "origin", "main")
    storage = tmp_path / "data/arkkan/stage/postgres"
    password_file = tmp_path / "data/arkkan/stage/secrets/postgres_password"
    passfile = tmp_path / "pgpass"
    configuration = {
        "ARKKAN_ENVIRONMENT": "staging", "COMPOSE_PROJECT_NAME": "arkkan_stage",
        "POSTGRES_CONTAINER_NAME": "arkkan-db-test", "PGHOST": "localhost",
        "PGPORT": "5442", "PGDATABASE": "arkkan_test", "PGUSER": "postgres",
        "POSTGRES_DATA_DIR": str(storage), "POSTGRES_PASSWORD_FILE": str(password_file),
        "PGPASSFILE": str(passfile),
    }
    (root / ".env").write_text("".join(f"{key}={value}\n" for key, value in configuration.items()), encoding="utf-8")
    return {"tool": tool, "root": root, "first": first, "second": second,
            "storage": storage, "settings": configuration, "logs": tmp_path / "logs"}


def _arguments(workspace: dict[str, Any], *args: str) -> argparse.Namespace:
    return stage._parser().parse_args(["--stage-dir", str(workspace["root"]), "--log-dir", str(workspace["logs"]), *args])


def _runner(monkeypatch: pytest.MonkeyPatch, statuses: dict[str, int] | None = None,
            skipped: set[str] | None = None) -> list[list[str]]:
    calls: list[list[str]] = []
    statuses = statuses or {}
    skipped = skipped or set()

    def run(root: Path, args: list[str]) -> int:
        calls.append(args)
        if "pytest" in args:
            suite = next(arg.split("/")[-1] for arg in args if arg.startswith("tests/"))
            report = Path(next(arg.split("=", 1)[1] for arg in args if arg.startswith("--junitxml=")))
            outcome = "<skipped/>" if suite in skipped else "<failure/>" if statuses.get(suite) else ""
            report.write_text(f'<testsuites><testsuite><testcase name="example">{outcome}</testcase></testsuite></testsuites>', encoding="utf-8")
            return statuses.get(suite, 0)
        return statuses.get(args[-1], 0)

    monkeypatch.setattr(stage, "_run_child", run)
    return calls


def test_ops_001_help_version_and_invalid_options(tmp_path: Path) -> None:
    for option, expected in (("-h", "--rebuild"), ("--help", "--suite"), ("-v", "1.2"), ("--version", "1.2")):
        result = subprocess.run([sys.executable, str(_ROOT / "scripts/stage.py"), option], cwd=tmp_path, capture_output=True, text=True)
        assert result.returncode == 0 and expected in result.stdout
    result = subprocess.run([sys.executable, str(_ROOT / "scripts/stage.py"), "--suite", "invalid"], cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 2


def test_ops_002_default_preparation(workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.INFO)
    calls = _runner(monkeypatch)
    assert stage._execute(_arguments(workspace), workspace["tool"]) == 0
    root = workspace["root"]
    assert _git(root, "rev-parse", "HEAD") == workspace["second"]
    assert subprocess.run(["git", "-C", str(root), "symbolic-ref", "-q", "HEAD"], capture_output=True).returncode == 1
    assert len(calls) == 4 and "--skip-tests" in calls[0]
    assert [call[-1] for call in calls[1:]] == ["setup", "check", "--apply"]
    assert (root / ".env").exists()
    log = next(workspace["logs"].glob("*.log"))
    assert stat.S_IMODE(log.stat().st_mode) == 0o600
    assert workspace["second"] in log.read_text()
    assert "no automated tests requested" in log.read_text()
    assert "final exit status: 0" in log.read_text()


@pytest.mark.parametrize("revision", ["v1", "commit", "main"])
def test_ops_003_revision_selection(workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch, revision: str) -> None:
    _runner(monkeypatch)
    requested = workspace["first"] if revision == "commit" else revision
    expected = workspace["second"] if revision == "main" else workspace["first"]
    assert stage._execute(_arguments(workspace, "--revision", requested), workspace["tool"]) == 0
    assert _git(workspace["root"], "rev-parse", "HEAD") == expected


def test_ops_004_all_suites_continue_after_failure(workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _runner(monkeypatch, {"unit": 1, "integration": 2})
    assert stage._execute(_arguments(workspace, "--suite", "all"), workspace["tool"]) == 1
    assert [call[3] for call in calls if "pytest" in call] == ["tests/unit", "tests/integration", "tests/e2e"]
    assert calls[-1][-1] == "check"


def test_ops_005_select_suites_and_reject_skips(workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _runner(monkeypatch, skipped={"e2e"})
    assert stage._execute(_arguments(workspace, "--suite", "e2e"), workspace["tool"]) == 1
    assert [call[3] for call in calls if "pytest" in call] == ["tests/e2e"]


@pytest.mark.parametrize("failure", ["setup", "check", "rebuild", "--apply"])
def test_ops_006_preparation_failure_stops_tests(workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch, failure: str) -> None:
    key = str(workspace["root"]) if failure == "rebuild" else failure
    calls = _runner(monkeypatch, {key: 1})
    extra = ["--rebuild"] if failure == "rebuild" else []
    assert stage._execute(_arguments(workspace, "--suite", "all", *extra), workspace["tool"]) == 1
    assert all("pytest" not in call for call in calls)
    if failure == "rebuild":
        assert all(call[-1] != "setup" for call in calls)


@pytest.mark.parametrize("condition", ["development", "wrong_identity", "dirty", "logs", "bad_revision"])
def test_ops_007_unsafe_or_invalid_target(workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch, condition: str) -> None:
    root = workspace["root"]
    args = _arguments(workspace)
    if condition == "development":
        args.stage_dir = workspace["tool"]
    elif condition == "wrong_identity":
        config = root / ".env"
        config.write_text(config.read_text().replace("ARKKAN_ENVIRONMENT=staging", "ARKKAN_ENVIRONMENT=development"), encoding="utf-8")
    elif condition == "dirty":
        (root / "version.txt").write_text("dirty", encoding="utf-8")
    elif condition == "logs":
        args.log_dir = root / "logs"
    else:
        args.revision = "nonexistent-revision"
    calls = _runner(monkeypatch)
    with pytest.raises(ValueError):
        stage._execute(args, workspace["tool"])
    assert calls == []
    assert _git(root, "rev-parse", "HEAD") == workspace["first"]


def test_ops_008_log_and_checkout_protection(workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    tool = workspace["tool"]
    root = workspace["root"]
    (tool / ".env").write_text("ARKKAN_ENVIRONMENT=development\n", encoding="utf-8")
    _git(tool, "add", "-f", ".env")
    _git(tool, "commit", "-m", "bad historical revision")
    _git(tool, "push", "origin", "main")
    original = (root / ".env").read_bytes()
    calls = _runner(monkeypatch)
    assert stage._execute(_arguments(workspace), tool) == 1
    assert calls == [] and (root / ".env").read_bytes() == original
    assert _git(root, "rev-parse", "HEAD") == workspace["first"]


def test_ops_009_lock_prevents_concurrent_runs(workspace: dict[str, Any]) -> None:
    with stage._stage_lock(workspace["root"]):
        with pytest.raises(ValueError, match="Another staging"):
            with stage._stage_lock(workspace["root"]):
                pytest.fail("Second lock unexpectedly acquired")


def test_ops_010_bootstrap_default_and_skip(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    (project / ".python-version").write_text("3.12.10\n", encoding="utf-8")
    bin_path = tmp_path / "bin"
    bin_path.mkdir()
    venv_bin = project / ".venv/bin"
    venv_bin.mkdir(parents=True)
    calls = tmp_path / "calls"
    fake = '#!/bin/sh\nif [ "$1" = "-c" ]; then echo 3.12.10; else printf "%s\\n" "$*" >> "$CALLS"; fi\n'
    for executable in (bin_path / "python3.12", venv_bin / "python"):
        executable.write_text(fake, encoding="utf-8")
        executable.chmod(0o755)
    env = {**os.environ, "PATH": f"{bin_path}:{os.environ['PATH']}", "CALLS": str(calls)}
    command = ["/bin/bash", str(_ROOT / "scripts/bootstrap.sh"), "--project-root", str(project)]
    subprocess.run(command, env=env, check=True, capture_output=True)
    assert "-m pytest tests/unit" in calls.read_text()
    calls.unlink()
    subprocess.run([*command, "--skip-tests"], env=env, check=True, capture_output=True)
    assert "-m pip check" in calls.read_text() and "pytest" not in calls.read_text()


@pytest.fixture
def rebuild_fixture(workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    root, storage, settings = workspace["root"], workspace["storage"], workspace["settings"]
    cluster = storage / "18/docker"
    cluster.mkdir(parents=True)
    (cluster / "PG_VERSION").write_text("18\n", encoding="ascii")
    (cluster / "example").write_text("disposable data", encoding="utf-8")
    calls: list[list[str]] = []
    target: dict[str, Any] = {"Id": "verified-staging-id", "State": {"Running": True}}
    state = {"target": target, "guard_fails": False}
    monkeypatch.setattr(rebuild.arkkan, "__file__", str(root / "src/arkkan/__init__.py"))
    monkeypatch.setattr(rebuild, "_load_settings", lambda root: settings)
    monkeypatch.setattr(rebuild, "_require_client_environment", lambda: None)
    monkeypatch.setattr(rebuild, "_require_local_docker", lambda *_: None)
    monkeypatch.setattr(rebuild, "_target", lambda *_: state["target"])
    monkeypatch.setattr(rebuild, "_require_ready", lambda target: target)
    monkeypatch.setattr(rebuild, "_client_password", lambda *_: b"synthetic")
    monkeypatch.setattr(rebuild, "_verify_initial_credentials", lambda *_: None)

    @contextmanager
    def guard(*args: Any) -> Any:
        if state["guard_fails"]:
            raise ValueError("identity mismatch")
        yield None

    def docker(args: list[str], *unused: Any, **kwargs: Any) -> str:
        calls.append(args)
        if args[0] == "rm":
            state["target"] = None
        return ""

    monkeypatch.setattr(rebuild, "_staging_connection", guard)
    monkeypatch.setattr(rebuild, "_docker", docker)
    return {**workspace, "state": state, "calls": calls, "cluster": cluster}


def test_ops_011_rebuild_confirmed_only_stage_deleted(rebuild_fixture: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    data = rebuild_fixture
    unrelated = data["storage"].parent.parent / "develop/postgres"
    unrelated.mkdir(parents=True)
    (unrelated / "keep").write_text("keep", encoding="utf-8")
    monkeypatch.setattr(rebuild, "_confirm", lambda path: path == data["storage"])
    assert rebuild._rebuild(data["root"]) == 0
    assert data["calls"] == [["stop", "verified-staging-id"], ["rm", "verified-staging-id"]]
    assert not data["storage"].exists() and (unrelated / "keep").exists()


@pytest.mark.parametrize("condition", ["decline", "identity", "production", "unexpected_file", "target_change", "symlink"])
def test_ops_012_rebuild_refuses_unsafe_targets(rebuild_fixture: dict[str, Any], monkeypatch: pytest.MonkeyPatch, condition: str) -> None:
    data = rebuild_fixture
    if condition == "identity":
        data["state"]["guard_fails"] = True
    elif condition == "production":
        data["settings"]["ARKKAN_ENVIRONMENT"] = "production"
    elif condition == "unexpected_file":
        (data["storage"] / "keep").write_text("unrelated", encoding="utf-8")
    elif condition == "symlink":
        alias = data["storage"].parent / "alias"
        alias.symlink_to(data["storage"], target_is_directory=True)
        config = data["root"] / ".env"
        config.write_text(config.read_text().replace(str(data["storage"]), str(alias)), encoding="utf-8")

    def confirm(_: Path) -> bool:
        if condition == "target_change":
            data["state"]["target"] = {"Id": "different", "State": {"Running": True}}
        return condition != "decline"

    monkeypatch.setattr(rebuild, "_confirm", confirm)
    if condition == "decline":
        assert rebuild._rebuild(data["root"]) == 1
    else:
        with pytest.raises(ValueError):
            rebuild._rebuild(data["root"])
    assert data["calls"] == [] and (data["cluster"] / "example").exists()


def test_ops_013_missing_storage_no_destruction(rebuild_fixture: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    data = rebuild_fixture
    data["state"]["target"] = None
    data["settings"]["POSTGRES_DATA_DIR"] = str(data["storage"].parent / "missing")
    monkeypatch.setattr(rebuild, "_confirm", lambda _: pytest.fail("Unexpected confirmation"))
    assert rebuild._rebuild(data["root"]) == 0 and data["calls"] == []


def test_ops_014_noninteractive_confirmation_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    with pytest.raises(ValueError, match="interactive"):
        rebuild._confirm(Path("/unused"))


def test_ops_015_child_output_and_exit_status(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.INFO)
    with stage._execution_log(tmp_path, "a" * 40) as log:
        status = stage._run_child(tmp_path, [sys.executable, "-c", "import sys; print('stdout é'); print('stderr', file=sys.stderr); sys.exit(7)"])
    assert status == 7
    content = log.read_text(encoding="utf-8")
    assert "stdout é" in content and "stderr" in content and "Command exit status: 7" in content


def test_ops_016_rebuild_then_provision(workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _runner(monkeypatch)
    assert stage._execute(_arguments(workspace, "--rebuild"), workspace["tool"]) == 0
    assert calls[1][2].endswith("rebuild_staging.py")
    assert [call[-1] for call in calls[2:]] == ["setup", "check", "--apply"]


def test_ops_017_stop_after_safety_failure_between_suites(workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _runner(monkeypatch)
    original = stage._run_child
    checks = 0

    def run(root: Path, args: list[str]) -> int:
        nonlocal checks
        result = original(root, args)
        if args[-1] == "check":
            checks += 1
            if checks == 3:
                return 1
        return result

    monkeypatch.setattr(stage, "_run_child", run)
    assert stage._execute(_arguments(workspace, "--suite", "all"), workspace["tool"]) == 1
    assert [call[3] for call in calls if "pytest" in call] == ["tests/unit"]


def test_ops_018_reject_different_origin(workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    _git(workspace["root"], "remote", "set-url", "origin", "/not/the/development/remote")
    calls = _runner(monkeypatch)
    with pytest.raises(ValueError, match="same origin URL"):
        stage._execute(_arguments(workspace), workspace["tool"])
    assert not calls


def test_ops_019_bootstrap_failure_aborts(workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _runner(monkeypatch, {str(workspace["root"]): 1})
    assert stage._execute(_arguments(workspace, "--suite", "all"), workspace["tool"]) == 1
    assert len(calls) == 1 and "--skip-tests" in calls[0]


def test_ops_020_missing_junit_evidence(tmp_path: Path) -> None:
    assert not stage._test_result(tmp_path / "missing.xml", 0)
    invalid = tmp_path / "invalid.xml"
    invalid.write_text("<testsuites/>", encoding="utf-8")
    assert not stage._test_result(invalid, 0)


@pytest.mark.parametrize("suite", ["unit", "integration", "e2e"])
def test_ops_021_individual_suite_after_initialization(
    workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch, suite: str,
) -> None:
    calls = _runner(monkeypatch)
    assert stage._execute(_arguments(workspace, "--suite", suite), workspace["tool"]) == 0
    assert calls[3][1].endswith("/scripts/init_db.py") and calls[3][-1] == "--apply"
    assert [call[3] for call in calls if "pytest" in call] == [f"tests/{suite}"]

@pytest.mark.parametrize("option", ["--test", "--checkout"])
def test_ops_022_removed_options(option: str) -> None:
    with pytest.raises(SystemExit) as error:
        stage._parser().parse_args([option])
    assert error.value.code == 2


@pytest.mark.parametrize("script", ["init_db.py", "manage_environment.py"])
def test_ops_023_missing_initializer_prevents_rebuild(
    workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch, script: str,
) -> None:
    tool = workspace["tool"]
    _git(tool, "rm", f"scripts/{script}")
    _git(tool, "commit", "-m", "missing initializer")
    _git(tool, "push", "origin", "main")
    calls = _runner(monkeypatch)
    assert stage._execute(_arguments(workspace, "--rebuild"), tool) == 1
    assert len(calls) == 1 and "--skip-tests" in calls[0]


def test_ops_024_rebuild_initialization_failure_stops_tests(
    workspace: dict[str, Any], monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = _runner(monkeypatch, {"--apply": 1})
    assert stage._execute(_arguments(workspace, "--rebuild", "--suite", "all"), workspace["tool"]) == 1
    assert calls[1][2].endswith("rebuild_staging.py")
    assert calls[-1][-1] == "--apply"
    assert all("pytest" not in call for call in calls)


def test_ops_025_help_contract(tmp_path: Path) -> None:
    expected = """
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
    parser = stage._parser()
    assert parser.format_help() == expected
    for alias in ("-h", "--help"):
        for width in ("40", "120"):
            result = subprocess.run(
                [sys.executable, str(_ROOT / "scripts/stage.py"), alias],
                cwd=tmp_path, env={**os.environ, "COLUMNS": width},
                capture_output=True, text=True,
            )
            assert result.returncode == 0
            assert result.stdout == expected
            assert result.stderr == ""
    options = {option for action in parser._actions for option in action.option_strings}
    assert options == {"-h", "--help", "-v", "--version", "--revision",
                       "--stage-dir", "--suite", "--rebuild", "--log-dir"}
    suite_action = next(action for action in parser._actions if action.dest == "suite")
    assert suite_action.choices == ("all", "unit", "integration", "e2e")
    for alias in ("-v", "--version"):
        result = subprocess.run(
            [sys.executable, str(_ROOT / "scripts/stage.py"), alias],
            cwd=tmp_path, capture_output=True, text=True,
        )
        assert result.returncode == 0
        assert result.stdout == "stage.py 1.2\n"
        assert result.stderr == ""
    args = parser.parse_args([])
    assert args.revision == "origin/main"
    assert args.stage_dir == Path.home() / "development/stage/arkkan"
    assert args.log_dir == Path.home() / "development/logs/arkkan/stage"
    assert args.suite is None and not args.rebuild
