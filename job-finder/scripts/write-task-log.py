#!/usr/bin/env python3
"""Generate a task completion log in docs/task-completed/.

Usage:
    python scripts/write-task-log.py --milestone M11 --summary "Done X." \\
        --change "Created|src/foo.py" --decision "Engine|Bar"
"""

import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description="Generate task completion log")
    parser.add_argument("--milestone", required=True, help="Milestone ID (e.g., M11)")
    parser.add_argument("--summary", required=True, help="One-line summary")
    parser.add_argument("--change", action="append", default=[], help="Change in 'Type|Detail' format")
    parser.add_argument("--decision", action="append", default=[], help="Decision in 'Question|Choice' format")
    parser.add_argument("--log-dir", default="docs/task-completed", help="Task log directory")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing")
    args = parser.parse_args()

    sys.path.insert(0, ".")
    from src.docgen import write_task_log

    changes = []
    for c in args.change:
        if "|" in c:
            t, d = c.split("|", 1)
            changes.append((t.strip(), d.strip()))

    decisions = []
    for d in args.decision:
        if "|" in d:
            q, c = d.split("|", 1)
            decisions.append((q.strip(), c.strip()))

    result = write_task_log(
        milestone=args.milestone,
        summary=args.summary,
        changes=changes or None,
        decisions=decisions or None,
        log_dir=args.log_dir,
        dry_run=args.dry_run,
    )
    if result:
        print(f"Written: {result}")


if __name__ == "__main__":
    main()
