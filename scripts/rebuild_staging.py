#!/usr/bin/env python3
"""Explicit operator-only staging storage rebuild; never called by test fixtures."""

import argparse
import logging
import os
import shutil
import sys
from pathlib import Path
from typing import Any

import arkkan
from arkkan._environment import _read_environment
from arkkan._provisioning import (
    _client_password, _docker, _load_settings, _manage, _require_client_environment,
    _require_local_docker, _require_ready, _target, _verify_initial_credentials,
)
from arkkan._test_safety import _staging_connection


def _storage_signature(root: Path, settings: dict[str, str]) -> tuple[int, int]:
    storage = Path(settings["POSTGRES_DATA_DIR"])
    raw = Path(_read_environment(root / ".env")["POSTGRES_DATA_DIR"]).expanduser()
    raw = Path(os.path.abspath(root / raw))
    if raw != storage or any(path.is_symlink() for path in (raw, *raw.parents)):
        raise ValueError("Rebuild requires a direct, non-symlink staging storage path.")
    cluster = storage / "18/docker"
    if (storage.is_mount() or set(p.name for p in storage.iterdir()) != {"18"}
            or (storage / "18").is_symlink()
            or set(p.name for p in (storage / "18").iterdir()) != {"docker"}
            or cluster.is_symlink() or not (cluster / "PG_VERSION").is_file()
            or (cluster / "PG_VERSION").is_symlink()
            or (cluster / "PG_VERSION").read_text(encoding="ascii").strip() != "18"):
        raise ValueError("Storage is not an exclusive, standard PostgreSQL 18 cluster directory.")
    info = storage.stat()
    # Never recursively delete through a nested filesystem or mount point.
    for directory, directories, files in os.walk(storage, followlinks=False, onerror=_raise_walk_error):
        for child in (*directories, *files):
            path = Path(directory) / child
            if not path.is_symlink() and (path.is_mount() or path.stat().st_dev != info.st_dev):
                raise ValueError("Storage contains a nested filesystem; rebuild refused.")
    return info.st_dev, info.st_ino


def _raise_walk_error(error: OSError) -> None:
    raise error


def _container_id(target: dict[str, Any] | None) -> str:
    if not target or not isinstance(target.get("Id"), str) or not target["Id"]:
        raise ValueError("Cannot establish the verified staging container identity.")
    return target["Id"]


def _confirm(storage: Path) -> bool:
    if not sys.stdin.isatty():
        raise ValueError("Rebuild requires an interactive terminal; no data deleted.")
    print(f"PERMANENTLY DELETE verified staging PostgreSQL storage: {storage}", flush=True)
    print("No backup will be retained. Type DELETE STAGING to confirm; anything else cancels:", flush=True)
    try:
        return input().strip() == "DELETE STAGING"
    except EOFError:
        return False


def _rebuild(root: Path) -> int:
    if root.name != "arkkan" or root.parent.name != "stage":
        raise ValueError("Rebuild is restricted to the stage/arkkan checkout.")
    if Path(arkkan.__file__).resolve().parent != root / "src/arkkan":
        raise ValueError("Rebuild must use the staging checkout's editable installation.")
    settings = _load_settings(root)
    if settings["ARKKAN_ENVIRONMENT"] != "staging":
        raise ValueError("Rebuild requires staging configuration.")
    _require_client_environment()
    _require_local_docker(settings, root)
    storage = Path(settings["POSTGRES_DATA_DIR"])
    target = _target(settings, root)
    if target is None and (not storage.exists() or not any(storage.iterdir())):
        print("No existing staging data to delete; normal provisioning will create the instance.")
        return 0
    # Verify new-cluster credentials before destroying the old cluster.
    _verify_initial_credentials(settings, _client_password(settings))
    if target is None or not target.get("State", {}).get("Running"):
        _manage("setup", settings, root)
    with _staging_connection(root, settings):
        target = _require_ready(_target(settings, root))
        identifier = _container_id(target)
        signature = _storage_signature(root, settings)
    if not shutil.rmtree.avoids_symlink_attacks:
        raise ValueError("This Python runtime cannot perform safe recursive deletion.")
    if not _confirm(storage):
        print("Rebuild cancelled; no data deleted.")
        return 1
    # Revalidate everything after the operator's confirmation.
    with _staging_connection(root, settings):
        if (_container_id(_require_ready(_target(settings, root))) != identifier
                or _storage_signature(root, settings) != signature):
            raise ValueError("Staging target changed during confirmation; rebuild refused.")
        _verify_initial_credentials(settings, _client_password(settings))
    _docker(["stop", identifier], settings, root, timeout=120)
    if _container_id(_target(settings, root)) != identifier:
        raise ValueError("Staging container changed after stop; rebuild refused.")
    _docker(["rm", identifier], settings, root)
    if _target(settings, root) is not None or _storage_signature(root, settings) != signature:
        raise ValueError("Staging storage or container changed; deletion refused.")
    # The container has been removed and its exact storage revalidated.
    shutil.rmtree(storage)
    print("Verified staging PostgreSQL storage deleted; no backup retained.")
    return 0


def _main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="Configured stage/arkkan checkout.")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    try:
        return _rebuild(args.checkout.resolve())
    except ValueError as error:
        logging.error("%s", error)
    except (OSError, ImportError, UnicodeError):
        logging.error("Rebuild failed; inspect staging storage, permissions and prerequisites. No automatic recovery attempted.")
    except KeyboardInterrupt:
        logging.error("Rebuild interrupted; inspect staging state before retrying.")
        return 130
    return 1


if __name__ == "__main__":
    raise SystemExit(_main())
