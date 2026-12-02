from datetime import date, datetime
from pathlib import Path
import re


def _sluggify(text: str) -> str:
    return re.sub(r"[^a-z0-9-]", "", text.lower().replace(" ", "-")).strip("-")


def _plan_filename(milestone: str, title: str) -> str:
    return f"{milestone}-{_sluggify(title)}-plan.md"


def write_plan(
    milestone: str,
    title: str,
    description: str,
    dependencies: list[str] | None = None,
    sections: list[tuple[str, str]] | None = None,
    output_dir: str | Path = "docs/plans",
    dry_run: bool = False,
) -> Path | None:
    lines = [f"# {milestone} Plan: {title}", "", description, ""]
    if dependencies:
        lines.append(f"Dependencies: {', '.join(dependencies)}")
        lines.append("")
    if sections:
        for heading, body in sections:
            lines.append(f"## {heading}")
            lines.append("")
            lines.append(body)
            lines.append("")
    content = "\n".join(lines).strip() + "\n"
    if dry_run:
        print(content)
        return None
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / _plan_filename(milestone, title)
    path.write_text(content)
    return path


def _next_counter(existing: list[str]) -> int:
    today = date.today().isoformat()
    today_files = [f for f in existing if f.startswith(today)]
    if not today_files:
        return 1
    max_n = 0
    for f in today_files:
        match = re.match(rf"{re.escape(today)}_(\d+)-", f)
        if match:
            max_n = max(max_n, int(match.group(1)))
    return max_n + 1


def _task_log_filename(milestone: str, title: str, counter: int) -> str:
    today = date.today().isoformat()
    slug = _sluggify(title) or _sluggify(milestone)
    return f"{today}_{counter:03d}-{slug}.md"


def write_task_log(
    milestone: str,
    summary: str,
    changes: list[tuple[str, str]] | None = None,
    decisions: list[tuple[str, str]] | None = None,
    log_dir: str | Path = "docs/task-completed",
    dry_run: bool = False,
) -> Path | None:
    log_dir = Path(log_dir)
    if log_dir.exists():
        existing = [p.name for p in log_dir.glob("*.md")]
    else:
        existing = []
    counter = _next_counter(existing)
    filename = _task_log_filename(milestone, summary.split(".")[0] if "." in summary else summary, counter)
    lines = [f"# 1-line: {milestone} — {summary}", ""]
    if changes:
        lines.append("## Changes")
        lines.append("")
        for change_type, detail in changes:
            lines.append(f"- **{change_type}:** {detail}")
        lines.append("")
    if decisions:
        lines.append("## Decisions")
        lines.append("")
        for decision, choice in decisions:
            lines.append(f"- **{decision}:** {choice}")
        lines.append("")
    content = "\n".join(lines).strip() + "\n"
    if dry_run:
        print(content)
        return None
    log_dir.mkdir(parents=True, exist_ok=True)
    path = log_dir / filename
    path.write_text(content)
    return path


def _finding_to_md(finding: dict) -> str:
    sev = finding.get("severity", "INFO")
    file = finding.get("file", "")
    line = finding.get("line", "")
    issue = finding.get("issue", "")
    fix = finding.get("fix", "")
    line_str = f":{line}" if line else ""
    return f"- **{sev}** `{file}{line_str}` — {issue}. Fix: {fix}."


def write_code_review(
    milestone: str,
    verdict: str,
    findings: list[dict],
    output_dir: str | Path = "docs/code-review",
    dry_run: bool = False,
) -> Path | None:
    lines = [f"# {milestone} Code Review", "", f"**Verdict:** {verdict}", "", "## Findings", ""]
    for finding in findings:
        lines.append(_finding_to_md(finding))
    lines.append("")
    content = "\n".join(lines).strip() + "\n"
    if dry_run:
        print(content)
        return None
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{milestone}-code-review.md"
    path = output_dir / filename
    path.write_text(content)
    return path
