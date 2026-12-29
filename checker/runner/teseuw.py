#!/usr/bin/env python3
"""Run the version of Teseu's checker that this project pins.

    python3 teseuw.py check --since main     every word goes to the checker
    python3 teseuw.py --update 0.2.0         try that version on this project, and pin it only if it passes

This file and teseu.pin, beside it, are all that a project holds. The first run downloads the pinned version, compares
its SHA-256 with the pin and keeps it in the cache of the computer. Later runs need no network.
Exit 2: the pinned version could not run. Any other exit is the checker's.

SPDX-License-Identifier: MIT-0. Copy this file with no notice, and do not edit the copy.
"""

import hashlib
import os
import re
import subprocess
import sys
import tempfile
import tomllib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PIN = ROOT / "teseu.pin"
FIELDS = {"version", "url", "sha256"}


class Refused(Exception):
    pass


def read_pin() -> dict:
    try:
        pin = tomllib.loads(PIN.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Refused(f"{PIN}: {error}") from error
    if set(pin) != FIELDS or not all(isinstance(value, str) for value in pin.values()):
        raise Refused(f"{PIN}: needs exactly these texts: {', '.join(sorted(FIELDS))}")
    return pin


def cache() -> Path:
    home = os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache"
    return Path(os.environ.get("TESEU_CACHE") or Path(home) / "teseu")


def download(url: str) -> bytes:
    if not url.startswith(("https://", "file://")):
        raise Refused(f"{url}: the address must start with https:// or file://")
    try:
        with urllib.request.urlopen(url, timeout=60) as answer:
            return answer.read()
    except OSError as error:
        raise Refused(f"{url}: {error}") from error


def keep(data: bytes) -> tuple[Path, str]:
    """Write the checker in the cache under its own SHA-256, whole or not at all."""
    digest = hashlib.sha256(data).hexdigest()
    place = cache() / f"{digest}.pyz"
    place.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=place.parent, delete=False) as new:
        new.write(data)
    os.replace(new.name, place)
    return place, digest


def pinned(pin: dict) -> Path:
    place = cache() / f"{pin['sha256']}.pyz"
    if place.is_file() and hashlib.sha256(place.read_bytes()).hexdigest() == pin["sha256"]:
        return place
    place, digest = keep(download(pin["url"]))
    if digest != pin["sha256"]:
        place.unlink()
        raise Refused(f"{pin['url']} has the SHA-256 {digest}, and the pin says {pin['sha256']}")
    return place


def update(version: str) -> int:
    if not re.fullmatch(r"\d+\.\d+\.\d+((a|b|rc)\d+)?", version):
        raise Refused(f"{version!r} is not a version such as 0.2.0 or 0.2.0b1")
    pin = read_pin()
    if pin["version"] not in pin["url"]:
        raise Refused(f"{PIN}: the address does not name the version {pin['version']}, so the new address is unknown")
    url = pin["url"].replace(pin["version"], version)
    place, digest = keep(download(url))
    said = subprocess.run([sys.executable, str(place), "--version"], capture_output=True, text=True).stdout.strip()
    if said != f"teseu {version}":
        raise Refused(f"{url} says that it is {said!r}")
    status = subprocess.run([sys.executable, str(place), "check"], cwd=ROOT).returncode
    if status:
        print(f"teseuw: {version} does not pass here, so the pin stays at {pin['version']}", file=sys.stderr)
        return status
    new = PIN.with_suffix(".new")
    new.write_text(f'version = "{version}"\nurl = "{url}"\nsha256 = "{digest}"\n', encoding="utf-8")
    new.replace(PIN)
    print(f"teseuw: {version} passes here, and teseu.pin now names it")
    return 0


def main(words: list[str]) -> int:
    if words[:1] == ["--update"]:
        if len(words) != 2:
            raise Refused("write one version after --update")
        return update(words[1])
    return subprocess.run([sys.executable, str(pinned(read_pin())), *words]).returncode


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Refused as error:
        print(f"teseuw: {error}", file=sys.stderr)
        sys.exit(2)
