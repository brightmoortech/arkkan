"""CLI boundary tests; public API doubles and no database connections."""

import argparse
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

pytestmark = pytest.mark.usefixtures("cli_configuration")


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
    assert "\nUsage\n\n  arkkan" in captured.out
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
    cli_configuration: Path,
) -> None:
    cli_configuration.unlink()
    monkeypatch.setenv("PGDATABASE", "inherited")
    monkeypatch.setenv("PGUSER", "inherited")
    with pytest.raises(SystemExit) as error:
        _cli._main(["resource", "get", "slug", "-j"])
    assert error.value.code == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "arkkan config init" in captured.err
    assert str(cli_configuration) in captured.err
    assert "usage:" not in captured.err.lower()
    assert "-h for help" not in captured.err


def test_s5_008_installed_entry_point(tmp_path: Path) -> None:
    executable = Path(sys.executable).parent / "arkkan"
    environment = {key: value for key, value in os.environ.items() if not key.startswith("PG")}
    result = subprocess.run(
        [str(executable), "resource", "get", "--help"],
        cwd=tmp_path, env=environment, capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0
    assert "\nUsage\n\n  arkkan [--profile PROFILE] resource get" in result.stdout
    assert "-m MODE" in result.stdout
    assert result.stderr == ""


@pytest.mark.parametrize("prefix", [
    [], ["resource"], ["type"],
    ["resource", "get", "slug"], ["resource", "list", "-t", "task"],
    ["resource", "default", "slug"], ["resource", "info", "slug"],
    ["resource", "add", "slug", "v1"], ["resource", "update", "slug", "-d", "x"],
    ["type", "list"], ["type", "add", "custom"], ["type", "update", "custom", "-d", "x"],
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
    assert b"usage:" not in result.stderr.lower()
    assert b" -h for help." in result.stderr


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


# The public command inventory comes from TECHNICAL_REQ's CLI command table,
# independently of the renderer's action metadata.
_HELP_OPTIONS = [
    ((), {"--profile PROFILE", "-v, --version"}),
    (("resource",), set()),
    (("type",), set()),
    (("resource", "get"), {"SLUG", "-j", "-v VERSION", "-m MODE"}),
    (("resource", "list"), {"-t TYPE", "-j"}),
    (("resource", "default"), {"SLUG", "-j"}),
    (("resource", "info"), {"SLUG", "-j"}),
    (("resource", "add"), {
        "SLUG", "VERSION", "-t TYPE", "-n NAME", "-d DESCRIPTION",
        "-i VERSION_INFO", "-s STATE", "-f FILE", "-j",
    }),
    (("resource", "update"), {
        "SLUG", "-v VERSION", "-n NAME", "--clear-name", "-d DESCRIPTION",
        "--clear-description", "-i VERSION_INFO", "--clear-info", "-j",
    }),
    (("resource", "delete-version"), {"SLUG", "-v VERSION", "-j"}),
    (("resource", "delete-obsolete"), {"SLUG", "-j"}),
    (("resource", "cleanup"), {"-j"}),
    (("resource", "delete"), {"SLUG", "-j"}),
    (("resource", "state"), {"SLUG", "-v VERSION", "-s STATE", "-F", "-j"}),
    (("resource", "state-all"), {"SLUG", "-s STATE", "-j"}),
    (("resource", "state-matching"), {"SLUG", "-g STATE", "-s STATE", "-j"}),
    (("type", "list"), {"-j"}),
    (("type", "add"), {"TYPE", "-d DESCRIPTION", "-j"}),
    (("type", "update"), {"TYPE", "-d DESCRIPTION", "--clear-description", "-j"}),
    (("type", "delete"), {"TYPE", "-j"}),
]


@pytest.mark.parametrize("prefix,expected_options", _HELP_OPTIONS)
def test_s5_036_help_layout(
    prefix: tuple[str, ...], expected_options: set[str],
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    doubles = [Mock() for _ in arkkan.__all__]
    for name, double in zip(arkkan.__all__, doubles):
        monkeypatch.setattr(arkkan, name, double)
    for name in ("PGDATABASE", "PGUSER", "PGPASSFILE"):
        monkeypatch.delenv(name, raising=False)
    outputs = []
    for width in ("40", "120"):
        monkeypatch.setenv("COLUMNS", width)
        for flag in ("-h", "--help"):
            with pytest.raises(SystemExit) as error:
                _cli._main([*prefix, flag])
            assert error.value.code == 0
            captured = capsys.readouterr()
            assert captured.err == ""
            outputs.append(captured.out)
    output = outputs[0]
    assert all(candidate == output for candidate in outputs)
    assert not any(double.called for double in doubles)
    assert output.startswith("\nUsage\n\n  arkkan")
    assert output.endswith("\n\n") and not output.endswith("\n\n\n")
    assert not output.startswith("\n\n")
    assert "Arkkan" not in output
    assert all(line == line.rstrip() and "\t" not in line for line in output.splitlines())
    assert "\n\n\n" not in output
    headings = [line for line in output.splitlines() if line and not line.startswith(" ")]
    expected_headings = ["Usage", "Purpose"]
    if not prefix:
        expected_headings.append("Commands")
    elif len(prefix) == 1:
        expected_headings.append("Subcommands")
    expected_headings.append("Options")
    if len(prefix) == 2 and prefix not in {
        ("resource", "get"), ("resource", "list"), ("resource", "default"), ("resource", "info"),
        ("type", "list"),
    }:
        expected_headings.append("Prerequisites")
    expected_headings.append("Exit Codes")
    assert headings == expected_headings
    for heading in headings:
        assert f"\n{heading}\n\n" in output
    options = output.split("\nOptions\n\n", 1)[1]
    for heading in ("Prerequisites", "Exit Codes"):
        options = options.split(f"\n\n{heading}\n", 1)[0]
    option_lines = [""] + options.splitlines()
    entries = set()
    for index, line in enumerate(option_lines):
        if line.startswith("  ") and not line.startswith("   "):
            assert option_lines[index - 1] == ""
            assert option_lines[index + 1].startswith("    ")
            assert option_lines[index + 1].strip()
            entries.add(line.strip())
    assert entries == expected_options | {"-h, --help"}
    if len(prefix) < 2:
        expected_commands = {
            (): {"resource", "type", "config", "profile"},
            ("resource",): {
                "get", "list", "default", "info", "add", "update", "delete-version",
                "delete-obsolete", "cleanup", "delete", "state", "state-all", "state-matching",
            },
            ("type",): {"list", "add", "update", "delete"},
        }[prefix]
        heading = "Commands" if not prefix else "Subcommands"
        menu = output.split(f"\n{heading}\n\n", 1)[1].split("\n\n", 1)[0]
        assert {line.split()[0] for line in menu.splitlines()
                if line.startswith("  ") and not line.startswith("   ")} == expected_commands


@pytest.mark.parametrize("flag", ["-v", "--version"])
def test_cli_version_offline(
    flag: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    from importlib.metadata import version
    monkeypatch.setattr(
        _cli.profiles, "_paths", Mock(side_effect=AssertionError("unexpected configuration access")),
    )
    with pytest.raises(SystemExit) as error:
        _cli._main([flag])
    assert error.value.code == 0
    captured = capsys.readouterr()
    assert captured.out == f"arkkan {version('arkkan')}\n"
    assert captured.err == ""



def test_cli_version_missing_metadata(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    from importlib.metadata import PackageNotFoundError
    monkeypatch.setattr(_cli, "version", Mock(side_effect=PackageNotFoundError("arkkan")))
    with pytest.raises(SystemExit) as error:
        _cli._main(["--version"])
    assert error.value.code == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Reinstall arkkan" in captured.err


@pytest.mark.parametrize("prefix,expected", [
    (("resource", "get"), (
        "Only enabled and enabled_default versions are available for retrieval.",
        "Empty content is a successful result.",
        "Default: Retrieved content only, without metadata or added newlines.",
        "Default: Retrieve only the default version.",
        "Requires -v.",
        "strict Retrieve only the specified version.",
        "version_priority Use specified version if available; else default.",
        "default_priority Use default if available; else specified version.",
        "Default: strict when -v is supplied.",
        "Return an error if no version qualifies.",
    )),
    (("resource", "list"), ("regardless of their number of versions or version states", "Required.")),
    (("type", "list"), ("View all resource types", "protected system type", "ascending slug order")),
    (("resource", "default"), ("without retrieving its content", "resource or its default is absent")),
    (("resource", "info"), ("Includes disabled and obsolete versions, but not version content." ,)),
    (("resource", "add"), (
        "Content cannot be changed after creation", "unique within the resource",
        "Required for a new resource", "must match the existing type",
        "Default: Use the existing type", "Ignored for an existing resource.",
        "disabled, enabled, or enabled_default", "demotes the previous default to enabled",
        "Default: disabled.", "UTF-8 file", "Use - to read standard input", "Default: Empty content.",
    )),
    (("resource", "update"), (
        "Supply at least one field to set or clear", "omitted fields remain unchanged",
        "Required with -i or --clear-info; invalid without either.",
        "An empty string is retained as an empty value.",
        "Clear the resource display name (set it to null).", "Cannot be combined with -n.",
        "Clear the resource description (set it to null).", "Cannot be combined with -d.",
        "Clear the version information (set it to null). Requires -v.",
    )),
    (("resource", "delete-version"), ("Permanently delete one obsolete resource version", "Preserve its resource definition")),
    (("resource", "delete-obsolete"), ("Permanently delete all obsolete versions", "Preserve its resource definition")),
    (("resource", "cleanup"), ("Permanently delete obsolete versions across all resources", "Preserve all resource definitions")),
    (("resource", "delete"), ("no versions or all its versions are obsolete", "resource type is preserved")),
    (("resource", "state"), (
        "Selecting enabled_default demotes the previous default to enabled.",
        "enabled -> enabled_default, disabled", "enabled_default -> enabled, disabled",
        "disabled -> enabled, enabled_default, obsolete", "obsolete -> disabled",
        "Allow the default version to lose its default status without a replacement.",
        "Does not override any other state transition or lifecycle rule.",
    )),
    (("resource", "state-all"), ("every version of a resource in one transaction", "Reject the entire operation", "current default would be removed")),
    (("resource", "state-matching"), ("versions that match the source state", "Reject the entire operation", "demotes the previous default to enabled", "No matching versions is a successful result")),
    (("type", "add"), ("unique, immutable slug", "Default: No description.")),
    (("type", "update"), ("Specify exactly one of -d or --clear-description.", "An empty string is retained as an empty value.", "Clear the resource type description (set it to null).")),
    (("type", "delete"), ("Permanently delete an unused administrator-created resource type.", "System types and types referenced by resources cannot be deleted.")),
])
def test_s5_037_help_semantics(
    prefix: tuple[str, ...], expected: tuple[str, ...],
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as error:
        _cli._main([*prefix, "--help"])
    assert error.value.code == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    normalized = " ".join(captured.out.split())
    for phrase in expected:
        assert phrase in normalized
    assert "Write the complete API response as JSON to standard output." in normalized
    assert "0 Successful execution 1 API, authorization or database failure 2 Invalid arguments, configuration or local failure" in normalized
    if prefix in (("resource", "get"), ("resource", "list"), ("resource", "default"),
                  ("resource", "info"), ("type", "list")):
        assert "Prerequisites" not in normalized
        assert "committed database changes" not in normalized
    else:
        assert "Administrative access to the selected database is required." in normalized
        assert "committed database changes" not in normalized


@pytest.mark.parametrize("prefix", [
    *(prefix for prefix, _ in _HELP_OPTIONS),
    ("config",), ("config", "init"),
    ("profile",), ("profile", "list"), ("profile", "current"),
    ("profile", "use"), ("profile", "reset"),
])
def test_help_prerequisites_and_removed_sections(prefix: tuple[str, ...]) -> None:
    parser = _cli._parser([])
    for name in prefix:
        subparsers = next(action for action in parser._actions
                          if isinstance(action, argparse._SubParsersAction))
        parser = subparsers.choices[name]
    output = parser.format_help()
    assert "Failure Handling" not in output
    assert "Error Handling" not in output
    assert "Do not supply passwords as command-line options" not in output
    assert "committed database changes" not in output
    assert "PGPASSFILE" not in output
    assert "In the connection profile, set user to" not in output
    if not prefix:
        assert "Usage\n\n  arkkan [--profile PROFILE] {resource,type} SUBCOMMAND [ARGS]\n" in output
        assert "  arkkan {config,profile} SUBCOMMAND [ARGS]\n" in output
        assert "Prerequisites" not in output
    elif prefix[0] in ("resource", "type"):
        assert "  arkkan [--profile PROFILE] " + " ".join(prefix) in output
        assert "~/.config/arkkan/cli.config.toml" not in output
    else:
        assert "Prerequisites" not in output
        assert "  arkkan " + " ".join(prefix) in output


@pytest.mark.parametrize("arguments,help_command", [
    ([], "arkkan"), (["config"], "arkkan config"),
    (["resource", "unknown"], "arkkan resource"),
    (["resource", "get"], "arkkan resource get"),
    (["resource", "get", "slug", "--bad"], "arkkan resource get"),
    (["resource", "get", "slug", "-m", "strict"], "arkkan resource get"),
    (["profile", "use"], "arkkan profile use"),
    (["--profile", "p", "config", "init"], "arkkan config init"),
])
def test_concise_syntax_errors(
    arguments: list[str], help_command: str, capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as error:
        _cli._main(arguments)
    assert error.value.code == 2
    result = capsys.readouterr()
    assert not result.out
    assert result.err.startswith("arkkan: error: ")
    assert result.err.splitlines()[-1] == f"Use {help_command} -h for help."
    assert len(result.err.splitlines()) == 2
    assert "usage:" not in result.err.lower()


@pytest.mark.parametrize("json_output", [False, True])
def test_typelist_004_cli_output(monkeypatch: pytest.MonkeyPatch,
                                 capsys: pytest.CaptureFixture[str], json_output: bool) -> None:
    data = [
        {"slug": "custom", "is_system": False, "description": None},
        {"slug": "role", "is_system": True, "description": "Role description"},
        {"slug": "task", "is_system": True, "description": "line\nsecond"},
        {"slug": "zero", "is_system": False, "description": ""},
    ]
    response = _response("list_resource_types", data)
    double = Mock(return_value=response)
    monkeypatch.setattr(arkkan, "list_resource_types", double)
    assert _cli._main(["type", "list", *(["-j"] if json_output else [])]) == 0
    double.assert_called_once_with()
    captured = capsys.readouterr()
    assert captured.err == ""
    if json_output:
        assert json.loads(captured.out) == response
    else:
        assert captured.out == (
            'SLUG    SYSTEM  DESCRIPTION\n'
            'custom  No      (unset)\n'
            'role    Yes     Role description\n'
            'task    Yes     "line\\nsecond"\n'
            'zero    No\n'
        )


@pytest.mark.parametrize("argument", ["task", "-t", "--unknown"])
def test_typelist_005_cli_rejects_arguments(monkeypatch: pytest.MonkeyPatch,
                                            capsys: pytest.CaptureFixture[str], argument: str) -> None:
    double = Mock()
    monkeypatch.setattr(arkkan, "list_resource_types", double)
    with pytest.raises(SystemExit) as error:
        _cli._main(["type", "list", argument])
    assert error.value.code == 2
    double.assert_not_called()
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Use arkkan type list -h for help." in captured.err


@pytest.mark.parametrize("json_output", [False, True])
def test_typelist_006_cli_error(monkeypatch: pytest.MonkeyPatch,
                                capsys: pytest.CaptureFixture[str], json_output: bool) -> None:
    response = {"operation_name": "list_resource_types", "message_type": "response",
                "result": "error", "reason": "Database unavailable."}
    monkeypatch.setattr(arkkan, "list_resource_types", Mock(return_value=response))
    assert _cli._main(["type", "list", *(["-j"] if json_output else [])]) == 1
    captured = capsys.readouterr()
    if json_output:
        assert json.loads(captured.out) == response and captured.err == ""
    else:
        assert captured.out == "" and captured.err == "arkkan: Database unavailable.\n"


def test_typelist_007_empty_result(monkeypatch: pytest.MonkeyPatch,
                                   capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(arkkan, "list_resource_types", Mock(return_value=_response(
        "list_resource_types", [])))
    assert _cli._main(["type", "list"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "SLUG  SYSTEM  DESCRIPTION\n" and captured.err == ""
