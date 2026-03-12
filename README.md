# Auto-Parse

![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue) ![License: MIT](https://img.shields.io/github/license/VoxCore84/auto-parse) ![GitHub release](https://img.shields.io/github/v/release/VoxCore84/auto-parse)

Session-aware log monitoring and debugging pipeline with plugin parsers, alert fingerprinting, HTML dashboard, and system tray integration.

Watches your server's log files, categorizes entries, deduplicates alerts, and generates rich output -- text reports, an auto-refreshing HTML dashboard, and desktop notifications for critical events.

## Features

- **Incremental log tailing** -- reads only new content, handles truncation/rotation
- **Plugin parser system** -- auto-discovers parsers from the `parsers/` directory
- **Alert fingerprinting** -- SHA256-based dedup so you only see truly new errors
- **Session lifecycle** -- detects server start/stop, archives previous sessions, generates summaries
- **HTML dashboard** -- dark-themed, auto-refreshing, single-file dashboard
- **System tray icon** -- green/yellow/red status indicator (optional, requires `pystray`)
- **Windows toast notifications** -- desktop alerts for fatals and crashes (optional, requires `winotify`)
- **Configurable pipeline** -- run external tools on server shutdown
- **Adaptive polling** -- slows down when idle, speeds up on activity
- **Atomic writes** -- no half-written output files

## Quick Start

```bash
# Install
pip install -e .

# Copy and customize config
cp auto_parse.example.toml auto_parse.toml

# One-shot parse
auto-parse

# Watch mode (main mode)
auto-parse --watch

# With system tray icon
auto-parse --watch --tray
```

## Configuration

All configuration lives in `auto_parse.toml`. See `auto_parse.example.toml` for all options.

Key settings:

```toml
app_name = "My Server Monitor"

[paths]
runtime_dir = "/path/to/server"    # Where your log files are
output_dir_name = "output"         # Where parsed output goes

[server]
process_name = "myserver.exe"      # Process to monitor for start/stop
```

## Writing Custom Parsers

Drop a Python file in `auto_parse/parsers/` with a `create(config)` function that returns a `LineParser` or `ScanParser`:

```python
"""my_parser.py -- custom log parser."""
from .base import ParsedEntry, Severity, extract_ts, LineParser

class MyParser:
    name = "MyLog"
    log_file = "my.log"  # Relative to runtime_dir

    def __init__(self, config):
        pass

    def parse_lines(self, lines, line_offset=0):
        entries = []
        for i, line in enumerate(lines):
            if "ERROR" in line:
                entries.append(ParsedEntry(
                    timestamp=extract_ts(line) or "",
                    source=self.name,
                    category="error",
                    severity=Severity.ERROR,
                    text=line[:300],
                    line_number=line_offset + i + 1,
                ))
        return entries

def create(config):
    return MyParser(config)
```

### Parser Protocols

**`LineParser`** -- tails a log file, receives new lines:
- `name: str` -- parser identifier
- `log_file: str` -- filename relative to `runtime_dir`
- `parse_lines(lines, line_offset=0) -> list[ParsedEntry]`

**`ScanParser`** -- scans a resource (files, directories, etc.):
- `name: str` -- parser identifier
- `scan() -> list[ParsedEntry]`
- `should_rescan() -> bool`

## Built-in Parsers

| Parser | Type | Watches | Description |
|--------|------|---------|-------------|
| `server_log` | Line | `Server.log` | ERROR/WARN/FATAL with context lines |
| `bnet_log` | Line | `Bnet.log` | Auth failures, disconnects, build mismatches |
| `gm_log` | Line | `GM.log` | Command extraction with player attribution |

### Contrib Parsers

Example parsers for TrinityCore/WoW servers in `parsers/contrib/`:

| Parser | Type | Description |
|--------|------|-------------|
| `db_errors` | Line | 57-pattern categorizer for `DBErrors.log` |
| `debug_log` | Line | Subsystem keyword detection |
| `crashes` | Scan | Windows crash dump scanner |
| `dbcache` | Scan | WoW client DBCache.bin decoder |

To use contrib parsers, copy them from `parsers/contrib/` to `parsers/`.

## Output Files

| File | Description |
|------|-------------|
| `alerts.txt` | New error-level entries (deduplicated) |
| `timeline.txt` | Chronological event log |
| `server_errors.txt` | Server.log errors and warnings |
| `db_errors_summary.txt` | Categorized DB error counts |
| `debug_summary.txt` | Debug log entries by category |
| `gm_commands.txt` | GM command frequency and log |
| `crashes.txt` | Crash dump summaries |
| `session_summary.txt` | End-of-session statistics |
| `_Session_Brief.md` | Markdown session brief |
| `dashboard.html` | Auto-refreshing HTML dashboard |

## CLI Options

```
auto-parse [options]

Options:
  --watch           Session-aware watch mode (main mode)
  --dashboard       Generate dashboard from current state
  -c, --config      Path to auto_parse.toml
  -i, --interval    Override poll interval (seconds)
  -v, --verbose     Verbose output
  --tray            Enable system tray icon
  --no-notify       Disable notifications
  --no-dashboard    Disable HTML dashboard
```

## Requirements

- **Python 3.11+** (uses `tomllib`)
- **[Rich](https://rich.readthedocs.io/)** -- terminal formatting

Optional:
- **[pystray](https://github.com/moses-palmer/pystray)** + **[Pillow](https://pillow.readthedocs.io/)** -- system tray icon
- **[winotify](https://github.com/versa-syahptr/winotify)** -- Windows toast notifications

## License

MIT
