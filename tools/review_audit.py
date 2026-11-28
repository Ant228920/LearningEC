#!/usr/bin/env python3
"""Аудит актуальності: перевіряє паспорти front matter у docs/. Лише stdlib.

    python tools/review_audit.py [--today РРРР-ММ-ДД]

Прострочені сторінки виводяться списком (збірку не зупиняють).
Код 1 — паспорт відсутній або некоректний.
"""
import argparse
import os
import re
import sys
from datetime import date
from pathlib import Path

STATUSES = {"draft", "in-review", "published", "deprecated"}


def passport(path: Path) -> dict[str, str]:
    match = re.match(r"\A---\n(.*?)\n---\n", path.read_text(encoding="utf-8-sig"), re.S)
    if not match:
        return {}
    pairs = (line.split(":", 1) for line in match.group(1).splitlines() if ":" in line)
    return {key.strip(): value.strip() for key, value in pairs}


def problem(meta: dict[str, str]) -> str | None:
    if not meta.get("owner"):
        return "немає owner"
    if meta.get("status") not in STATUSES:
        return "некоректний status"
    try:
        date.fromisoformat(meta.get("review_date", ""))
    except ValueError:
        return "некоректний review_date"
    if meta["status"] == "deprecated" and not meta.get("superseded_by"):
        return "deprecated без superseded_by"
    return None


def audit(root: Path, today: date) -> tuple[list[str], list[str], list[str]]:
    invalid, overdue, deprecated = [], [], []
    for path in sorted(root.rglob("*.md")):
        meta, name = passport(path), path.as_posix()
        error = problem(meta)
        if error:
            invalid.append(f"{name}: {error}")
        elif meta["status"] == "deprecated":
            deprecated.append(f"{name} -> {meta['superseded_by']}")
        elif date.fromisoformat(meta["review_date"]) < today:
            overdue.append(f"{name}: review_date {meta['review_date']}, власник {meta['owner']}")
    return invalid, overdue, deprecated


def section(title: str, items: list[str]) -> str:
    lines = "\n".join(f"- {item}" for item in items) or "- немає"
    return f"### {title}: {len(items)}\n\n{lines}\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--today", type=date.fromisoformat, default=date.today())
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    invalid, overdue, deprecated = audit(Path("docs"), args.today)
    report = "\n".join([
        f"## Аудит review_date на {args.today}\n",
        section("Прострочені сторінки", overdue),
        section("Deprecated", deprecated),
        section("Некоректні паспорти", invalid),
    ])
    print(report)
    summary = os.getenv("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write(report)
    return 1 if invalid else 0


if __name__ == "__main__":
    sys.exit(main())
