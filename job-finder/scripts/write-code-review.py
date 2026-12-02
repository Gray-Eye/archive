#!/usr/bin/env python3
"""Generate a code review document in docs/code-review/.

Usage:
    python scripts/write-code-review.py --milestone M11 --verdict "PASS" \\
        --finding "HIGH|src/foo.py:10|No guard|Add guard"
"""

import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description="Generate code review document")
    parser.add_argument("--milestone", required=True, help="Milestone ID")
    parser.add_argument("--verdict", required=True, help="Overall verdict")
    parser.add_argument("--finding", action="append", default=[], help="Finding in 'SEV|file:line|issue|fix' format")
    parser.add_argument("--output-dir", default="docs/code-review", help="Output directory")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing")
    args = parser.parse_args()

    sys.path.insert(0, ".")
    from src.docgen import write_code_review

    findings = []
    for f in args.finding:
        parts = f.split("|", 3)
        if len(parts) == 4:
            sev, loc, issue, fix = parts
            file_line = loc.rsplit(":", 1)
            file_path = file_line[0]
            line_num = int(file_line[1]) if len(file_line) > 1 and file_line[1].isdigit() else None
            findings.append({
                "severity": sev.strip(),
                "file": file_path.strip(),
                "line": line_num,
                "issue": issue.strip(),
                "fix": fix.strip(),
            })

    result = write_code_review(
        milestone=args.milestone,
        verdict=args.verdict,
        findings=findings,
        output_dir=args.output_dir,
        dry_run=args.dry_run,
    )
    if result:
        print(f"Written: {result}")


if __name__ == "__main__":
    main()
