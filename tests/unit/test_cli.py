"""CLI boundary tests; public API doubles and no database connections."""

import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any
from unittest.mock import Mock

import pytest

import arkkan
from arkkan import _api, _cli


@pytest.fixture(autouse=True)
def _no_database(monkeypatch: pytest.MonkeyPatch) -> None:
    def reject(*args: object, **kwargs: object) -> None:
        pytest.fail("CLI unit test attempted a database connection")

    monkeypatch.setattr(_api.psycopg, "connect", reject)


def _response(operation: str, data: Any) -> dict[str, Any]:
    return {
        "operation_name": operation, "message_type": "response",
        "result": "success", "data": data,
    }


@pytest.mark.parametrize("arguments", [
    [], ["resource"], ["type"], ["setup"], ["resource", "unknown"],
    ["resource", "get"], ["resource", "get", "slug", "extra"],
    ["resource", "get", "slug", "-v"],
    ["resource", "get", "slug", "-m", "strict"],
    ["resource", "get", "slug", "-v", "v1", "-m", "STRICT"],
    ["resource", "get", "slug", "--password", "not-a-secret"],
    ["resource", "get", "slug", "--hel"],
    ["resource", "list"], ["resource", "list", "-t"],
    ["resource", "list", "slug", "-t", "task"],
    ["resource", "default", "slug", "-v", "v1"],
    ["resource", "info", "slug", "-m", "strict"],
    ["-j", "resource", "info", "slug"],
])
def test_s5_001_invalid_arguments(
    arguments: list[str], capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    doubles = [Mock() for _ in arkkan.__all__]
    for name, double in zip(arkkan.__all__, doubles):
        monkeypatch.setattr(arkkan, name, double)
    with pytest.raises(SystemExit) as error:
        _cli._main(arguments)
    assert error.value.code == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "error:" in captured.err
    assert all(not double.called for double in doubles)


@pytest.mark.parametrize("prefix", [
    [], ["resource"], ["type"], ["resource", "get"],
    ["resource", "list"], ["resource", "default"], ["resource", "info"],
])
@pytest.mark.parametrize("flag", ["-h", "--help"])
def test_s5_002_help(
    prefix: list[str], flag: str, capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as error:
        _cli._main([*prefix, flag])
    assert error.value.code == 0
    captured = capsys.readouterr()
    assert "usage: arkkan" in captured.out
    assert captured.err == ""


@pytest.mark.parametrize("arguments,operation,parameters", [
    (["get", " Slug 雪 "], "get_resource_content", (" Slug 雪 ",)),
    (["get", "slug", "-v", "opaque"], "get_resource_content", ("slug", "opaque")),
    *[(["get", "slug", "-v", "v1", "-m", mode],
       "get_resource_content", ("slug", "v1", mode))
      for mode in ("strict", "version_priority", "default_priority")],
    (["get", "", "-v", ""], "get_resource_content", ("", "")),
    (["list", "-t", " Task 雪 "], "list_resources_matching_type", (" Task 雪 ",)),
    (["default", "slug"], "get_resource_version_default", ("slug",)),
    (["info", "quote'; --"], "get_resource_info", ("quote'; --",)),
])
def test_s5_003_read_mapping(
    arguments: list[str], operation: str, parameters: tuple[str, ...],
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    response = _response(operation, {"sentinel": "雪", "optional": None})
    double = Mock(return_value=response)
    monkeypatch.setattr(arkkan, operation, double)
    assert _cli._main(["resource", *arguments, "-j"]) == 0
    double.assert_called_once_with(*parameters)
    captured = capsys.readouterr()
    assert json.loads(captured.out) == response
    assert captured.err == ""


@pytest.mark.parametrize("json_output", [False, True])
@pytest.mark.parametrize("content", ["", "hello", "雪\n", "line\r\n\n", "  \t"])
def test_s5_004_exact_content(
    content: str, json_output: bool, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(arkkan, "get_resource_content", Mock(return_value=_response(
        "get_resource_content",
        {"slug": "slug", "version": "v1", "state": "enabled", "content": content},
    )))
    arguments = ["resource", "get", "slug", *(["-j"] if json_output else [])]
    assert _cli._main(arguments) == 0
    captured = capsys.readouterr()
    if json_output:
        assert json.loads(captured.out)["data"]["content"] == content
    else:
        assert captured.out == content
    assert captured.err == ""


@pytest.mark.parametrize("command,operation,data,expected", [
    (["list", "-t", "task"], "list_resources_matching_type", [], "No resources found.\n"),
    (["list", "-t", "task"], "list_resources_matching_type",
     [{"slug": "slug", "name": "Name", "description": "Description"},
      {"slug": "empty", "name": None, "description": None}],
     "slug: Name\n  Description: Description\nempty: \n"),
    (["default", "slug"], "get_resource_version_default",
     {"slug": "slug", "version": "v1"}, "slug: v1\n"),
    (["info", "slug"], "get_resource_info",
     {"slug": "slug", "type_slug": "task", "name": None, "description": "", "versions": []},
     "Resource: slug\nType: task\nName: (unset)\nDescription: \nVersions:\n  None\n"),
    (["info", "slug"], "get_resource_info",
     {"slug": "slug", "type_slug": "task", "name": "Name", "description": None,
      "versions": [{"version": "v1", "state": "disabled", "created_at": "2026-11-26T00:00:00Z"}]},
     "Resource: slug\nType: task\nName: Name\nDescription: (unset)\nVersions:\n  v1: disabled (2026-11-26T00:00:00Z)\n"),
])
def test_s5_005_metadata_output(
    command: list[str], operation: str, data: Any, expected: str,
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(arkkan, operation, Mock(return_value=_response(operation, data)))
    assert _cli._main(["resource", *command]) == 0
    captured = capsys.readouterr()
    assert captured.out == expected
    assert captured.err == ""


@pytest.mark.parametrize("command,operation", [
    (["get", "slug"], "get_resource_content"),
    (["list", "-t", "task"], "list_resources_matching_type"),
    (["default", "slug"], "get_resource_version_default"),
    (["info", "slug"], "get_resource_info"),
])
@pytest.mark.parametrize("json_output", [False, True])
def test_s5_006_api_error_output(
    command: list[str], operation: str, json_output: bool,
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    response = {"operation_name": operation, "message_type": "response",
                "result": "error", "reason": "Permission denied."}
    monkeypatch.setattr(arkkan, operation, Mock(return_value=response))
    assert _cli._main(["resource", *command, *(["-j"] if json_output else [])]) == 1
    captured = capsys.readouterr()
    if json_output:
        assert json.loads(captured.out) == response
        assert captured.err == ""
    else:
        assert captured.out == ""
        assert captured.err == "arkkan: Permission denied.\n"


def test_s5_007_missing_configuration(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.delenv("PGDATABASE", raising=False)
    monkeypatch.delenv("PGUSER", raising=False)
    assert _cli._main(["resource", "get", "slug", "-j"]) == 1
    captured = capsys.readouterr()
    response = json.loads(captured.out)
    assert response["result"] == "error"
    assert "PGDATABASE" in response["reason"]
    assert captured.err == ""


def test_s5_008_installed_entry_point(tmp_path: Path) -> None:
    executable = Path(sys.executable).parent / "arkkan"
    environment = {key: value for key, value in os.environ.items() if not key.startswith("PG")}
    result = subprocess.run(
        [str(executable), "resource", "get", "--help"],
        cwd=tmp_path, env=environment, capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0
    assert "usage: arkkan resource get" in result.stdout
    assert "-m MODE" in result.stdout
    assert result.stderr == ""


@pytest.mark.parametrize("prefix", [
    [], ["resource"], ["type"],
    ["resource", "get", "slug"], ["resource", "list", "-t", "task"],
    ["resource", "default", "slug"], ["resource", "info", "slug"],
    ["resource", "add", "slug", "v1"], ["resource", "update", "slug", "-d", "x"],
    ["type", "add", "custom"], ["type", "update", "custom", "-d", "x"],
    ["type", "delete", "custom"], ["resource", "delete-version", "slug", "-v", "v1"],
    ["resource", "delete-obsolete", "slug"], ["resource", "cleanup"],
    ["resource", "delete", "slug"],
    ["resource", "state", "slug", "-v", "v1", "-s", "disabled"],
    ["resource", "state-all", "slug", "-s", "disabled"],
    ["resource", "state-matching", "slug", "-g", "enabled", "-s", "disabled"],
])
@pytest.mark.parametrize("inline", [False, True])
def test_s5_030_password_diagnostics(prefix: list[str], inline: bool, tmp_path: Path) -> None:
    secret = "AUDIT_DUMMY_PASSWORD\n'\\雪"
    password = [f"--password={secret}"] if inline else ["--password", secret]
    environment = {key: value for key, value in os.environ.items() if not key.startswith("PG")}
    result = subprocess.run(
        [str(Path(sys.executable).parent / "arkkan"), *prefix, *password],
        cwd=tmp_path, env=environment, capture_output=True, timeout=10, check=False,
    )
    assert result.returncode == 2
    assert result.stdout == b""
    assert b"AUDIT_DUMMY_PASSWORD" not in result.stderr
    assert b"Traceback" not in result.stderr
    assert b"password options are not supported" in result.stderr
    assert b"PGPASSFILE" in result.stderr
    assert b"usage:" in result.stderr


@pytest.mark.parametrize("arguments", [
    ["--password", "AUDIT_DUMMY_PASSWORD", "resource", "get", "slug", "-m", "bad"],
    ["resource", "--password=AUDIT_DUMMY_PASSWORD", "get", "slug", "-v"],
    ["resource", "get", "slug", "--", "--password", "AUDIT_DUMMY_PASSWORD"],
    ["resource", "get", "slug", "-v", "v1", "-m", "--password=AUDIT_DUMMY_PASSWORD"],
])
def test_s5_031_nested_password_errors(
    arguments: list[str], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    doubles = [Mock() for _ in arkkan.__all__]
    for name, double in zip(arkkan.__all__, doubles):
        monkeypatch.setattr(arkkan, name, double)
    with pytest.raises(SystemExit) as error:
        _cli._main(arguments)
    assert error.value.code == 2
    captured = capsys.readouterr()
    assert captured.out == "" and "AUDIT_DUMMY_PASSWORD" not in captured.err
    assert "PGPASSFILE" in captured.err
    assert all(not double.called for double in doubles)


@pytest.mark.parametrize("slug", ["--password", "--password=literal"])
def test_s5_032_password_like_literal(
    slug: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    response = _response("get_resource_content", {"content": "literal content"})
    double = Mock(return_value=response)
    monkeypatch.setattr(arkkan, "get_resource_content", double)
    assert _cli._main(["resource", "get", "--", slug]) == 0
    double.assert_called_once_with(slug)
    assert capsys.readouterr().out == "literal content"


# Only the public API response is doubled in this child. Real Python text I/O,
# environment initialization, CLI parsing, rendering and shutdown are exercised.
_OUTPUT_CHILD = """
import json, sys
import arkkan
from arkkan import _api, _cli

def reject(*args, **kwargs):
    raise AssertionError('Output test attempted a database connection')

_api.psycopg.connect = reject
response = json.loads(sys.stdin.buffer.read())
setattr(arkkan, response['operation_name'], lambda *args, **kwargs: response)
sys.exit(_cli._main(sys.argv[1:]))
"""


@pytest.mark.parametrize("encoding", ["ascii", "latin-1", "ascii:backslashreplace"])
@pytest.mark.parametrize("json_output", [False, True])
@pytest.mark.parametrize("scenario", ["content", "empty", "metadata", "error"])
def test_s5_033_unicode_subprocess_output(
    encoding: str, json_output: bool, scenario: str, tmp_path: Path,
) -> None:
    content = "\ufeff雪 العربية 😀\r\n  \t\n"
    response = _response("get_resource_content", {
        "slug": "slug", "version": "v1", "state": "enabled",
        "content": "" if scenario == "empty" else content,
    })
    command = ["resource", "get", "slug"]
    expected = response["data"]["content"].encode("utf-8")
    if scenario == "metadata":
        response = _response("list_resources_matching_type", [
            {"slug": "雪", "name": "العربية", "description": "😀"},
        ])
        command = ["resource", "list", "-t", "task"]
        expected = "雪: العربية\n  Description: 😀\n".encode("utf-8")
    elif scenario == "error":
        response = {"operation_name": "get_resource_content", "message_type": "response",
                    "result": "error", "reason": "Unavailable: 雪"}
        expected = "arkkan: Unavailable: 雪\n".encode("utf-8")
    result = subprocess.run(
        [sys.executable, "-c", _OUTPUT_CHILD, *command, *(["-j"] if json_output else [])],
        input=json.dumps(response).encode("ascii"), capture_output=True, cwd=tmp_path,
        env={**os.environ, "PYTHONIOENCODING": encoding, "PYTHONUTF8": "0",
             "PYTHONCOERCECLOCALE": "0", "LC_ALL": "C"}, timeout=10, check=False,
    )
    assert result.returncode == (1 if scenario == "error" else 0), result.stderr
    if json_output:
        assert json.loads(result.stdout.decode("utf-8")) == response
        assert result.stderr == b""
    elif scenario == "error":
        assert result.stdout == b"" and result.stderr == expected
    else:
        assert result.stdout == expected and result.stderr == b""


@pytest.mark.parametrize("command", [["resource", "get", "slug"], ["--help"]])
@pytest.mark.parametrize("large", [False, True])
def test_s5_034_closed_output_pipe(command: list[str], large: bool, tmp_path: Path) -> None:
    response = _response("get_resource_content", {"content": "private-content" * (10000 if large else 1)})
    read_fd, write_fd = os.pipe()
    os.close(read_fd)  # No reader before the child starts: deterministic EPIPE.
    with os.fdopen(write_fd, "wb") as destination:
        result = subprocess.run(
            [sys.executable, "-c", _OUTPUT_CHILD, *command],
            input=json.dumps(response).encode(), stdout=destination,
            stderr=subprocess.PIPE, cwd=tmp_path, timeout=10, check=False,
        )
    assert result.returncode == 2
    assert b"Cannot write command output" in result.stderr
    assert b"may already have committed" in result.stderr
    assert b"private-content" not in result.stderr
    assert b"Traceback" not in result.stderr and b"Exception ignored" not in result.stderr


@pytest.mark.parametrize("descriptor", [1, 2])
def test_s5_035_closed_output_descriptor(descriptor: int, tmp_path: Path) -> None:
    response = {"operation_name": "get_resource_content", "message_type": "response",
                "result": "error", "reason": "private-diagnostic"}
    child = _OUTPUT_CHILD.replace(
        "sys.exit(_cli._main(sys.argv[1:]))",
        f"import os; os.close({descriptor}); sys.exit(_cli._main(sys.argv[1:]))",
    )
    # stdout failure needs an actual result on stdout; stderr failure uses an API error.
    arguments = ["resource", "get", "slug", *(["-j"] if descriptor == 1 else [])]
    result = subprocess.run(
        [sys.executable, "-c", child, *arguments], input=json.dumps(response).encode(),
        cwd=tmp_path, capture_output=True, timeout=10, check=False,
    )
    assert result.returncode == 2
    assert result.stdout == b""
    assert b"Traceback" not in result.stderr and b"Exception ignored" not in result.stderr
    assert b"private-diagnostic" not in result.stderr
    if descriptor == 1:
        assert b"Cannot write command output" in result.stderr
    else:
        assert result.stderr == b""
