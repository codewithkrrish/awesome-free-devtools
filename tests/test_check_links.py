"""Tests for check_links.py — run with: python3 -m pytest tests/ -q"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from check_links import build_report, main, parse_entries, validate  # noqa: E402

GOOD = """# List

## Hosting

_Last checked: 2026-12-24_

- [Example](https://example.com) — a host. **Free:** 10 GB. **Card:** No. **Catch:** it pauses.
- [Other](https://other.example.org) — another. **Free:** 1 project. **Card:** Yes. **Catch:** branding.
"""


def test_parse_entries_finds_section_and_fields():
    entries = parse_entries(GOOD)
    assert [e.name for e in entries] == ["Example", "Other"]
    assert entries[0].section == "Hosting"
    assert entries[0].url == "https://example.com"


def test_good_list_validates_clean():
    assert validate(parse_entries(GOOD)) == []


def test_missing_catch_is_a_problem():
    text = "- [X](https://x.example.com) — thing. **Free:** 1 GB. **Card:** No.\n"
    problems = validate(parse_entries(text))
    assert any("Catch" in p for p in problems)


def test_card_field_must_be_yes_or_no():
    text = "- [X](https://x.example.com) — thing. **Free:** 1 GB. **Card:** Maybe. **Catch:** y.\n"
    problems = validate(parse_entries(text))
    assert any("Card field" in p for p in problems)


def test_http_link_and_duplicates_are_flagged():
    text = (
        "- [X](http://x.example.com) — a. **Free:** 1. **Card:** No. **Catch:** y.\n"
        "- [X](http://x.example.com) — b. **Free:** 1. **Card:** No. **Catch:** y.\n"
    )
    problems = validate(parse_entries(text))
    assert any("not https" in p for p in problems)
    assert any("duplicate" in p for p in problems)
    assert any("same URL" in p for p in problems)


def test_non_entry_bullets_are_ignored():
    text = "## Notes\n\n- just a note, no link\n- [not an entry, no fields]\n"
    assert parse_entries(text) == []


def test_build_report_missing_and_empty_files(tmp_path):
    try:
        build_report(tmp_path / "nope.md")
        raise AssertionError("expected FileNotFoundError")
    except FileNotFoundError:
        pass
    empty = tmp_path / "empty.md"
    empty.write_text("   \n")
    try:
        build_report(empty)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_main_exit_codes(tmp_path, capsys):
    good = tmp_path / "README.md"
    good.write_text(GOOD)
    assert main([str(good)]) == 0
    assert "2 entries" in capsys.readouterr().out

    bad = tmp_path / "bad.md"
    bad.write_text("- [X](https://x.example.com) — no fields at all.\n")
    assert main([str(bad)]) == 1

    assert main([str(tmp_path / "missing.md")]) == 2


def test_real_readme_is_valid():
    readme = Path(__file__).resolve().parent.parent / "README.md"
    report = build_report(readme)
    assert report.ok, report.problems
    assert len(report.entries) >= 15
