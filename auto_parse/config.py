"""Configuration for Auto-Parse pipeline.

Loads settings from auto_parse.toml with sensible defaults.
Every path, interval, and feature toggle is configurable.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

CONFIG_DIR = Path(__file__).parent.parent  # parent of auto_parse/


@dataclass
class PathsConfig:
    runtime_dir: Path = field(default_factory=lambda: Path("."))
    output_dir_name: str = "output"
    crashes_dir_name: str = "Crashes"
    extra_capture_dirs: list[str] = field(default_factory=list)
    extra_capture_globs: list[str] = field(default_factory=list)

    @property
    def output_dir(self) -> Path:
        return self.runtime_dir / self.output_dir_name

    @property
    def crashes_dir(self) -> Path:
        return self.runtime_dir / self.crashes_dir_name

    @property
    def state_file(self) -> Path:
        return self.output_dir / ".auto_parse_state.json"

    @property
    def seen_file(self) -> Path:
        return self.output_dir / ".auto_parse_seen.json"

    @property
    def log_file(self) -> Path:
        return self.output_dir / "auto_parse.log"


@dataclass
class ServerConfig:
    process_name: str = ""
    crash_filename_pattern: str = ""


@dataclass
class WatchConfig:
    interval: int = 5
    idle_multiplier: int = 3
    idle_threshold: int = 20
    max_interval: int = 30


@dataclass
class NotifyConfig:
    enabled: bool = True
    on_fatal: bool = True
    on_crash: bool = True
    on_error: bool = False


@dataclass
class DashboardConfig:
    enabled: bool = True
    refresh_seconds: int = 5


@dataclass
class AlertsConfig:
    suppress_known: bool = True
    max_seen: int = 10000


@dataclass
class TrayConfig:
    enabled: bool = False


@dataclass
class OutputConfig:
    verbose: bool = False
    timeline_limit: int = 500


@dataclass
class PipelineConfig:
    enabled: bool = False
    commands: list[dict] = field(default_factory=list)


@dataclass
class Config:
    app_name: str = "Auto-Parse"
    paths: PathsConfig = field(default_factory=PathsConfig)
    server: ServerConfig = field(default_factory=ServerConfig)
    watch: WatchConfig = field(default_factory=WatchConfig)
    notifications: NotifyConfig = field(default_factory=NotifyConfig)
    dashboard: DashboardConfig = field(default_factory=DashboardConfig)
    alerts: AlertsConfig = field(default_factory=AlertsConfig)
    tray: TrayConfig = field(default_factory=TrayConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    pipeline: PipelineConfig = field(default_factory=PipelineConfig)


def _apply_section(obj: object, data: dict) -> None:
    """Apply TOML dict values to a dataclass instance."""
    for k, v in data.items():
        if not hasattr(obj, k):
            continue
        current = getattr(obj, k)
        if isinstance(current, Path):
            setattr(obj, k, Path(v))
        elif isinstance(current, bool):
            setattr(obj, k, bool(v))
        elif isinstance(current, int):
            setattr(obj, k, int(v))
        else:
            setattr(obj, k, v)


def load_config(path: Path | None = None) -> Config:
    """Load config from TOML file. Missing keys use defaults."""
    path = path or CONFIG_DIR / "auto_parse.toml"
    cfg = Config()

    if not path.exists():
        return cfg

    with open(path, "rb") as f:
        data = tomllib.load(f)

    # Top-level keys
    if "app_name" in data:
        cfg.app_name = data["app_name"]

    section_map = {
        "paths": cfg.paths,
        "server": cfg.server,
        "watch": cfg.watch,
        "notifications": cfg.notifications,
        "dashboard": cfg.dashboard,
        "alerts": cfg.alerts,
        "tray": cfg.tray,
        "output": cfg.output,
        "pipeline": cfg.pipeline,
    }

    for name, obj in section_map.items():
        if name in data:
            _apply_section(obj, data[name])

    return cfg
