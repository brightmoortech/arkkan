"""Local CLI profiles and persistent selection; no database access."""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
import json
import logging
import os
from pathlib import Path
import stat
import tempfile
import tomllib
from typing import Any


_TEMPLATE = '''# arkkan CLI configuration
# Define one or more named PostgreSQL connection profiles.
# Edit the example to match your PostgreSQL instance before use.
# Store passwords in the standard PostgreSQL password file.

# Uncomment and edit the example below to define a profile.
# [profiles.example]
# host = "localhost"
# port = 5432
# database = "arkkan"
# user = "arkkan_user"

# Optionally designate a configured profile as the default.
# [general]
# default_profile = "example"
# Alternatively, run arkkan profile use PROFILE to set the active profile.
'''


_LOG = logging.getLogger(__name__)

# Target, service selection and password substitution must not leak into the
# selected profile. Leave unrelated libpq transport settings (e.g. TLS) intact.
_TARGET_VARIABLES = frozenset({
    "PGHOST", "PGHOSTADDR", "PGPORT", "PGDATABASE", "PGUSER",
    "PGSERVICE", "PGSERVICEFILE", "PGPASSWORD", "PGOPTIONS",
    "PGTARGETSESSIONATTRS", "PGLOADBALANCEHOSTS",
})


class _ProfileError(ValueError):
    """Safe, actionable local configuration or state error."""


@dataclass(frozen=True)
class _Profile:
    """Validated literal connection settings."""

    database: str
    user: str
    host: str = ""
    port: int = 5432

    def _display(self) -> tuple[str, ...]:
        return self.host or "local socket", str(self.port), self.database, self.user


@dataclass(frozen=True)
class _Configuration:
    profiles: dict[str, _Profile]
    default: str | None

    def _lookup(self, name: str) -> _Profile:
        if name not in self.profiles:
            raise _ProfileError("Unknown connection profile. Run arkkan profile list.")
        return self.profiles[name]


def _paths() -> tuple[Path, Path]:
    try:
        home = Path.home()
    except RuntimeError:
        raise _ProfileError(
            "Cannot locate your home directory. "
            "Check your account settings."
        ) from None
    return (home / ".config/arkkan/cli.config.toml",
            home / ".local/state/arkkan/cli.state.toml")


def _read_toml(path: Path, *, state: bool = False) -> dict[str, Any] | None:
    label = "CLI state" if state else "CLI configuration"
    try:
        flags = os.O_RDONLY | os.O_NONBLOCK
        if state:
            # User-managed configuration may be a symlink; CLI-owned state cannot.
            flags |= os.O_NOFOLLOW
        fd = os.open(path, flags)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode):
                raise _ProfileError(f"{label} must be a regular file: {_display(str(path))}.")
            if state and (info.st_uid != os.getuid() or info.st_mode & 0o077):
                raise _ProfileError(
                    f"CLI state must be a private file owned by you: {_display(str(path))}."
                )
            with os.fdopen(fd, "rb", closefd=False) as stream:
                return tomllib.load(stream)
        finally:
            os.close(fd)
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as error:
        if isinstance(error, _ProfileError):
            raise
        # TOML parser exceptions may contain confidential source text.
        raise _ProfileError(
            f"Cannot read valid {label}: {_display(str(path))}. "
            "Check the file and permissions."
        ) from None


def _nonblank(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip()) and "\x00" not in value


def _load_configuration(path: Path) -> _Configuration:
    document = _read_toml(path)
    if document is None:
        raise _ProfileError(
            f"CLI configuration file not found: {_display(str(path))}. "
            "Run arkkan config init."
        )
    general = document.get("general", {})
    profiles = document.get("profiles", {})
    if (set(document) - {"general", "profiles"} or not isinstance(general, dict)
            or set(general) - {"default_profile"} or not isinstance(profiles, dict)):
        raise _ProfileError(
            f"Invalid CLI configuration fields or tables. "
            f"Edit {_display(str(path))}."
        )
    result: dict[str, _Profile] = {}
    for name, values in profiles.items():
        if (not _nonblank(name) or not isinstance(values, dict)
                or set(values) - {"host", "port", "database", "user"}
                or not _nonblank(values.get("database")) or not _nonblank(values.get("user"))
                or ("host" in values and not _nonblank(values["host"]))):
            raise _ProfileError(
                f"Invalid profile fields or connection values. "
                f"Edit {_display(str(path))}."
            )
        port = values.get("port", 5432)
        if type(port) is not int or not 1 <= port <= 65535:
            raise _ProfileError(
                f"Profile port must be an integer from 1 through 65535. "
                f"Edit {_display(str(path))}."
            )
        result[name] = _Profile(values["database"], values["user"], values.get("host", ""), port)
    default = general.get("default_profile")
    if "default_profile" in general and (not _nonblank(default) or default not in result):
        raise _ProfileError(
            f"Default profile must name an existing profile. "
            f"Edit {_display(str(path))}."
        )
    return _Configuration(result, default)


def _check_state_directory(path: Path) -> None:
    try:
        info = path.parent.stat()
    except FileNotFoundError:
        return
    except OSError:
        raise _ProfileError(
            f"Cannot inspect CLI state directory: {_display(str(path.parent))}. Check permissions."
        ) from None
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
            or info.st_mode & 0o022):
        raise _ProfileError(
            f"CLI state directory must be owned by you and not writable by others: "
            f"{_display(str(path.parent))}."
        )


def _load_state(path: Path) -> str | None:
    _check_state_directory(path)
    document = _read_toml(path, state=True)
    if document is None:
        return None
    # No other state fields are currently supported; fail closed rather than
    # silently erase data from an incompatible future state format.
    if set(document) - {"active_profile"} or (
        "active_profile" in document and not _nonblank(document["active_profile"])
    ):
        raise _ProfileError(f"Invalid CLI state. Inspect {_display(str(path))} before retrying.")
    return document.get("active_profile")


def _atomic_write(path: Path, text: str, *, create_only: bool = False) -> None:
    """Publish a complete private file; never replace configuration on init."""
    temporary: Path | None = None
    try:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                         dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            os.fchmod(stream.fileno(), 0o600)
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        if create_only:
            try:
                os.link(temporary, path)
            except FileExistsError:
                raise _ProfileError(f"CLI configuration already exists; edit {_display(str(path))}.") from None
        else:
            os.replace(temporary, path)
            temporary = None
    except (OSError, UnicodeError):
        raise _ProfileError(
            f"Cannot write CLI file: {_display(str(path))}. "
            "Check directory permissions and available storage."
        ) from None
    finally:
        if temporary is not None:
            # Publication already succeeded or a specific failure was reported.
            # A cleanup failure must not mask either outcome; the temporary file
            # is private and contains no credentials.
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                _LOG.warning("Could not remove a private temporary CLI file; check directory permissions.")


def _init_configuration(path: Path) -> None:
    _atomic_write(path, _TEMPLATE, create_only=True)


def _set_active(path: Path, name: str | None) -> None:
    # JSON basic string escapes are TOML-compatible for these validated strings.
    value = "" if name is None else (
        "active_profile = " + json.dumps(name, ensure_ascii=False).replace("\x7f", "\\u007f") + "\n"
    )
    _check_state_directory(path)
    _atomic_write(path, value)


def _effective(configuration: _Configuration, active: str | None) -> tuple[str | None, str]:
    if active is not None:
        if active not in configuration.profiles:
            raise _ProfileError(
                "Active profile no longer exists. "
                "Run arkkan profile use PROFILE or arkkan profile reset."
            )
        return active, "active selection"
    return configuration.default, "configured default"


def _resolve(configuration: _Configuration, state: Path, override: str | None) -> _Profile:
    if override is not None:
        return configuration._lookup(override)
    name, _ = _effective(configuration, _load_state(state))
    if name is None:
        raise _ProfileError(
            "No profile selected. "
            "Run arkkan profile list, then arkkan profile use PROFILE or supply --profile PROFILE."
        )
    return configuration._lookup(name)


@contextmanager
def _connection_environment(profile: _Profile) -> Iterator[None]:
    """Supply only selected settings to the API in the CLI executable process.

    libpq reads environment settings itself (including service and hostaddr).
    Isolate target and password settings during this synchronous CLI operation;
    preserve password-file and transport settings. Restore on exit. The caller's
    shell and separate Python API applications are unaffected.
    """
    original = {key: os.environ[key] for key in _TARGET_VARIABLES if key in os.environ}
    try:
        for key in original:
            del os.environ[key]
        os.environ.update(PGDATABASE=profile.database, PGUSER=profile.user,
                          PGHOST=profile.host, PGPORT=str(profile.port))
        yield
    finally:
        for key in _TARGET_VARIABLES:
            os.environ.pop(key, None)
        os.environ.update(original)


def _display(value: str) -> str:
    """Keep values on one output line, including user-authored control characters."""
    if not value.isprintable():
        return json.dumps(value, ensure_ascii=True)
    if any(character.isspace() for character in value):
        return json.dumps(value, ensure_ascii=False)
    return value
