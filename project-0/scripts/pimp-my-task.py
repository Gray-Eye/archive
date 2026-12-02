#!/usr/bin/env python3
"""
pimp-my-task — Enhance Next_build tasks for better execution.

Reads a Next_build.txt or Next_build.md file, identifies tasks,
and inserts Context/Goal/Acceptance Criteria sections where missing.

Usage:
    python scripts/pimp-my-task.py                          # auto-detect
    python scripts/pimp-my-task.py path/to/Next_build.md     # specific file
    python scripts/pimp-my-task.py --write                   # write without prompt
"""

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")  # noqa: E402


def find_next_build(start: Path) -> Path | None:
    for p in [start] + list(start.parents):
        for name in ("Next_build.txt", "Next_build.md"):
            candidate = p / name
            if candidate.is_file():
                return candidate
    return None


def find_task_ranges(lines: list[str]) -> list[tuple[int, int, str]]:
    """Return list of (start_line, end_line, header_text) for each task block.

    Handles two formats:
      - Markdown: ## TASK N ... (runs until next ## or EOF)
      - Text:     Task N ... or @ scope (runs until next Task or @ or EOF)
    """
    ext = None
    for line in lines[:5]:
        if line.strip().startswith("# "):
            ext = ".md"
            break
    is_md = ext == ".md"

    task_starts = []
    for i, line in enumerate(lines):
        stripped = line.strip()
        if is_md:
            if re.match(r"^##\s+TASK\s+\d+", stripped, re.IGNORECASE):
                task_starts.append((i, stripped))
        else:
            if re.match(r"^@\s+", stripped, re.IGNORECASE):
                task_starts.append((i, stripped))

    # Break at non-task markdown section headings (## but not ## TASK)
    stop_lines = set()
    if is_md:
        for i, line in enumerate(lines):
            stripped = line.strip()
            if re.match(r"^##\s+(?!TASK\b)", stripped, re.IGNORECASE):
                stop_lines.add(i)

    if not task_starts:
        return []

    ranges = []
    for idx, (start, header) in enumerate(task_starts):
        # End at next task, next non-task heading, or EOF
        candidates = []
        if idx + 1 < len(task_starts):
            candidates.append(task_starts[idx + 1][0])
        for s in stop_lines:
            if s > start:
                candidates.append(s)
        candidates.sort()
        end = candidates[0] if candidates else len(lines)
        ranges.append((start, end, header))
    return ranges


def sections_exist(block: list[str]) -> dict[str, bool]:
    """Check which structured sections exist in a task block."""
    text = "\n".join(block)
    return {
        "context": bool(re.search(r"^\s*Context\s*:?", text, re.MULTILINE | re.IGNORECASE)),
        "goal": bool(re.search(r"^\s*Goal\s*:?", text, re.MULTILINE | re.IGNORECASE)),
        "acceptance": bool(re.search(r"(Acceptance\s*Criteria|^\s*-\s*\[.?\])", text, re.MULTILINE | re.IGNORECASE)),
    }


def inject_sections(block: list[str], missing: dict[str, bool]) -> list[str]:
    """Insert missing sections at the end of the block."""
    result = [line.rstrip() for line in block]
    # Trim trailing blank lines
    while result and result[-1] == "":
        result.pop()

    if missing.get("context"):
        result.append("")
        result.append("Context:")
        result.append("TODO: Why does this task exist? What problem does it solve?")
    if missing.get("goal"):
        result.append("")
        result.append("Goal:")
        result.append("TODO: What does 'done' look like?")
    if missing.get("acceptance"):
        result.append("")
        result.append("Acceptance Criteria:")
        result.append("- [ ] TODO: Define verifiable criteria")

    return result


def enhance_file(filepath: Path, write: bool = False) -> bool:
    """Enhance a Next_build file. Returns True if changes were made."""
    original_text = filepath.read_text(encoding="utf-8")
    lines = original_text.splitlines()

    ranges = find_task_ranges(lines)
    if not ranges:
        print(f"No tasks found in {filepath.name}")
        return False

    print(f"Found {len(ranges)} task(s):")
    for _, _, header in ranges:
        clean = header.strip().rstrip(":")
        print(f"  {clean}")

    # Check each task for missing sections
    changes: list[tuple[int, int, list[str]]] = []
    for start, end, header in ranges:
        block = lines[start:end]
        present = sections_exist(block)
        missing = {k: not v for k, v in present.items()}

        if not any(missing.values()):
            print(f"  [OK]  {header.strip()}")
            continue

        print(f"  [..]  {header.strip()}  (missing: {', '.join(k for k, v in missing.items() if v)})")
        enhanced = inject_sections(block, missing)
        changes.append((start, end, enhanced))

    if not changes:
        print("\nAll tasks are already well-structured.")
        return False

    if not write:
        print("\nWould insert missing Context/Goal/Acceptance Criteria sections.")
        reply = input("\nApply changes? [y/N]: ").strip().lower()
        if reply not in ("y", "yes"):
            print("Aborted.")
            return False

    # Build new content
    new_lines = list(lines)
    for start, end, enhanced in reversed(changes):
        new_lines[start:end] = enhanced

    new_text = "\n".join(new_lines)

    # Normalize: collapse >2 blank lines to 2, ensure blank before ## headings
    normalized = []
    for i, line in enumerate(new_lines):
        stripped = line.rstrip()
        if re.match(r"^##\s", stripped) and i > 0 and new_lines[i - 1].strip() != "":
            normalized.append("")
        normalized.append(stripped)
    new_lines = normalized
    # Collapse runs of 3+ blank lines to 2
    result = []
    blank_run = 0
    for line in new_lines:
        if line == "":
            blank_run += 1
            if blank_run <= 2:
                result.append(line)
        else:
            blank_run = 0
            result.append(line)
    new_lines = result

    new_text = "\n".join(new_lines)

    # Show what's different
    if original_text != new_text:
        backup = filepath.with_suffix(filepath.suffix + ".bak")
        shutil.copy2(filepath, backup)
        filepath.write_text(new_text, encoding="utf-8")
        print(f"\nWritten: {filepath}")
        print(f"Backup:  {backup}")
        return True

    print("\nNo changes needed.")
    return False


def main():
    parser = argparse.ArgumentParser(description="pimp-my-task — enhance Next_build tasks")
    parser.add_argument("file", nargs="?", type=Path, help="Path to Next_build file")
    parser.add_argument("--write", "-w", action="store_true", help="Write without prompting")
    args = parser.parse_args()

    filepath = args.file or find_next_build(Path.cwd())
    if not filepath or not filepath.is_file():
        print("No Next_build file found. Pass a path or run from a project directory.")
        sys.exit(1)

    enhance_file(filepath, write=args.write)


if __name__ == "__main__":
    main()
