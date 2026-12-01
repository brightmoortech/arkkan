"""Command-line parsing and presentation through the public Python API."""

import argparse
from functools import partial
from importlib.metadata import PackageNotFoundError, version
import io
import json
import os
from pathlib import Path
import re
import sys
from textwrap import fill
from typing import Any

import arkkan
from arkkan import _cli_profiles as profiles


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
_INITIAL_STATE_MEANINGS = (
    "State meanings:\n\n"
    "  enabled         Available when a version is requested.\n"
    "  enabled_default Available by default when no version is requested.\n"
    "  disabled        Not available for retrieval."
)
_STATE_MEANINGS = (
    _INITIAL_STATE_MEANINGS + "\n"
    "  obsolete        Not available for retrieval; eligible for deletion."
)
_TRANSITIONS = (
    "Allowed transitions (current state -> target state):\n\n"
    "  enabled         -> enabled_default, disabled\n"
    "  enabled_default -> enabled, disabled\n"
    "  disabled        -> enabled, enabled_default, obsolete\n"
    "  obsolete        -> disabled"
)


# Short menu descriptions are distinct from the full command purposes.
_COMMAND_SUMMARIES = {
    "arkkan": {
        "resource": "Manage resources, versions and lifecycle states. "
                    "Retrieve resource content and metadata.",
        "type": "Manage resource types.",
        "config": "Manage CLI configuration.",
        "profile": "Manage database connection profiles.",
    },
    "arkkan resource": {
        "get": "Retrieve resource content.",
        "list": "List resources of a specified type.",
        "default": "Identify the default version of a resource.",
        "info": "Display resource metadata and version details.",
        "add": "Create a resource or add a new version.",
        "update": "Modify resource or version metadata.",
        "delete-version": "Delete a specified obsolete version.",
        "delete-obsolete": "Delete all obsolete versions of a resource.",
        "cleanup": "Delete obsolete versions across all resources.",
        "delete": "Delete a resource and its versions.",
        "state": "Change the state of a specified version.",
        "state-all": "Change the state of all versions of a resource.",
        "state-matching": "Change the state of versions matching a specified state.",
    },
    "arkkan type": {
        "list": "List all resource types, system status and descriptions.",
        "add": "Create a resource type.",
        "update": "Modify a resource type description.",
        "delete": "Delete an unused custom resource type.",
    },
    "arkkan config": {"init": "Create the CLI configuration template."},
    "arkkan profile": {
        "list": "List all configured profiles, their connection details and selection status.",
        "current": "Display the selected profile and its connection details.",
        "use": "Set the active profile for subsequent database operations.",
        "reset": "Clear the active profile selection and revert to the "
                 "configured default, if one exists.",
    },
}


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


class _VersionAction(argparse.Action):
    """Report the installed distribution version without loading configuration."""

    def __call__(self, parser: argparse.ArgumentParser, namespace: argparse.Namespace,
                 values: Any, option_string: str | None = None) -> None:
        try:
            installed_version = version("arkkan")
        except PackageNotFoundError:
            parser.error("Installed arkkan version unavailable. Reinstall arkkan.")
        print(f"arkkan {installed_version}")
        parser.exit(0)


class _ArgumentParser(argparse.ArgumentParser):
    """Render project help while retaining argparse validation and safe errors."""

    def __init__(
        self, *, password_supplied: bool,
        read_only_help: bool | None = None, local_help: bool = False, **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self._password_supplied = password_supplied
        # Presentation metadata only; PostgreSQL still enforces authorization.
        self._read_only_help = read_only_help
        self._local_help = local_help

    def error(self, message: str) -> None:
        if self._password_supplied:
            message = ("invalid arguments; password options are not supported. "
                       "Use PGPASSFILE.")
        else:
            message = message.split(" (choose from ", 1)[0]
            message = {
                "the following arguments are required: group": "a command is required",
                "the following arguments are required: command": "a subcommand is required",
            }.get(message, message)
        # Keep diagnostics on one line and escape terminal control characters.
        message = "".join(char if char.isprintable() else repr(char)[1:-1]
                          for char in message)
        self.exit(2, f"arkkan: error: {message}\nUse {self.prog} -h for help.\n")

    def _command_parser(self, namespace: argparse.Namespace) -> "_ArgumentParser":
        parser = self
        for destination in ("group", "command"):
            value = getattr(namespace, destination, None)
            action = next((action for action in parser._actions
                           if isinstance(action, argparse._SubParsersAction)), None)
            if action is None or value not in action.choices:
                break
            parser = action.choices[value]
        return parser

    def parse_args(self, args: list[str] | None = None,
                   namespace: argparse.Namespace | None = None) -> argparse.Namespace:
        parsed, remaining = self.parse_known_args(args, namespace)
        if remaining:
            self._command_parser(parsed).error("unrecognized arguments: " + " ".join(remaining))
        return parsed

    def format_help(self) -> str:
        subcommands = next((action for action in self._actions
                            if isinstance(action, argparse._SubParsersAction)), None)
        root = self.prog == "arkkan"
        operational = self.prog.startswith(("arkkan resource", "arkkan type"))
        invocation = (self.prog.replace("arkkan ", "arkkan [--profile PROFILE] ", 1)
                      if operational else self.prog)
        if root:
            usage = ("  arkkan [--profile PROFILE] {resource,type} SUBCOMMAND [ARGS]\n"
                     "  arkkan {config,profile} SUBCOMMAND [ARGS]\n"
                     "  arkkan -v | --version\n  arkkan -h | --help")
        elif subcommands is not None:
            usage = f"  {invocation} SUBCOMMAND [ARGS]"
        else:
            formatter = argparse.HelpFormatter(invocation)
            # Argparse supplies required/optional syntax and exclusivity. Keep
            # argument names beside their options and never split a choice group.
            actions = sorted((action for action in self._actions if action.dest != "help"),
                             key=lambda action: bool(action.option_strings))
            syntax = formatter._format_actions_usage(actions, self._mutually_exclusive_groups)
            parts = re.findall(r"\[[^\]]+\]|\([^)]+\)|-\S+ [A-Z][A-Z_]*|\S+", syntax)
            lines = ["  " + invocation]
            for part in parts:
                if len(lines[-1]) + len(part) + 1 <= _HELP_WIDTH:
                    lines[-1] += " " + part
                else:
                    lines.append("    " + part)
            usage = "\n".join(lines)

        sections = ["Usage\n\n" + usage, "Purpose\n\n" + _help_text(self.description, 2)]
        if subcommands is not None:
            heading = "Commands" if root else "Subcommands"
            placeholder = "COMMAND" if root else "SUBCOMMAND"
            descriptions = _COMMAND_SUMMARIES[self.prog]
            width = max(len(name) for name in subcommands.choices) + 4
            menu = []
            for name in subcommands.choices:
                prefix = f"  {name:<{width}}"
                menu.append(fill(descriptions[name], width=_HELP_WIDTH, initial_indent=prefix,
                                 subsequent_indent=" " * len(prefix), break_long_words=False,
                                 break_on_hyphens=False))
            sections.append(heading + "\n\n" + "\n".join(menu)
                            + f"\n\n  Use {self.prog} {placeholder} -h for "
                            + ("command-specific help." if root else "subcommand help."))

        entries: list[str] = []
        actions = sorted(self._actions, key=lambda action: (
            0 if action.dest == "help" else 1 if not action.option_strings else 2
        ))
        if root:
            order = {"help": 0, "version": 1, "profile": 2}
            actions.sort(key=lambda action: order.get(action.dest, 3))
        for action in actions:
            if action.help == argparse.SUPPRESS or isinstance(action, argparse._SubParsersAction):
                continue
            label = ", ".join(action.option_strings)
            if not action.option_strings:
                label = action.metavar or action.dest.upper()
            elif action.nargs != 0:
                label += f" {action.metavar or action.dest.upper()}"
            description = "Display help information." if action.dest == "help" else action.help
            entries.append(f"  {label}\n{_help_text(description, 4)}")
        sections.append("Options\n\n" + "\n\n".join(entries))
        # Only command-specific authorization restrictions, not general setup steps.
        if operational and subcommands is None and self._read_only_help is False:
            sections.append("Prerequisites\n\n"
                            "  Administrative access to the selected database is required.")
        exit_codes = "Exit Codes\n\n    0   Successful execution\n"
        if not self._local_help:
            exit_codes += "    1   API, authorization or database failure\n"
        sections.append(exit_codes + "    2   Invalid arguments, configuration or local failure")
        return "\n" + "\n\n".join(sections) + "\n\n"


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
        description="Manage and retrieve versioned prompt resources.",
    )
    parser.add_argument("--profile", metavar="PROFILE",
                        help="Select a connection profile for a single resource or type "
                             "operation without changing the active profile.")
    parser.add_argument("-v", "--version", action=_VersionAction, nargs=0,
                        help="Display the installed arkkan version.")
    groups = parser.add_subparsers(dest="group", required=True, parser_class=parser_type)
    resource = groups.add_parser(
        "resource", help="Manage resources and retrieve content", allow_abbrev=False,
        description="Manage prompt resources throughout their lifecycle.\n"
                    "Maintain multiple versions, control their availability to consuming "
                    "applications and retrieve their content.",
    )
    commands = resource.add_subparsers(dest="command", required=True, parser_class=parser_type)
    for name, description in (
        ("get", "Retrieve the content of an available resource version for use in a prompt.\n\n"
                "Only enabled and enabled_default versions are available for "
                "retrieval. "
                "Empty content is a successful result."),
        ("list", "Locate resources of a particular type by viewing their slugs, "
                 "names and descriptions.\n\n"
                 "Includes resources regardless of their number of versions or"
                 " version states. "
                 "A registered type with no resources returns an empty list; "
                 "an unknown type is an error."),
        ("default", "Identify which version is retrieved by default without retrieving "
                    "its content.\n\n"
                    "Returns an error if the resource or its default is "
                    "absent."),
        ("info", "Inspect resource metadata and version information to choose "
                 "an appropriate version.\n\n"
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
        description="Store new prompt content as a resource version without changing existing "
                    "versions. Create its resource definition if "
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
        description="Keep resource descriptions and version change information up to date. "
                    "Update resource metadata or version "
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
                           "Use this to remove content that is no longer needed. "
                           "Preserve its resource definition, even if no "
                           "versions remain."),
        ("delete-obsolete", "Permanently delete all obsolete versions of the "
                            "specified resource.\n\n"
                            "Remove content that is no longer needed. "
                            "Preserve its resource definition."),
        ("cleanup", "Permanently delete obsolete versions across all resources"
                    " in one transaction.\n\n"
                    "Use this to remove obsolete content in bulk. "
                    "Preserve all resource definitions."),
        ("delete", "Permanently delete a resource definition and its "
                   "versions.\n\n"
                   "Allowed only when it has no versions or all its versions "
                   "are obsolete. "
                   "Use this to remove a resource that is no longer needed. "
                   "The resource type is preserved."),
        ("state", "Control the availability of one version to consuming "
                  "applications by changing its lifecycle state.\n\n"
                  "Selecting enabled_default demotes the previous default to "
                  "enabled. "
                  "Invalid transitions are rejected."),
        ("state-all", "Change the lifecycle state of every version of a "
                      "resource in one transaction.\n\n"
                      "Apply a consistent lifecycle change across versions. "
                      "Reject the entire operation if any transition is "
                      "invalid, if more than one "
                      "version would become the default, or if the current "
                      "default would be removed. "
                      "A resource with no versions succeeds without changes."),
        ("state-matching", "Change the lifecycle state of versions that match "
                           "the source state in one transaction.\n\n"
                           "Apply a consistent lifecycle change across versions. "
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
                help="Specify the target lifecycle state. Required.\n\n"
                     + _STATE_MEANINGS + "\n\n" + _TRANSITIONS,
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
        description="Organize prompt resources by their role and purpose. Discover available "
                    "types, create custom types, clarify their descriptions or remove unused "
                    "custom types.",
    )
    type_commands = resource_type.add_subparsers(dest="command", required=True, parser_class=parser_type)
    list_types = type_commands.add_parser(
        "list", allow_abbrev=False, read_only_help=True,
        description="View all resource types to identify which type to use when creating "
                    "or finding resources.\n\n"
                    "The output lists each slug, whether it is a protected system type "
                    "and its description, in ascending slug order.",
    )
    list_types.add_argument("-j", action="store_true", help=_JSON_HELP)
    for name, description in (
        ("add", "Classify resources by creating an administrator-managed resource "
                "type with a unique, "
                "immutable slug."),
        ("update", "Keep the meaning of a resource type clear by updating its "
                   "description. Replace or clear a resource type's description, including "
                   "for a system type.\n\n"
                   "Specify exactly one of -d or --clear-description."),
        ("delete", "Permanently delete an unused administrator-created "
                   "resource type.\n\n"
                   "Remove a classification that is no longer needed. System types "
                   "and types referenced by resources cannot be "
                   "deleted."),
    ):
        command = type_commands.add_parser(
            name, help=description.split("\n\n", 1)[0],
            description=description, allow_abbrev=False, read_only_help=False,
        )
        command.add_argument("slug", metavar="TYPE", help=(
            "Specify the unique slug for the new resource type." if name == "add" else _TYPE_HELP
        ))
        command.add_argument("-j", action="store_true", help=_JSON_HELP)
        if name == "add":
            command.add_argument("-d", dest="description", metavar="DESCRIPTION",
                                 help="Describe the new resource type."
                                      "\n\nDefault: No description.")
        elif name == "update":
            _metadata_option(
                command, "-d", "description", "--clear-description", required=True,
            )
    config = groups.add_parser(
        "config", description="Manage the CLI configuration file used to define database "
                    "connection profiles.\n\nConfiguration file:\n"
                    "  ~/.config/arkkan/cli.config.toml",
        allow_abbrev=False, local_help=True,
    )
    config_commands = config.add_subparsers(dest="command", required=True, parser_class=parser_type)
    config_commands.add_parser(
        "init", allow_abbrev=False, local_help=True,
        description="Create a CLI configuration template that you can edit to define "
                    "your database connection profiles.\n\nThe template is created at:\n"
                    "  ~/.config/arkkan/cli.config.toml\n\n"
                    "An existing configuration file will not be overwritten.",
    )
    profile = groups.add_parser(
        "profile", allow_abbrev=False, local_help=True,
        description="Control which arkkan database your commands operate on.\n"
                    "Connection profiles allow you to switch between database instances "
                    "or access them using different database accounts without manually "
                    "changing connection settings for each operation.\n\n"
                    "Profiles are defined in:\n  ~/.config/arkkan/cli.config.toml\n\n"
                    "To create a configuration template, run:\n  arkkan config init\n\n"
                    "For database operations, the selected profile is determined in this order:\n"
                    "  1. Profile specified with --profile PROFILE.\n"
                    "  2. Active profile set with arkkan profile use PROFILE.\n"
                    "  3. Default profile defined in the configuration file.",
    )
    profile_commands = profile.add_subparsers(dest="command", required=True, parser_class=parser_type)
    for name, description in (
        ("list", "View configured connection profiles and their connection details to determine "
                 "which profile to use.\n\n"
                 "The output identifies the default and active profiles.\n\n"
                 "Profiles are defined in:\n  ~/.config/arkkan/cli.config.toml"),
        ("current", "Identify the selected connection profile for database operations.\n\n"
                    "Use the --profile option to override this selection for a single "
                    "operation.\n\n"
                    "The output includes the connection details and whether the active or default "
                    "profile was selected."),
        ("use", "Set the active connection profile for subsequent database operations."),
        ("reset", "Clear the active connection profile and return to using the default profile.\n\n"
                  "If no default profile is configured, no profile will be selected."),
    ):
        command = profile_commands.add_parser(name, description=description,
                                              allow_abbrev=False, local_help=True)
        if name == "use":
            command.add_argument("name", metavar="PROFILE",
                                 help="Name of a configured connection profile.")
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
        if args.group == "type":
            return arkkan.list_resource_types()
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
        elif operation == "list_resource_types":
            rows = [("SLUG", "SYSTEM", "DESCRIPTION")]
            for item in data:
                slug = item["slug"]
                description = item["description"]
                # Keep each record on one line without emitting control characters.
                if description is None:
                    description = "(unset)"
                elif description and not description.isprintable():
                    description = json.dumps(description, ensure_ascii=True)
                rows.append((
                    slug if slug.isprintable() else json.dumps(slug, ensure_ascii=True),
                    "Yes" if item["is_system"] else "No",
                    description,
                ))
            width = max(len(row[0]) for row in rows)
            for slug, system, description in rows:
                print(f"{slug:<{width}}  {system:<6}  {description}".rstrip())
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


def _local_command(args: argparse.Namespace) -> int:
    config_path, state_path = profiles._paths()
    if args.group == "config":
        profiles._init_configuration(config_path)
        print(f"Created CLI configuration: {config_path}")
        return 0
    configuration = profiles._load_configuration(config_path)
    active = profiles._load_state(state_path)
    if args.command == "list":
        if not configuration.profiles:
            print("No profiles configured. Edit ~/.config/arkkan/cli.config.toml.")
        else:
            rows = [("PROFILE", "HOST", "PORT", "DATABASE", "USER", "DEFAULT", "ACTIVE")]
            for name, profile in configuration.profiles.items():
                rows.append(tuple(profiles._display(value) for value in (
                    name, *profile._display(), "Yes" if name == configuration.default else "No",
                    "Yes" if name == active else "No",
                )))
            widths = [max(len(row[column]) for row in rows) for column in range(len(rows[0]))]
            for row in rows:
                print("  ".join(value.ljust(width) for value, width in zip(row, widths)).rstrip())
        if active is not None and active not in configuration.profiles:
            print("arkkan: Warning: active profile no longer exists. Run arkkan profile use PROFILE or arkkan profile reset.",
                  file=sys.stderr)
    elif args.command == "current":
        name, source = profiles._effective(configuration, active)
        if name is None:
            print("No profile selected. Run arkkan profile use PROFILE.")
        else:
            profile = configuration._lookup(name)
            for label, value in zip(("Profile", "Host", "Port", "Database", "User", "Source"),
                                    (name, *profile._display(), source)):
                rendered = (
                    value if label == "Source" or (label == "Host" and not profile.host)
                    else profiles._display(value)
                )
                print(f"{label}: {rendered}")
    elif args.command == "use":
        configuration._lookup(args.name)
        profiles._set_active(state_path, args.name)
        print(f"Active profile: {profiles._display(args.name)}")
    elif args.command == "reset":
        if active is not None:
            profiles._set_active(state_path, None)
        if configuration.default is None:
            print("No profile selected. Run arkkan profile use PROFILE.")
        else:
            print(f"Configured default: {profiles._display(configuration.default)}")
    return 0


def _run(arguments: list[str]) -> int:
    parser = _parser(arguments)
    args = parser.parse_args(arguments)
    command_parser = parser._command_parser(args)
    try:
        if args.group in ("config", "profile"):
            if args.profile is not None:
                command_parser.error("--profile is only supported for resource or type operations")
            return _local_command(args)
        if args.command == "get" and args.mode is not None and args.version is None:
            command_parser.error("-m requires -v")
        config_path, state_path = profiles._paths()
        configuration = profiles._load_configuration(config_path)
        profile = profiles._resolve(configuration, state_path, args.profile)
        with profiles._connection_environment(profile):
            if args.command in ("add", "update"):
                response = _write_response(args, command_parser)
            elif args.command in ("get", "list", "default", "info"):
                response = _read_response(args)
            else:
                response = _lifecycle_response(args)
        return _print_result(response, args.j)
    except profiles._ProfileError as error:
        parser.exit(2, f"arkkan: error: {error}\n")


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
                  "database changes may already have committed; local file changes may "
                  "already have been applied.", file=sys.stderr, flush=True)
        except (OSError, UnicodeError):
            _silence_output(sys.stderr)
        return 2
