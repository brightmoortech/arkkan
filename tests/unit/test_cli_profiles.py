"""CLI profile contracts: private temporary files, no database connections."""

import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tomllib
from typing import Any
from unittest.mock import MagicMock, Mock

import pytest
from psycopg.conninfo import make_conninfo, conninfo_to_dict

import arkkan
from arkkan import _api, _cli, _cli_profiles as profiles


_CONFIG = '''[general]
default_profile = "development"

[profiles.development]
host = "localhost"
port = 5441
database = "arkkan_dev"
user = "arkkan_admin"

[profiles.staging]
host = "localhost"
port = 5442
database = "arkkan_test"
user = "arkkan_user"

[profiles.socket]
database = "socketdb"
user = "reader"
'''


@pytest.fixture(autouse=True)
def profile_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(_api.psycopg, "connect", Mock(side_effect=AssertionError("Database prohibited")))
    config, state = profiles._paths()
    config.parent.mkdir(parents=True)
    config.write_text(_CONFIG, encoding="utf-8")
    return config, state


def _state(path: Path, text: str, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    path.chmod(mode)


def _local_failure(args: list[str], capsys: pytest.CaptureFixture[str]) -> str:
    with pytest.raises(SystemExit) as error:
        _cli._main(args)
    assert error.value.code == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "error:" in captured.err and "Traceback" not in captured.err
    return captured.err


def _mock_read(monkeypatch: pytest.MonkeyPatch) -> Mock:
    def read(*args: Any, **kwargs: Any) -> dict[str, Any]:
        return {"operation_name": "get_resource_content", "message_type": "response",
                "result": "success", "data": {"content": os.environ["PGDATABASE"]}}
    double = Mock(side_effect=read)
    monkeypatch.setattr(arkkan, "get_resource_content", double)
    return double


def test_prof_001_template_create_and_no_overwrite(
    profile_files: tuple[Path, Path], capsys: pytest.CaptureFixture[str],
) -> None:
    config, state = profile_files
    config.unlink()
    _state(state, 'active_profile = "staging"\n')
    before_state = state.read_bytes()
    assert _cli._main(["config", "init"]) == 0
    assert str(config) in capsys.readouterr().out
    original = config.read_bytes()
    assert tomllib.loads(original.decode()) == {}
    assert '# [profiles.example]' in original.decode()
    assert '# default_profile = "example"' in original.decode()
    assert profiles._load_configuration(config).profiles == {}
    assert profiles._load_configuration(config).default is None
    assert "Unknown connection profile" in _local_failure(["--profile", "example", "resource", "get", "slug"], capsys)
    assert "Active profile no longer exists" in _local_failure(["resource", "get", "slug"], capsys)
    assert stat.S_IMODE(config.stat().st_mode) == 0o600
    assert "already exists" in _local_failure(["config", "init"], capsys)
    assert config.read_bytes() == original and state.read_bytes() == before_state
    assert len(list(config.parent.iterdir())) == 1


@pytest.mark.parametrize("document", [
    "[profiles", "[profiles.a]\ndatabase='db'\nuser='u'\npassword='secret'",
    "[profiles.a]\ndatabase='db'\nuser='u'\npassfile='x'",
    "[general]\ndefault_profile='missing'", "[general]\nunknown=1",
    "profiles=1", "general=1", "unknown=1", "[profiles.a]\ndatabase='db'",
    "[profiles.a]\ndatabase=' '\nuser='u'", "[profiles.a]\ndatabase=1\nuser='u'",
    "[profiles.a]\ndatabase='db'\nuser=' '", "[profiles.a]\ndatabase='db'\nuser='u'\nhost=''",
    "[profiles.a]\ndatabase='db'\nuser='u'\nhost=1",
    "[profiles.a]\ndatabase='db'\nuser='u'\nport=0",
    "[profiles.a]\ndatabase='db'\nuser='u'\nport=65536",
    "[profiles.a]\ndatabase='db'\nuser='u'\nport=true",
    "[profiles.a]\ndatabase='db'\nuser='u'\nport='5442'",
    '[profiles." "]\ndatabase="db"\nuser="u"',
    "[profiles.a]\ndatabase='db'\nuser='u'\n[profiles.a]",
    "[profiles.a]\ndatabase='db'\nuser='u'\n[general]\ndefault_profile=1",
    ' [profiles.a]\ndatabase="\\u0000"\nuser="u"',
])
def test_prof_002_configuration_validation(
    document: str, profile_files: tuple[Path, Path], capsys: pytest.CaptureFixture[str],
) -> None:
    config, _ = profile_files
    config.write_text(document, encoding="utf-8")
    assert "secret" not in _local_failure(["profile", "list"], capsys)


def test_prof_003_listing_current_and_native_defaults(capsys: pytest.CaptureFixture[str]) -> None:
    assert _cli._main(["profile", "list"]) == 0
    output = capsys.readouterr()
    assert output.err == ""
    lines = output.out.splitlines()
    assert lines[0].split() == ["PROFILE", "HOST", "PORT", "DATABASE", "USER", "DEFAULT", "ACTIVE"]
    assert lines[1].split() == ["development", "localhost", "5441", "arkkan_dev", "arkkan_admin", "Yes", "No"]
    assert lines[2].split() == ["staging", "localhost", "5442", "arkkan_test", "arkkan_user", "No", "No"]
    assert '"local socket"' in lines[3] and "5432" in lines[3]
    assert _cli._main(["profile", "current"]) == 0
    assert "Profile: development\n" in capsys.readouterr().out
    assert _cli._main(["profile", "use", "socket"]) == 0
    capsys.readouterr()
    assert _cli._main(["profile", "list"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[1].split()[-2:] == ["Yes", "No"]
    assert lines[3].split()[-2:] == ["No", "Yes"]
    assert _cli._main(["profile", "current"]) == 0
    output = capsys.readouterr().out
    assert "Host: local socket\n" in output and "Port: 5432\n" in output
    assert "Source: active selection\n" in output


def test_prof_004_selection_precedence_and_state_persistence(
    profile_files: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    config, state = profile_files
    original = config.read_bytes()
    double = _mock_read(monkeypatch)
    operation = ["resource", "get", "slug"]
    assert _cli._main(operation) == 0
    assert capsys.readouterr().out == "arkkan_dev"
    assert _cli._main(["profile", "use", "staging"]) == 0
    capsys.readouterr()
    assert stat.S_IMODE(state.stat().st_mode) == 0o600
    assert tomllib.loads(state.read_text()) == {"active_profile": "staging"}
    assert _cli._main(operation) == 0
    assert capsys.readouterr().out == "arkkan_test"
    before = state.read_bytes()
    assert _cli._main(["--profile", "development", *operation]) == 0
    assert capsys.readouterr().out == "arkkan_dev"
    assert state.read_bytes() == before and config.read_bytes() == original
    assert double.call_count == 3
    assert _cli._main(["profile", "reset"]) == 0
    assert "Configured default: development" in capsys.readouterr().out
    assert tomllib.loads(state.read_text()) == {}
    assert _cli._main(operation) == 0
    assert capsys.readouterr().out == "arkkan_dev"


@pytest.mark.parametrize("problem", ["stale", "malformed", "invalid-value", "public", "symlink", "fifo", "unsafe-directory"])
def test_prof_005_override_ignores_invalid_state(
    problem: str, profile_files: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str], tmp_path: Path,
) -> None:
    _, state = profile_files
    if problem == "symlink":
        target = tmp_path / "outside-state"
        _state(target, 'active_profile="staging"')
        state.parent.mkdir(parents=True)
        state.symlink_to(target)
    elif problem == "fifo":
        state.parent.mkdir(parents=True)
        os.mkfifo(state, 0o600)
    elif problem == "unsafe-directory":
        _state(state, 'active_profile="staging"')
        state.parent.chmod(0o777)
    else:
        _state(state, {"stale": 'active_profile="removed"', "malformed": "broken=[",
                       "invalid-value": "active_profile=5", "public": 'active_profile="staging"'}[problem],
               0o644 if problem == "public" else 0o600)
    before = state.lstat()
    double = _mock_read(monkeypatch)
    assert _cli._main(["--profile", "development", "resource", "get", "slug"]) == 0
    assert capsys.readouterr().out == "arkkan_dev"
    assert state.lstat() == before
    _local_failure(["resource", "get", "slug"], capsys)
    _local_failure(["--profile", "absent", "resource", "get", "slug"], capsys)
    assert double.call_count == 1


def test_prof_006_recovery_stale_reference_and_warning(
    profile_files: tuple[Path, Path], capsys: pytest.CaptureFixture[str],
) -> None:
    _, state = profile_files
    _state(state, 'active_profile = "removed"\n')
    original = state.read_bytes()
    assert _cli._main(["profile", "list"]) == 0
    result = capsys.readouterr()
    assert "development" in result.out and "staging" in result.out
    assert "Warning: active profile no longer exists" in result.err
    assert state.read_bytes() == original
    _local_failure(["profile", "current"], capsys)
    _local_failure(["profile", "use", "unknown"], capsys)
    assert state.read_bytes() == original
    assert _cli._main(["profile", "use", "staging"]) == 0
    capsys.readouterr()
    assert tomllib.loads(state.read_text()) == {"active_profile": "staging"}
    _state(state, 'active_profile = "removed"\n')
    assert _cli._main(["profile", "reset"]) == 0
    assert "Configured default: development" in capsys.readouterr().out
    assert tomllib.loads(state.read_text()) == {}


@pytest.mark.parametrize("contents", ["[broken", "active_profile=1", 'active_profile=" "', "unsupported=1"])
@pytest.mark.parametrize("command", [("list",), ("current",), ("use", "staging"), ("reset",)])
def test_prof_007_malformed_state_never_overwritten(
    contents: str, command: tuple[str, ...], profile_files: tuple[Path, Path],
    capsys: pytest.CaptureFixture[str],
) -> None:
    _, state = profile_files
    _state(state, contents)
    before = state.read_bytes()
    _local_failure(["profile", *command], capsys)
    assert state.read_bytes() == before


@pytest.mark.parametrize("configuration_text", ["", "[profiles]", "[profiles.one]\ndatabase='d'\nuser='u'"])
def test_prof_008_no_default_or_active(
    configuration_text: str, profile_files: tuple[Path, Path], capsys: pytest.CaptureFixture[str],
) -> None:
    config, state = profile_files
    config.write_text(configuration_text, encoding="utf-8")
    assert _cli._main(["profile", "current"]) == 0
    assert "No profile selected" in capsys.readouterr().out
    assert _cli._main(["profile", "reset"]) == 0
    assert "No profile selected" in capsys.readouterr().out
    assert not state.exists()
    assert _cli._main(["profile", "list"]) == 0
    result = capsys.readouterr()
    assert result.err == ""
    assert ("one" in result.out if "[profiles.one]" in configuration_text else "No profiles configured" in result.out)
    _local_failure(["resource", "get", "slug"], capsys)
    _state(state, "")
    before = state.stat()
    assert _cli._main(["profile", "reset"]) == 0
    assert state.stat() == before


@pytest.mark.parametrize("command", [("use", "staging"), ("reset",)])
@pytest.mark.parametrize("fault", ["replace", "fsync"])
def test_prof_009_atomic_failure_preserves_state(
    command: tuple[str, ...], fault: str, profile_files: tuple[Path, Path],
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    _, state = profile_files
    _state(state, 'active_profile="development"\n')
    before = state.read_bytes()
    monkeypatch.setattr(profiles.os, fault, Mock(side_effect=OSError("private diagnostic")))
    assert "private diagnostic" not in _local_failure(["profile", *command], capsys)
    assert state.read_bytes() == before
    assert list(state.parent.iterdir()) == [state]


@pytest.mark.parametrize("name", ['space and "quote"', '雪😀', 'tab\tname', 'control\x7f'])
def test_prof_010_literal_profile_names_roundtrip(
    name: str, profile_files: tuple[Path, Path], capsys: pytest.CaptureFixture[str],
) -> None:
    config, state = profile_files
    quoted = json.dumps(name, ensure_ascii=False).replace("\x7f", "\\u007f")
    config.write_text(f"[profiles.{quoted}]\ndatabase='db'\nuser='u'\n", encoding="utf-8")
    assert _cli._main(["profile", "use", name]) == 0
    assert tomllib.loads(state.read_text())["active_profile"] == name
    assert len(capsys.readouterr().out.splitlines()) == 1


@pytest.mark.parametrize("profile_name,expected", [
    ("development", {"dbname": "arkkan_dev", "user": "arkkan_admin", "host": "localhost", "port": "5441"}),
    ("staging", {"dbname": "arkkan_test", "user": "arkkan_user", "host": "localhost", "port": "5442"}),
    ("socket", {"dbname": "socketdb", "user": "reader", "host": "", "port": "5432"}),
])
def test_prof_011_connection_isolation_and_api_independence(
    profile_name: str, expected: dict[str, str], monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    inherited = {"PGHOST": "old", "PGHOSTADDR": "invalid", "PGPORT": "9999",
                 "PGDATABASE": "direct_db", "PGUSER": "direct_user", "PGSERVICE": "old",
                 "PGSERVICEFILE": "/not-used", "PGPASSWORD": "DUMMY_SECRET",
                 "PGPASSFILE": "/standard-password-file", "PGSSLMODE": "require",
                 "PGOPTIONS": "-c role=other", "PGTARGETSESSIONATTRS": "read-only",
                 "PGLOADBALANCEHOSTS": "random"}
    for name, value in inherited.items():
        monkeypatch.setenv(name, value)
    original = dict(os.environ)
    observed: list[dict[str, str]] = []
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.return_value = ({"operation_name": "get_resource_content", "message_type": "response",
                                    "result": "success", "data": {"content": "ok"}},)
    def connect(**kwargs: Any) -> Any:
        observed.append(dict(os.environ))
        return connection
    mock = Mock(side_effect=connect)
    monkeypatch.setattr(_api.psycopg, "connect", mock)
    assert _cli._main(["--profile", profile_name, "resource", "get", "slug"]) == 0
    assert capsys.readouterr().out == "ok"
    mock.assert_called_once_with(**expected, passfile="/standard-password-file", autocommit=False)
    assert all(name not in observed[0] for name in (
        "PGHOSTADDR", "PGSERVICE", "PGSERVICEFILE", "PGPASSWORD", "PGOPTIONS",
        "PGTARGETSESSIONATTRS", "PGLOADBALANCEHOSTS",
    ))
    assert observed[0]["PGSSLMODE"] == "require"
    assert dict(os.environ) == original
    assert arkkan.get_resource_content("slug")["result"] == "success"
    assert mock.call_args.kwargs["dbname"] == "direct_db"
    assert mock.call_args.kwargs["user"] == "direct_user"
    assert observed[1] == original


@pytest.mark.parametrize("database,user", [("postgresql://host/other", "reader"), ("host=wrong dbname=other", "u' x=1")])
def test_prof_012_literal_connection_parameters(
    database: str, user: str, profile_files: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    config, _ = profile_files
    config.write_text('[general]\ndefault_profile="literal"\n[profiles.literal]\n'
                      f'database={json.dumps(database)}\nuser={json.dumps(user)}\n', encoding="utf-8")
    connection = MagicMock()
    connection.cursor.return_value.__enter__.return_value.fetchone.return_value = ({
        "operation_name": "get_resource_content", "message_type": "response", "result": "success",
        "data": {"content": "ok"},
    },)
    mock = Mock(return_value=connection)
    monkeypatch.setattr(_api.psycopg, "connect", mock)
    assert _cli._main(["resource", "get", "slug"]) == 0
    options = mock.call_args.kwargs.copy()
    options.pop("autocommit")
    # Parse libpq's actual connection-string syntax without initiating a connection.
    parsed = conninfo_to_dict(make_conninfo(**options))
    assert parsed["dbname"] == database and parsed["user"] == user and parsed["host"] == ""
    assert capsys.readouterr().out == "ok"


@pytest.mark.parametrize("arguments", [
    ["--profile", "staging", "profile", "list"],
    ["--profile", "staging", "config", "init"],
    ["resource", "get", "slug", "--profile", "staging"],
    ["profile", "use"], ["profile", "list", "-j"], ["config", "cli"], ["config", "cli", "init"],
    ["profile", "use", "staging", "--password=CLI_SECRET"],
    ["config", "init", "--password", "CLI_SECRET"],
])
def test_prof_013_option_scope_and_safe_diagnostics(arguments: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    assert "CLI_SECRET" not in _local_failure(arguments, capsys)


@pytest.mark.parametrize("prefix", [(), ("config",), ("config", "init"),
                                    ("profile",), ("profile", "list"), ("profile", "current"),
                                    ("profile", "use"), ("profile", "reset")])
def test_prof_014_help_offline_and_layout(
    prefix: tuple[str, ...], profile_files: tuple[Path, Path],
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch,
) -> None:
    config, state = profile_files
    config.unlink()
    _state(state, "broken[")
    outputs = []
    for width in ("40", "120"):
        monkeypatch.setenv("COLUMNS", width)
        for flag in ("-h", "--help"):
            with pytest.raises(SystemExit) as error:
                _cli._main([*prefix, flag])
            assert error.value.code == 0
            output = capsys.readouterr()
            assert output.err == ""
            outputs.append(output.out)
    result = outputs[0]
    assert all(output == result for output in outputs)
    assert result.startswith("\nUsage\n\n  arkkan") and result.endswith("\n\n")
    assert "Arkkan" not in result and "PGDATABASE" not in result and "PGUSER" not in result
    sections = [line for line in result.splitlines() if line and not line.startswith(" ")]
    menu = ["Commands"] if not prefix else ["Subcommands"] if len(prefix) == 1 else []
    assert sections == ["Usage", "Purpose", *menu, "Options", "Exit Codes"]
    assert "\n\n\n" not in result
    assert all(line == line.rstrip() for line in result.splitlines())
    assert state.read_text() == "broken[" and not config.exists()
    if prefix and prefix[0] == "profile":
        assert "Prerequisites" not in result
        assert "API, authorization or database failure" not in result


def test_prof_015_persistent_selection_installed_executable(
    profile_files: tuple[Path, Path], tmp_path: Path,
) -> None:
    config, state = profile_files
    original = config.read_bytes()
    executable = Path(sys.executable).parent / "arkkan"
    for args, expected in [
        (["profile", "use", "staging"], "Active profile: staging"),
        (["profile", "current"], "Profile: staging"),
        (["profile", "reset"], "Configured default: development"),
        (["profile", "current"], "Source: configured default"),
    ]:
        result = subprocess.run([str(executable), *args], cwd=tmp_path, env=os.environ.copy(),
                                capture_output=True, text=True, check=False, timeout=10)
        assert result.returncode == 0 and expected in result.stdout and result.stderr == ""
    assert config.read_bytes() == original and tomllib.loads(state.read_text()) == {}


@pytest.mark.parametrize("port", [1, 65535])
def test_prof_017_valid_port_boundaries(
    port: int, profile_files: tuple[Path, Path], capsys: pytest.CaptureFixture[str],
) -> None:
    config, _ = profile_files
    config.write_text(f"[profiles.p]\ndatabase='d'\nuser='u'\nport={port}\n", encoding="utf-8")
    assert _cli._main(["profile", "list"]) == 0
    assert str(port) in capsys.readouterr().out


@pytest.mark.parametrize("command", [("list",), ("current",), ("use", "staging"), ("reset",)])
def test_prof_018_unreadable_state_override_and_recovery_refusal(
    command: tuple[str, ...], profile_files: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _, state = profile_files
    _state(state, 'active_profile="staging"')
    before = state.read_bytes()
    original_open = os.open
    def open_file(path: str | Path, *args: Any, **kwargs: Any) -> int:
        if path == state:
            raise PermissionError("private diagnostic")
        return original_open(path, *args, **kwargs)
    monkeypatch.setattr(profiles.os, "open", open_file)
    double = _mock_read(monkeypatch)
    assert _cli._main(["--profile", "development", "resource", "get", "slug"]) == 0
    assert capsys.readouterr().out == "arkkan_dev"
    assert "private diagnostic" not in _local_failure(["profile", *command], capsys)
    assert "private diagnostic" not in _local_failure(["resource", "get", "slug"], capsys)
    assert state.read_bytes() == before and double.call_count == 1


@pytest.mark.parametrize("problem", ["directory", "fifo", "invalid-utf8", "unreadable"])
def test_prof_019_invalid_configuration_file_types(
    problem: str, profile_files: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    config, _ = profile_files
    if problem == "directory":
        config.unlink()
        config.mkdir()
    elif problem == "fifo":
        config.unlink()
        os.mkfifo(config, 0o600)
    elif problem == "invalid-utf8":
        config.write_bytes(b"secret\xff")
    else:
        original_open = os.open
        def open_file(path: str | Path, *args: Any, **kwargs: Any) -> int:
            if path == config:
                raise PermissionError("secret")
            return original_open(path, *args, **kwargs)
        monkeypatch.setattr(profiles.os, "open", open_file)
    assert "secret" not in _local_failure(["profile", "list"], capsys)


def test_prof_020_init_symlink_and_publication_failure(
    profile_files: tuple[Path, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    config, _ = profile_files
    config.unlink()
    target = tmp_path / "other-config"
    target.write_text("do not modify", encoding="utf-8")
    config.symlink_to(target)
    assert "already exists" in _local_failure(["config", "init"], capsys)
    assert config.is_symlink() and target.read_text() == "do not modify"
    config.unlink()
    monkeypatch.setattr(profiles.os, "link", Mock(side_effect=PermissionError("private diagnostic")))
    assert "private diagnostic" not in _local_failure(["config", "init"], capsys)
    assert not config.exists() and not list(config.parent.iterdir())


def test_prof_021_connection_settings_restore_on_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PGUSER", "direct_user")
    monkeypatch.setenv("PGPASSWORD", "DUMMY_SECRET")
    original = dict(os.environ)
    double = Mock(side_effect=RuntimeError("test failure"))
    monkeypatch.setattr(arkkan, "get_resource_content", double)
    with pytest.raises(RuntimeError, match="test failure"):
        _cli._main(["resource", "get", "slug"])
    assert dict(os.environ) == original


def test_prof_022_output_failure_reports_applied_state_change(
    profile_files: tuple[Path, Path], tmp_path: Path,
) -> None:
    _, state = profile_files
    executable = Path(sys.executable).parent / "arkkan"
    read_fd, write_fd = os.pipe()
    os.close(read_fd)
    with os.fdopen(write_fd, "wb") as destination:
        result = subprocess.run([str(executable), "profile", "use", "staging"],
                                cwd=tmp_path, env=os.environ.copy(), stdout=destination,
                                stderr=subprocess.PIPE, check=False, timeout=10)
    assert result.returncode == 2
    assert b"local file changes may already have been applied" in result.stderr
    assert b"Traceback" not in result.stderr
    assert tomllib.loads(state.read_text()) == {"active_profile": "staging"}
