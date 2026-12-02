#!/usr/bin/env python3
"""Generate a milestone plan document in docs/plans/.

Usage:
    python scripts/write-plan.py --milestone M11 --title "Docs" --desc "..." \\
        --deps M3,M4 --section "Impl|Details." --section "Test|Verify."
"""

import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description="Generate milestone plan document")
    parser.add_argument("--milestone", required=True, help="Milestone ID (e.g., M11)")
    parser.add_argument("--title", required=True, help="Plan title")
    parser.add_argument("--desc", required=True, help="Plan description")
    parser.add_argument("--deps", default="", help="Comma-separated dependencies")
    parser.add_argument("--section", action="append", default=[], help="Section in 'Heading|Body' format")
    parser.add_argument("--output-dir", default="docs/plans", help="Output directory")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing")
    args = parser.parse_args()

    sys.path.insert(0, ".")
    from src.docgen import write_plan

    deps = [d.strip() for d in args.deps.split(",") if d.strip()]
    sections = []
    for s in args.section:
        if "|" in s:
            heading, body = s.split("|", 1)
            sections.append((heading.strip(), body.strip()))

    result = write_plan(
        milestone=args.milestone,
        title=args.title,
        description=args.desc,
        dependencies=deps or None,
        sections=sections or None,
        output_dir=args.output_dir,
        dry_run=args.dry_run,
    )
    if result:
        print(f"Written: {result}")


if __name__ == "__main__":
    main()
