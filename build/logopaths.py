"""Paths of the logos and slide templates that the ELIXIR On-Cloud builds use.

The build scripts name every logo by a logical key (e.g. ``tech/kubernetes.svg``). The manifest
``build/logos.toml`` maps each key to a file:

- our own logos (``own = true``) are in this repository, in ``logos/``;
- third-party logos and ELIXIR's slide templates are not in this repository: they are in a logo
  folder whose root is the setting ``EOC_LOGO_DIR`` (environment variable; default
  ``~/Work/shared/logos``), at the ``path`` the manifest gives.

Each template can also be set directly with the environment variable named in its ``env`` field.

With the environment variable ``EOC_OWN_LOGOS_ONLY`` set (non-empty), resolving anything but our
own logos fails (``ThirdPartyLogoError``), even when the file need not exist: builds that must not
read third-party files (the release inputs, ``build/release_inputs.sh``) set it.

Usage as a script::

    python build/logopaths.py list [svg|png|template]   # key<TAB>resolved path
    python build/logopaths.py check                     # all files present? (exit 1 if not)
    python build/logopaths.py validate                  # manifest well-formed? (exit 1 if not)
    python build/logopaths.py owners                    # owners of the third-party files
"""

from __future__ import annotations

import os
import sys
import tomllib
from functools import lru_cache
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
"""Root of this repository."""
OWN_LOGOS = REPO / "logos"
"""Folder of our own logos."""
MANIFEST = Path(__file__).with_name("logos.toml")
"""The manifest: logical key -> path, owner and source."""
DEFAULT_LOGO_DIR = "~/Work/shared/logos"
"""Logo folder used when ``EOC_LOGO_DIR`` is not set."""
TABLES = ("svg", "png", "template")
"""Tables of the manifest."""
OWN_ONLY_ENV = "EOC_OWN_LOGOS_ONLY"
"""Environment variable that limits resolving to our own logos."""


class ThirdPartyLogoError(RuntimeError):
    """A file other than our own logos was resolved while ``EOC_OWN_LOGOS_ONLY`` is set."""


def logo_dir() -> Path:
    """Return the root of the third-party logo folder.

    Returns:
        The path of ``EOC_LOGO_DIR``, or of the default, with ``~`` expanded.
    """
    return Path(os.environ.get("EOC_LOGO_DIR") or DEFAULT_LOGO_DIR).expanduser()


@lru_cache(maxsize=None)
def manifest() -> dict[str, dict[str, dict[str, Any]]]:
    """Read the manifest.

    Returns:
        The tables ``svg``, ``png`` and ``template``, each a mapping of key to entry.
    """
    with MANIFEST.open("rb") as fh:
        data = tomllib.load(fh)
    return {table: data.get(table, {}) for table in TABLES}


def entry(table: str, key: str) -> dict[str, Any]:
    """Return the manifest entry of a key.

    Args:
        table: ``svg``, ``png`` or ``template``.
        key: Logical key, as the build scripts use it.

    Returns:
        The entry (``path``, ``owner``, ``source`` and optional ``own``, ``env``, ``note``).

    Raises:
        KeyError: The manifest has no such key.
    """
    try:
        return manifest()[table][key]
    except KeyError:
        raise KeyError(f"{table} {key!r} is not in {MANIFEST}") from None


def resolve(table: str, key: str, must_exist: bool = True) -> Path:
    """Return the file of a key.

    Args:
        table: ``svg``, ``png`` or ``template``.
        key: Logical key.
        must_exist: Raise if the file is missing.

    Returns:
        The path of the file.

    Raises:
        FileNotFoundError: ``must_exist`` and the file is missing.
        ThirdPartyLogoError: ``EOC_OWN_LOGOS_ONLY`` is set and the key is not one of our own
            logos (or its ``env`` override is set).
    """
    e = entry(table, key)
    env = e.get("env")
    if os.environ.get(OWN_ONLY_ENV) and (not e.get("own") or (env and os.environ.get(env))):
        raise ThirdPartyLogoError(f"{table} {key!r}: not one of our own logos, and {OWN_ONLY_ENV} is set")
    if env and os.environ.get(env):
        path = Path(os.environ[env]).expanduser()
    elif e.get("own"):
        path = OWN_LOGOS / e["path"]
    else:
        path = logo_dir() / e["path"]
    if must_exist and not path.is_file():
        hint = f"set {env} or EOC_LOGO_DIR" if env else "set EOC_LOGO_DIR to the logo folder"
        if e.get("own"):
            hint = "our own logos are in logos/ of this repository"
        raise FileNotFoundError(f"{table} {key!r}: {path} not found ({hint})")
    return path


def svg(key: str) -> Path:
    """Return the SVG logo of a key (see ``resolve``)."""
    return resolve("svg", key)


def png(key: str) -> Path:
    """Return the PNG logo of a key (see ``resolve``)."""
    return resolve("png", key)


def template(key: str) -> Path:
    """Return the slide template of a key (see ``resolve``)."""
    return resolve("template", key)


def validate() -> list[str]:
    """Check the manifest itself, without the third-party logo folder.

    Every entry needs ``path``, ``owner`` and ``source``; ``path`` is relative (not absolute, no
    ``~``, no ``..``); our own logos (``own = true``) exist in this repository.

    Returns:
        One message per problem; empty if the manifest is valid.
    """
    problems = []
    with MANIFEST.open("rb") as fh:
        unknown = sorted(set(tomllib.load(fh)) - set(TABLES))
    problems += [f"{MANIFEST.name}: unknown table {name!r} (known: {', '.join(TABLES)})" for name in unknown]
    for table, entries in manifest().items():
        if not isinstance(entries, dict):
            problems.append(f"{MANIFEST.name}: table {table!r} must be a table of entries")
            continue
        for key, e in entries.items():
            where = f"{MANIFEST.name} {table} {key!r}"
            if not isinstance(e, dict):
                problems.append(f"{where}: entry must be a table")
                continue
            if "env" in e and not isinstance(e["env"], str):
                problems.append(f"{where}: env must be a string")
                continue
            missing = [
                field for field in ("path", "owner", "source") if not isinstance(e.get(field), str) or not e.get(field)
            ]
            if missing:
                problems.append(f"{where}: needs {', '.join(missing)}")
                continue
            rel = e["path"]
            if rel.startswith(("/", "~")) or ".." in Path(rel).parts:
                problems.append(f"{where}: path {rel!r} must be relative, without ~ or ..")
                continue
            if e.get("own") and not (OWN_LOGOS / rel).is_file():
                problems.append(f"{where}: own file {OWN_LOGOS / rel} not found")
    return problems


def main(argv: list[str]) -> int:
    """Run the command line (see the module docstring).

    Args:
        argv: Arguments without the program name.

    Returns:
        Exit status.
    """
    cmd = argv[0] if argv else "check"
    if cmd == "list":
        tables = argv[1:] or list(TABLES)
        for table in tables:
            for key in manifest()[table]:
                print(f"{key}\t{resolve(table, key, must_exist=False)}")
        return 0
    if cmd == "check":
        missing = 0
        for table in TABLES:
            for key in manifest()[table]:
                path = resolve(table, key, must_exist=False)
                if not path.is_file():
                    missing += 1
                    print(f"missing\t{table}\t{key}\t{path}", file=sys.stderr)
        print(f"{sum(len(t) for t in manifest().values()) - missing} present, {missing} missing")
        return 1 if missing else 0
    if cmd == "validate":
        problems = validate()
        for problem in problems:
            print(f"invalid\t{problem}")
        print(f"{sum(len(t) for t in manifest().values())} entries, {len(problems)} invalid")
        return 1 if problems else 0
    if cmd == "owners":
        owners: dict[str, list[str]] = {}
        for table in TABLES:
            for key, e in manifest()[table].items():
                if not e.get("own"):
                    owners.setdefault(e["owner"], []).append(key)
        for owner in sorted(owners, key=str.lower):
            print(f"{owner}\t{', '.join(owners[owner])}")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
