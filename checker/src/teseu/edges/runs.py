"""Run a check as a process, and keep the last runs of each one in .teseu/runs.json."""

import json
import os
import shlex
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

FOLDER = ".teseu"
VERSION = 1


def run(command: str, folder: Path, stop_after: float) -> dict:
    """Memory is the largest resident size of the check and of what it started, which no check reads under the checker's own."""
    with tempfile.TemporaryFile() as output:
        start = time.monotonic()
        try:
            process = subprocess.Popen(shlex.split(command), cwd=folder, stdin=subprocess.DEVNULL, stdout=output, stderr=output, start_new_session=True)
        except (OSError, ValueError) as error:
            return {"exit": None, "stopped": False, "seconds": 0.0, "memory_mb": 0.0, "output": str(error)}
        stopped = threading.Event()

        def stop():
            stopped.set()
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

        timer = threading.Timer(stop_after, stop)
        timer.start()
        _, status, usage = os.wait4(process.pid, 0)
        timer.cancel()
        process.returncode = os.waitstatus_to_exitcode(status)
        seconds = time.monotonic() - start
        output.seek(0)
        text = output.read().decode("utf-8", "replace")
    memory = usage.ru_maxrss / (1024 * 1024 if sys.platform == "darwin" else 1024)  # bytes on macOS, KiB on Linux
    return {"exit": process.returncode, "stopped": stopped.is_set(), "seconds": seconds, "memory_mb": memory, "output": text}


class History:
    def __init__(self, root: Path):
        self.path = root / FOLDER / "runs.json"
        self.runs: dict[str, list[dict]] = {}
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.runs = data["runs"] if data.get("version") == VERSION else {}
        except (OSError, ValueError, KeyError, AttributeError):
            pass  # no history yet, or one that this version cannot read: the median starts again

    def save(self) -> None:
        self.path.parent.mkdir(exist_ok=True)
        (self.path.parent / ".gitignore").write_text("*\n", encoding="utf-8")
        new = self.path.with_suffix(".new")
        new.write_text(json.dumps({"version": VERSION, "runs": self.runs}, indent=1), encoding="utf-8")
        new.replace(self.path)
