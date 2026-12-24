#!/usr/bin/env python3
"""Keep this list honest: validate entries, and optionally check links live.

Offline (the default) it parses README.md and fails if any entry is missing
its Free / Card / Catch fields, uses a non-https link, or duplicates another
entry. With --online it also sends a HEAD request to every entry link.

Stdlib only, on purpose: anyone can run it with a bare Python 3.9+.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

ENTRY_RE = re.compile(r"^- \[(?P<name>[^\]]+)\]\((?P<url>https?://[^)\s]+)\)(?P<rest>.*)$")
REQUIRED_FIELDS = ("**Free:**", "**Card:**", "**Catch:**")
DEFAULT_TIMEOUT = 10.0
DEFAULT_WORKERS = 8
USER_AGENT = "awesome-free-devtools link checker (+https://github.com/codewithkrrish/awesome-free-devtools)"


@dataclass
class Entry:
    """One list entry parsed out of the README."""

    name: str
    url: str
    section: str
    line_no: int
    rest: str = ""


@dataclass
class Report:
    """Validation result: entries found plus every problem, in file order."""

    entries: list[Entry] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.problems


def parse_entries(text: str) -> list[Entry]:
    """Pull every `- [Name](url) ...` bullet out of the markdown."""
    entries: list[Entry] = []
    section = ""
    for line_no, line in enumerate(text.splitlines(), start=1):
        if line.startswith("## "):
            section = line[3:].strip()
        match = ENTRY_RE.match(line.strip())
        if match:
            entries.append(
                Entry(
                    name=match.group("name").strip(),
                    url=match.group("url").strip(),
                    section=section,
                    line_no=line_no,
                    rest=match.group("rest"),
                )
            )
    return entries


def validate(entries: list[Entry]) -> list[str]:
    """Check the fields every entry in this list has to carry."""
    problems: list[str] = []
    seen_names: dict[str, int] = {}
    seen_urls: dict[str, int] = {}
    for entry in entries:
        where = f"line {entry.line_no} ({entry.name})"
        if not entry.url.startswith("https://"):
            problems.append(f"{where}: link is not https")
        for required in REQUIRED_FIELDS:
            if required not in entry.rest:
                problems.append(f"{where}: missing {required} field")
        if "**Card:** No" not in entry.rest and "**Card:** Yes" not in entry.rest:
            problems.append(f"{where}: Card field must say No or Yes")
        key = entry.name.lower()
        if key in seen_names:
            problems.append(f"{where}: duplicate of line {seen_names[key]}")
        seen_names[key] = entry.line_no
        if entry.url in seen_urls:
            problems.append(f"{where}: same URL as line {seen_urls[entry.url]}")
        seen_urls[entry.url] = entry.line_no
    return problems


def check_url(url: str, timeout: float = DEFAULT_TIMEOUT) -> tuple[str, str]:
    """HEAD one URL; fall back to a ranged GET when a server refuses HEAD."""
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
        if method == "GET":
            request.add_header("Range", "bytes=0-0")
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return url, f"ok {response.status}"
        except urllib.error.HTTPError as error:
            # 403/405/429 usually mean "bot wall", not "dead link" — say so
            # instead of crying wolf, but a real 404/410 is a broken entry.
            if error.code in (403, 405, 429):
                if method == "HEAD":
                    continue
                return url, f"blocked {error.code} (bot wall, check by hand)"
            return url, f"broken {error.code}"
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            return url, f"unreachable ({error.__class__.__name__})"
    return url, "unreachable"


def check_online(entries: list[Entry], timeout: float, workers: int) -> list[str]:
    """Check every entry link concurrently; return one line per failure."""
    urls = [entry.url for entry in entries]
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        results = dict(pool.map(lambda u: check_url(u, timeout), urls))
    failures = []
    for entry in entries:
        status = results[entry.url]
        if status.startswith(("broken", "unreachable")):
            failures.append(f"line {entry.line_no} ({entry.name}): {status} — {entry.url}")
    return failures


def build_report(path: Path) -> Report:
    """Read a markdown file and validate its entries."""
    if not path.is_file():
        raise FileNotFoundError(f"no such file: {path}")
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        raise ValueError(f"file is empty: {path}")
    entries = parse_entries(text)
    report = Report(entries=entries)
    if not entries:
        report.problems.append("no entries found — expected '- [Name](https://...) **Free:** ...' bullets")
    report.problems.extend(validate(entries))
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate the awesome-free-devtools list.")
    parser.add_argument("path", nargs="?", default="README.md", help="markdown file to check (default: README.md)")
    parser.add_argument("--online", action="store_true", help="also HEAD every entry link (needs network)")
    parser.add_argument("--list", action="store_true", help="print every entry, grouped by section")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="per-request timeout in seconds")
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS, help="parallel link checks with --online")
    args = parser.parse_args(argv)

    try:
        report = build_report(Path(args.path))
    except (FileNotFoundError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    problems = list(report.problems)
    if args.online and report.entries:
        problems.extend(check_online(report.entries, args.timeout, args.workers))

    if args.json:
        print(json.dumps({
            "entries": [
                {"name": e.name, "url": e.url, "section": e.section, "line": e.line_no}
                for e in report.entries
            ],
            "problems": problems,
            "ok": not problems,
        }, indent=2))
    else:
        if args.list:
            current = None
            for entry in report.entries:
                if entry.section != current:
                    current = entry.section
                    print(f"\n{current}")
                print(f"  {entry.name} — {entry.url}")
            print()
        for problem in problems:
            print(f"FAIL {problem}", file=sys.stderr)
        sections = len({e.section for e in report.entries})
        verdict = "all good" if not problems else f"{len(problems)} problem(s)"
        print(f"{len(report.entries)} entries in {sections} sections — {verdict}")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
