#!/bin/bash
# Install or reinstall the system-wide arkkan CLI from the development repository.
set -euo pipefail

readonly VERSION=1.1
readonly repo="$HOME/development/develop/arkkan"
readonly executable=/usr/local/bin/arkkan
fail() { printf '%s\n' "$*" >&2; exit 1; }

if [ "$#" -eq 1 ]; then
  case "$1" in
    -h|--help)
      cat <<'HELP'

Usage

  install_arkkan.sh [OPTIONS]


Purpose

  Install arkkan system-wide using pipx, or reinstall it if
  already installed from the development repository.

  Preserve user configuration, CLI state and password files.


Options

  -h, --help
    Display this help information.

  -v, --version
    Display the utility version.


Prerequisites

  - Run as your normal user with sudo access.
  - Install pipx and Python 3.12.10.
  - The source repository must exist at
    ~/development/develop/arkkan.
  - The default global pipx executable directory must be
    /usr/local/bin and should be on PATH.


Exit Codes

    0   Successful installation or cancelled operation
    1   Installation or prerequisite failure
    2   Invalid command-line arguments

HELP
      exit 0 ;;
    -v|--version) printf 'install_arkkan.sh %s\n' "$VERSION"; exit 0 ;;
  esac
fi
if [ "$#" -ne 0 ]; then
  printf 'Invalid arguments. Run install_arkkan.sh --help.\n' >&2
  exit 2
fi
[ "$(id -u)" -ne 0 ] || fail 'Run as your normal user, not with sudo.'
[ -f "$repo/pyproject.toml" ] || fail "Project not found: $repo"
pipx=$(command -v pipx) || fail 'pipx is missing. Install it with: brew install pipx'
python=$(command -v python3.12) || fail 'Python 3.12.10 is required on PATH.'
python=$("$python" -c 'import sys; print(sys.executable)') || fail 'Cannot resolve Python interpreter.'
[ "$("$python" --version)" = 'Python 3.12.10' ] || fail 'Python 3.12.10 is required.'

# Do not mistake a failed or malformed inventory for an empty installation.
installation_mode() {
  local metadata
  metadata=$(sudo "$pipx" list --global --json) || return 1
  printf '%s\n' "$metadata" | "$python" -c '
import json, pathlib, sys
from urllib.parse import urlparse, unquote
try:
    venvs = json.load(sys.stdin)["venvs"]
    if not isinstance(venvs, dict):
        raise ValueError("invalid inventory")
    if "arkkan" not in venvs:
        print("install")
    else:
        source = venvs["arkkan"]["metadata"]["main_package"]["package_or_url"]
        if source.startswith("file://"):
            url = urlparse(source)
            if url.netloc not in ("", "localhost"):
                raise ValueError("nonlocal source")
            source = unquote(url.path)
        path = pathlib.Path(source)
        if not path.is_absolute() or path.resolve() != pathlib.Path(sys.argv[1]).resolve():
            raise ValueError("unexpected source")
        print("reinstall")
except (KeyError, TypeError, ValueError, OSError, AttributeError):
    sys.exit(1)
' "$repo"
}
mode=$(installation_mode) || fail 'Cannot verify global pipx inventory or existing arkkan source. No installation attempted.'
if [ "$mode" = install ]; then
  [ ! -e "$executable" ] && [ ! -L "$executable" ] || fail "Existing executable conflicts with fresh installation: $executable"
fi
printf '%s arkkan system-wide from %s? [y/N] ' "$mode" "$repo"
read -r answer || fail 'Confirmation not received.'
case "$answer" in y|Y|yes|YES) ;; *) printf 'Installation cancelled.\n'; exit 0 ;; esac
# Recheck after confirmation to avoid acting on a changed inventory.
[ "$(installation_mode)" = "$mode" ] || fail 'Global installation changed; rerun the utility.'
if [ "$mode" = install ]; then
  [ ! -e "$executable" ] && [ ! -L "$executable" ] || fail "Executable conflict: $executable"
  sudo "$pipx" install --global --python "$python" "$repo" || fail 'Installation failed.'
else
  sudo "$pipx" reinstall --global --python "$python" arkkan || fail 'Reinstallation failed.'
fi
[ "$(installation_mode)" = reinstall ] || fail 'Cannot verify installed package source.'
[ -x "$executable" ] || fail "Expected global executable not found: $executable"
printf '\nInstalled executable: %s\n' "$executable"
if [ "$(command -v arkkan || true)" != "$executable" ]; then
  printf 'Warning: PATH does not currently resolve arkkan to the global executable.\n' >&2
fi
