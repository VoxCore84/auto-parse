"""Configurable command pipeline -- runs external tools on server shutdown.

Commands are defined in auto_parse.toml under [pipeline].
"""

from __future__ import annotations

import logging
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from .writers import atomic_write

if TYPE_CHECKING:
    from .config import Config

log = logging.getLogger("auto_parse")


class Pipeline:
    """Runs a configured sequence of external commands."""

    def __init__(self, config: Config) -> None:
        self._cfg = config.paths
        self._commands = config.pipeline.commands
        self._enabled = config.pipeline.enabled

    def run(self, console_print=print) -> bool:
        """Run all configured pipeline commands. Returns True if any ran."""
        if not self._enabled or not self._commands:
            console_print("  [pipeline] No pipeline commands configured")
            return False

        success = True
        out_dir = self._cfg.output_dir

        for cmd_config in self._commands:
            name = cmd_config.get("name", "unnamed")
            command = cmd_config.get("command", [])
            cwd = cmd_config.get("cwd", str(out_dir))
            timeout = cmd_config.get("timeout", 300)
            output_file = cmd_config.get("output_file", "")

            if not command:
                continue

            console_print(f"  [pipeline] Running {name}...")
            try:
                r = subprocess.run(
                    command,
                    capture_output=True, text=True,
                    timeout=timeout, cwd=cwd,
                )
                console_print(f"  [pipeline] {name} exit={r.returncode}")
                if output_file and r.stdout:
                    atomic_write(out_dir / output_file, r.stdout)
                if r.returncode != 0:
                    log.error("%s failed: %s", name, r.stderr[:500])
                    success = False
            except subprocess.TimeoutExpired:
                console_print(f"  [pipeline] {name} timed out ({timeout}s)")
                success = False
            except Exception as e:
                console_print(f"  [pipeline] {name} error: {e}")
                success = False

        return success
