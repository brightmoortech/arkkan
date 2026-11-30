"""Command-line parsing and presentation through the public Python API."""

import argparse
from functools import partial
import io
import json
import os
from pathlib import Path
import sys
from textwrap import fill
from typing import Any

import arkkan


_HELP_WIDTH = 72
_SLUG_HELP = "Identify the resource by its exact slug."
_TYPE_HELP = "Identify the resource type by its exact slug."
_VERSION_HELP = "Identify the resource version by its exact identifier."
_JSON_HELP = (
    "Write the complete API response as JSON to standard output.\n\n"
    "Default: Human-readable output."
)
_GET_JSON_HELP = (
    "Write the complete API response as JSON to standard output.\n\n"
    "Default: Retrieved content only, without metadata or added newlines."
)
_STATES = "enabled, enabled_default, disabled, or obsolete."
_TRANSITIONS = (
    "Allowed transitions (current state -> target state):\n\n"
    "  enabled         -> enabled_default, disabled\n"
    "  enabled_default -> enabled, disabled\n"
    "  disabled        -> enabled, enabled_default, obsolete\n"
    "  obsolete        -> disabled"
)


def _help_text(value: str, indentation: int) -> str:
    """Wrap authored help lines, preserving paragraphs and nested choices."""
    lines: list[str] = []
    for line in value.splitlines():
        if not line.strip():
            lines.append("")
            continue
        indent = " " * (indentation + len(line) - len(line.lstrip()))
        continuation = indent
        if line.lstrip().startswith("Default: "):
            continuation += " " * len("Default: ")
        lines.append(fill(
            line.strip(), width=_HELP_WIDTH, initial_indent=indent,
            subsequent_indent=continuation, break_long_words=False,
            break_on_hyphens=False,
        ))
    return "\n".join(lines)


class _ArgumentParser(argparse.ArgumentParser):
    """Render project help while retaining argparse validation and safe errors."""

    def __init__(
        self, *, password_supplied: bool,
        read_only_help: bool | None = None, **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self._password_supplied = password_supplied
        # Presentation metadata only; PostgreSQL still enforces authorization.
        self._read_only_help = read_only_help

    def error(self, message: str) -> None:
        if self._password_supplied:
            message = ("invalid arguments; password options are not supported."
                       " "
                       "Use PGPASSFILE and --help.")
        super().error(message)

    def format_help(self) -> str:
        # Read the registered argparse actions rather than maintain a second
        # command/option inventory. The normal usage/error formatter is unchanged.
        subcommands = next((
            action for action in self._actions
            if isinstance(action, argparse._SubParsersAction)
        ), None)
        if subcommands is None:
            formatter = argparse.HelpFormatter(self.prog, width=_HELP_WIDTH - 2)
            formatter.add_usage(
                self.usage, self._actions, self._mutually_exclusive_groups, prefix="",
            )
            usage = "\n".join(
                f"  {line}" for line in formatter.format_help().strip().splitlines()
            )
        else:
            usage = f"  {self.prog} COMMAND ...\n  {self.prog} -h"

        entries: list[str] = []
        # List help, positional arguments, then named options in that order.
        actions = sorted(self._actions, key=lambda action: (
            0 if action.dest == "help" else 1 if not action.option_strings else 2
        ))
        for action in actions:
            if action.help == argparse.SUPPRESS:
                continue
            if isinstance(action, argparse._SubParsersAction):
                # The first paragraph of each purpose serves as its menu summary.
                choices = "\n\n".join(
                    f"      {name}\n"
                    + _help_text(choice.description.split("\n\n", 1)[0], 8)
                    for name, choice in action.choices.items()
                )
                entries.append(
                    "  COMMAND\n"
                    f"    Select a command. Use {self.prog} COMMAND -h for details."
                    f"\n\n{choices}"
                )
                continue
            label = ", ".join(action.option_strings)
            if not action.option_strings:
                label = action.metavar or action.dest.upper()
            elif action.nargs != 0:
                label += f" {action.metavar or action.dest.upper()}"
            description = (
                "Display this help information." if action.dest == "help" else action.help
            )
            entries.append(f"  {label}\n{_help_text(description, 4)}")

        if self._read_only_help is True:
            access = "  - Use arkkan_user or arkkan_admin."
        elif self._read_only_help is False:
            access = "  - Use arkkan_admin for administrative operations."
        else:
            access = (
                "  - Use arkkan_user for read operations or arkkan_admin for\n"
                "    read and administrative operations."
            )
        failure = (
            "Failure Handling\n\n"
            "  - API errors are reported on standard error, or on standard\n"
            "    output as JSON when -j is supplied to an operational "
            "command.\n"
            "  - Invalid arguments and local input failures stop the command\n"
            "    before it calls the API."
        )
        if self._read_only_help is not True:
            failure += (
                "\n  - An output failure does not undo committed database "
                "changes."
            )
        sections = [
            "Usage\n\n" + usage,
            "Purpose\n\n" + _help_text(self.description, 2),
            "Options\n\n" + "\n\n".join(entries),
            "Prerequisites\n\n"
            "  - Set PGDATABASE and PGUSER for operational commands. Set\n"
            "    PGHOST and PGPORT if libpq defaults are unsuitable.\n"
            "  - Use password-file authentication (PGPASSFILE or ~/.pgpass).\n"
            "    Do not supply passwords as command-line options.\n" + access,
            failure,
            "Exit Codes\n\n"
            "  0   Successful execution\n"
            "  1   API, authorization or database failure\n"
            "  2   Invalid arguments, local input or output failure",
        ]
        return "\n" + "\n\n\n".join(sections) + "\n\n"


def _metadata_option(
    parser: argparse.ArgumentParser, flag: str, field: str,
    clear_option: str, *, required: bool = False,
) -> None:
    options = parser.add_mutually_exclusive_group(required=required)
    labels = {
        "name": "resource display name",
        "description": "resource type description" if required else "resource description",
        "version_info": "version information",
    }
    label = labels[field]
    dependency = " Requires -v." if field == "version_info" else ""
    options.add_argument(
        flag, dest=field, default=argparse.SUPPRESS, metavar=field.upper(),
        help=f"Set the {label}. An empty string is retained as an empty value."
             f"{dependency} Cannot be combined with {clear_option}.",
    )
    options.add_argument(
        clear_option, dest=field, action="store_const", const=None,
        default=argparse.SUPPRESS,
        help=f"Clear the {label} (set it to null).{dependency} "
             f"Cannot be combined with {flag}.",
    )


def _parser(arguments: list[str]) -> argparse.ArgumentParser:
    # Share this flag with every parser: a nested error can occur before the
    # root reports an unknown option. Never retain or echo the supplied value.
    parser_type = partial(_ArgumentParser, password_supplied=any(
        argument == "--password" or argument.startswith("--password=")
        for argument in arguments
    ))
    parser = parser_type(
        prog="arkkan", allow_abbrev=False,
        description="Manage resource types, resources and versioned prompt "
                    "content.",
    )
    groups = parser.add_subparsers(dest="group", required=True, parser_class=parser_type)
    resource = groups.add_parser(
        "resource", help="Manage resources and retrieve content", allow_abbrev=False,
        description="Manage resources, their versions and lifecycle states. "
                    "Retrieve prompt content and metadata.",
    )
    commands = resource.add_subparsers(dest="command", required=True, parser_class=parser_type)
    for name, description in (
        ("get", "Retrieve the content of an available resource version.\n\n"
                "Only enabled and enabled_default versions are available for "
                "retrieval. "
                "Empty content is a successful result."),
        ("list", "List resources assigned to a resource type.\n\n"
                 "Includes resources regardless of their number of versions or"
                 " version states. "
                 "A registered type with no resources returns an empty list; "
                 "an unknown type is an error."),
        ("default", "Identify a resource's default version without retrieving "
                    "its content.\n\n"
                    "Returns an error if the resource or its default is "
                    "absent."),
        ("info", "Show resource metadata and version information.\n\n"
                 "List all version identifiers, states and creation times. "
                 "Includes disabled and obsolete versions, but not version "
                 "content. "
                 "A resource with no versions returns an empty version list."),
    ):
        command = commands.add_parser(
            name, help=description.split("\n\n", 1)[0],
            description=description, allow_abbrev=False, read_only_help=True,
        )
        command.add_argument("-j", action="store_true", help=(
            _GET_JSON_HELP if name == "get" else _JSON_HELP
        ))
        if name == "list":
            command.add_argument("-t", dest="type_slug", required=True, metavar="TYPE",
                                 help="Specify the registered resource type slug. Required.")
        else:
            command.add_argument("slug", metavar="SLUG", help=_SLUG_HELP)
        if name == "get":
            command.add_argument(
                "-v", dest="version", metavar="VERSION",
                help="Specify the resource version to retrieve. Without -m, "
                     "retrieve only "
                     "this version.\n\nDefault: Retrieve only the default "
                     "version.",
            )
            command.add_argument(
                "-m", dest="mode", metavar="MODE",
                choices=("strict", "version_priority", "default_priority"),
                help="Select the order in which available versions are "
                     "considered. "
                     "Requires -v.\n\n"
                     "  strict           Retrieve only the specified "
                     "version.\n"
                     "  version_priority Use specified version if available; "
                     "else default.\n"
                     "  default_priority Use default if available; else "
                     "specified version.\n\n"
                     "Return an error if no version qualifies.\n\n"
                     "Default: strict when -v is supplied.",
            )
    add = commands.add_parser(
        "add", help="Create a resource version", allow_abbrev=False,
        read_only_help=False,
        description="Create a resource version and its resource definition if "
                    "the resource is new.\n\n"
                    "Content cannot be changed after creation; changes require"
                    " a new version.",
    )
    add.add_argument("slug", metavar="SLUG", help=_SLUG_HELP)
    add.add_argument("version", metavar="VERSION",
                     help="Specify a new version identifier unique within the "
                          "resource.")
    add.add_argument("-t", dest="type_slug", metavar="TYPE",
                     help="Specify the registered resource type slug. Required"
                          " for a new "
                          "resource; must match the existing type if supplied "
                          "for an existing resource."
                          "\n\nDefault: Use the existing type when adding a "
                          "version to an existing resource.")
    add.add_argument("-n", dest="name", metavar="NAME",
                     help="Set the display name of a new resource. Ignored for"
                          " an existing resource."
                          "\n\nDefault: No display name for a new resource.")
    add.add_argument("-d", dest="description", metavar="DESCRIPTION",
                     help="Set the description of a new resource. Ignored for "
                          "an existing resource."
                          "\n\nDefault: No description for a new resource.")
    add.add_argument("-i", dest="version_info", metavar="VERSION_INFO",
                     help="Describe the changes introduced in the new version."
                          "\n\nDefault: No version information.")
    add.add_argument("-s", dest="state", default="disabled", metavar="STATE",
                     help="Set the initial lifecycle state: disabled, enabled,"
                          " or enabled_default. "
                          "Selecting enabled_default demotes the previous "
                          "default to enabled."
                          "\n\nDefault: disabled.")
    add.add_argument(
        "-f", dest="file", metavar="FILE",
        help="Read the complete version content from a UTF-8 file. Use - to "
             "read "
             "standard input. The source file is not modified."
             "\n\nDefault: Empty content.",
    )
    add.add_argument("-j", action="store_true", help=_JSON_HELP)

    update = commands.add_parser(
        "update", help="Update resource or version metadata", allow_abbrev=False,
        read_only_help=False,
        description="Update resource metadata or version "
                    "information.\n\nSupply at least one "
                    "field to set or clear; omitted fields remain unchanged. "
                    "Version content is not editable.",
    )
    update.add_argument("slug", metavar="SLUG", help=_SLUG_HELP)
    update.add_argument("-v", dest="version", metavar="VERSION",
                        help="Identify the version whose version information "
                             "is being updated. "
                             "Required with -i or --clear-info; invalid "
                             "without either.")
    _metadata_option(update, "-n", "name", "--clear-name")
    _metadata_option(update, "-d", "description", "--clear-description")
    _metadata_option(update, "-i", "version_info", "--clear-info")
    update.add_argument("-j", action="store_true", help=_JSON_HELP)

    for name, description in (
        ("delete-version", "Permanently delete one obsolete resource "
                           "version.\n\n"
                           "Preserve its resource definition, even if no "
                           "versions remain."),
        ("delete-obsolete", "Permanently delete all obsolete versions of the "
                            "specified resource.\n\n"
                            "Preserve its resource definition."),
        ("cleanup", "Permanently delete obsolete versions across all resources"
                    " in one transaction.\n\n"
                    "Preserve all resource definitions."),
        ("delete", "Permanently delete a resource definition and its "
                   "versions.\n\n"
                   "Allowed only when it has no versions or all its versions "
                   "are obsolete. "
                   "The resource type is preserved."),
        ("state", "Change the lifecycle state of one version.\n\n"
                  "Selecting enabled_default demotes the previous default to "
                  "enabled. "
                  "Invalid transitions are rejected."),
        ("state-all", "Change the lifecycle state of every version of a "
                      "resource in one transaction.\n\n"
                      "Reject the entire operation if any transition is "
                      "invalid, if more than one "
                      "version would become the default, or if the current "
                      "default would be removed. "
                      "A resource with no versions succeeds without changes."),
        ("state-matching", "Change the lifecycle state of versions that match "
                           "the source state in one transaction.\n\n"
                           "Reject the entire operation if any transition is "
                           "invalid, if more than one "
                           "version would become the default, or if the "
                           "selected versions include the current default. "
                           "Promoting a single matching version to "
                           "enabled_default demotes the previous default to "
                           "enabled. "
                           "No matching versions is a successful result "
                           "without changes."),
    ):
        command = commands.add_parser(
            name, help=description.split("\n\n", 1)[0],
            description=description, allow_abbrev=False, read_only_help=False,
        )
        command.add_argument("-j", action="store_true", help=_JSON_HELP)
        if name != "cleanup":
            command.add_argument("slug", metavar="SLUG", help=_SLUG_HELP)
        if name in ("delete-version", "state"):
            command.add_argument("-v", dest="version", required=True, metavar="VERSION",
                                 help=_VERSION_HELP + " Required.")
        if name in ("state", "state-all", "state-matching"):
            command.add_argument(
                "-s", dest="target_state", required=True, metavar="STATE",
                help="Specify the target lifecycle state. Required.\n\n" + _TRANSITIONS,
            )
        if name == "state-matching":
            command.add_argument(
                "-g", dest="source_state", required=True, metavar="STATE",
                help="Select versions currently in this lifecycle state: " + _STATES + " Required.",
            )
        if name == "state":
            command.add_argument(
                "-F", dest="force", action="store_true",
                help="Allow the default version to lose its default status "
                     "without a replacement. "
                     "Does not override any other state transition or "
                     "lifecycle rule."
                     "\n\nDefault: Require a replacement when removing the "
                     "default.",
            )

    resource_type = groups.add_parser(
        "type", help="Manage resource types", allow_abbrev=False,
        read_only_help=False,
        description="Create resource types, update their descriptions or "
                    "delete unused custom types.",
    )
    type_commands = resource_type.add_subparsers(dest="command", required=True, parser_class=parser_type)
    for name, description in (
        ("add", "Create an administrator-managed resource type with a unique, "
                "immutable slug."),
        ("update", "Replace or clear a resource type's description, including "
                   "for a system type.\n\n"
                   "Specify exactly one of -d or --clear-description."),
        ("delete", "Permanently delete an unused administrator-created "
                   "resource type.\n\n"
                   "System types and types referenced by resources cannot be "
                   "deleted."),
    ):
        command = type_commands.add_parser(
            name, help=description.split("\n\n", 1)[0],
            description=description, allow_abbrev=False, read_only_help=False,
        )
        command.add_argument("slug", metavar="TYPE", help=_TYPE_HELP)
        command.add_argument("-j", action="store_true", help=_JSON_HELP)
        if name == "add":
            command.add_argument("-d", dest="description", metavar="DESCRIPTION",
                                 help="Describe the new resource type."
                                      "\n\nDefault: No description.")
        elif name == "update":
            _metadata_option(
                command, "-d", "description", "--clear-description", required=True,
            )
    return parser


def _content(filename: str | None) -> str:
    if filename is None:
        return ""
    # Decode bytes explicitly: stdin's locale encoding and universal-newline
    # translation must not change the supplied UTF-8 content.
    try:
        if filename == "-":
            content = sys.stdin.buffer.read()
        else:
            content = Path(filename).read_bytes()
    except (OSError, ValueError) as error:
        raise ValueError(
            "Cannot read content; check the file or standard input."
        ) from error
    try:
        return content.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ValueError("Content must be valid UTF-8.") from error


def _write_response(
    args: argparse.Namespace, parser: argparse.ArgumentParser,
) -> dict[str, Any]:
    if args.group == "type":
        if args.command == "add":
            return arkkan.add_resource_type(args.slug, args.description)
        return arkkan.update_resource_type(args.slug, args.description)
    if args.command == "add":
        try:
            content = _content(args.file)
        except ValueError as error:
            parser.error(str(error))
        return arkkan.add_resource(
            args.slug, args.version, type_slug=args.type_slug, name=args.name,
            description=args.description, content=content,
            version_info=args.version_info, state=args.state,
        )
    changes = {
        field: getattr(args, field)
        for field in ("name", "description", "version_info")
        if hasattr(args, field)
    }
    if not changes:
        parser.error("supply at least one metadata update")
    if ("version_info" in changes) != (args.version is not None):
        parser.error("-i/--clear-info requires -v and vice versa")
    return arkkan.update_resource(args.slug, changes, version=args.version)


def _read_response(args: argparse.Namespace) -> dict[str, Any]:
    if args.command == "get":
        if args.version is None:
            return arkkan.get_resource_content(args.slug)
        if args.mode is None:
            return arkkan.get_resource_content(args.slug, args.version)
        return arkkan.get_resource_content(args.slug, args.version, args.mode)
    if args.command == "list":
        return arkkan.list_resources_matching_type(args.type_slug)
    if args.command == "default":
        return arkkan.get_resource_version_default(args.slug)
    if args.command == "info":
        return arkkan.get_resource_info(args.slug)
    raise ValueError("Unsupported read command.")


def _lifecycle_response(args: argparse.Namespace) -> dict[str, Any]:
    if args.group == "type" and args.command == "delete":
        return arkkan.delete_resource_type(args.slug)
    if args.command == "delete-version":
        return arkkan.delete_resource_version(args.slug, args.version)
    if args.command == "delete-obsolete":
        return arkkan.delete_resource_version_all(args.slug)
    if args.command == "cleanup":
        return arkkan.clean_up()
    if args.command == "delete":
        return arkkan.delete_resource(args.slug)
    if args.command == "state":
        return arkkan.set_resource_state(
            args.slug, args.version, args.target_state, force=args.force,
        )
    if args.command == "state-all":
        return arkkan.set_resource_state_all(args.slug, args.target_state)
    if args.command == "state-matching":
        return arkkan.set_resource_state_all_with_guard(
            args.slug, args.source_state, args.target_state,
        )
    raise ValueError("Unsupported lifecycle command.")


def _print_result(response: dict[str, Any], json_output: bool) -> int:
    failed = response["result"] == "error"
    if json_output:
        print(json.dumps(response, ensure_ascii=False))
    elif failed:
        print(f"arkkan: {response['reason']}", file=sys.stderr)
    else:
        data = response["data"]
        operation = response["operation_name"]
        if operation == "get_resource_content":
            # Preserve content exactly, including empty content and final newlines.
            sys.stdout.write(data["content"])
        elif operation == "list_resources_matching_type":
            if not data:
                print("No resources found.")
            for item in data:
                print(f"{item['slug']}: {item['name'] or ''}")
                if item["description"] is not None:
                    print(f"  Description: {item['description']}")
        elif operation == "get_resource_version_default":
            print(f"{data['slug']}: {data['version']}")
        elif operation == "get_resource_info":
            print(f"Resource: {data['slug']}")
            print(f"Type: {data['type_slug']}")
            print(f"Name: {data['name'] if data['name'] is not None else '(unset)'}")
            description = data["description"]
            print(f"Description: {description if description is not None else '(unset)'}")
            print("Versions:")
            for version in data["versions"]:
                print(
                    f"  {version['version']}: {version['state']} "
                    f"({version['created_at']})"
                )
            if not data["versions"]:
                print("  None")
        elif operation == "add_resource":
            print(f"Created {data['slug']} version {data['version']}: {data['state']}")
        elif operation == "update_resource":
            target = data["slug"]
            if "version" in data:
                target += f" version {data['version']}"
            print(f"Updated {target}: {', '.join(data['updated_fields'])}")
        elif operation == "add_resource_type":
            print(f"Created type: {data['slug']}")
        elif operation == "update_resource_type":
            print(f"Updated type description: {data['slug']}")
        elif operation == "delete_resource_type":
            print(f"Deleted type: {data['slug']}")
        elif operation == "delete_resource_version":
            print(f"Deleted {data['slug']} version {data['version']}")
        elif operation == "delete_resource_version_all":
            print(f"Deleted obsolete versions for {data['slug']}: {data['deleted_count']}")
        elif operation == "clean_up":
            print(f"Deleted obsolete versions: {data['deleted_count']}")
        elif operation == "delete_resource":
            print(f"Deleted resource {data['slug']}; versions: {data['deleted_version_count']}")
        elif operation == "set_resource_state":
            print(f"Updated {data['slug']} version {data['version']}: {data['state']}")
        elif operation in ("set_resource_state_all", "set_resource_state_all_with_guard"):
            print(f"Updated versions for {data['slug']}: {data['changed_count']}")
        else:
            raise ValueError("Unsupported operation output.")
    return 1 if failed else 0


def _run(arguments: list[str]) -> int:
    parser = _parser(arguments)
    args = parser.parse_args(arguments)
    if args.command == "get" and args.mode is not None and args.version is None:
        parser.error("-m requires -v")
    if args.command in ("add", "update"):
        response = _write_response(args, parser)
    elif args.command in ("get", "list", "default", "info"):
        response = _read_response(args)
    else:
        response = _lifecycle_response(args)
    return _print_result(response, args.j)


def _silence_output(stream: Any) -> None:
    # A failed buffered flush must not be retried at interpreter shutdown,
    # producing an unsanitized diagnostic or replacing our exit status with 120.
    if isinstance(stream, io.TextIOWrapper):
        try:
            target = stream.fileno()
            sink = os.open(os.devnull, os.O_WRONLY)
            if sink != target:
                try:
                    os.dup2(sink, target)
                finally:
                    os.close(sink)
            # If target was closed, open can reuse its descriptor. Keep it open.
        except (OSError, ValueError):
            pass


def _main(argv: list[str] | None = None) -> int:
    try:
        for stream in (sys.stdout, sys.stderr):
            if isinstance(stream, io.TextIOWrapper):
                stream.reconfigure(encoding="utf-8", errors="strict", newline="")
        try:
            return _run(sys.argv[1:] if argv is None else argv)
        finally:
            # Include help/parser exits and errors deferred by buffered output.
            sys.stdout.flush()
            sys.stderr.flush()
    except (OSError, UnicodeError):
        _silence_output(sys.stdout)
        try:
            print("arkkan: Cannot write command output. Check the output destination; "
                  "database changes may already have committed.", file=sys.stderr, flush=True)
        except (OSError, UnicodeError):
            _silence_output(sys.stderr)
        return 2
