from datetime import date
from pathlib import Path

import pytest


def test_write_plan_creates_file(tmp_path: Path):
    from src.docgen import write_plan
    output_dir = tmp_path / "plans"
    result = write_plan(
        milestone="M11",
        title="Docs Automation",
        description="Scripts for automated doc generation.",
        dependencies=["M3", "M4"],
        sections=[("Implementation", "Write the code."), ("Testing", "Test the code.")],
        output_dir=output_dir,
        dry_run=False,
    )
    assert result.exists()
    content = result.read_text()
    assert "# M11 Plan: Docs Automation" in content
    assert "Dependencies: M3, M4" in content
    assert "## Implementation" in content
    assert "## Testing" in content


def test_write_plan_dry_run_does_not_write(tmp_path: Path):
    from src.docgen import write_plan
    output_dir = tmp_path / "plans"
    result = write_plan(
        milestone="M11",
        title="Test",
        description="Test.",
        output_dir=output_dir,
        dry_run=True,
    )
    assert result is None
    assert not output_dir.exists()


def test_write_plan_naming():
    from src.docgen import _plan_filename
    name = _plan_filename("M11", "Docs Automation")
    assert name == "M11-docs-automation-plan.md"


def test_write_task_log_creates_file(tmp_path: Path):
    from src.docgen import write_task_log
    log_dir = tmp_path / "task-completed"
    result = write_task_log(
        milestone="M11",
        summary="Docs automation scripts.",
        changes=[("Created", "src/docgen.py")],
        decisions=[("Engine", "Simple text-based, no dependencies")],
        log_dir=log_dir,
        dry_run=False,
    )
    assert result.exists()
    content = result.read_text()
    assert "# 1-line:" in content
    assert "M11" in content
    assert "src/docgen.py" in content


def test_write_task_log_dry_run(tmp_path: Path):
    from src.docgen import write_task_log
    log_dir = tmp_path / "task-completed"
    result = write_task_log(
        milestone="M11",
        summary="Test.",
        log_dir=log_dir,
        dry_run=True,
    )
    assert result is None
    assert not log_dir.exists()


def test_write_task_log_auto_increments(tmp_path: Path):
    from src.docgen import write_task_log
    log_dir = tmp_path / "task-completed"
    log_dir.mkdir(parents=True)
    today = date.today().isoformat()
    (log_dir / f"{today}_001-test-first.md").write_text("# old")
    result = write_task_log(
        milestone="M11",
        summary="Second log.",
        log_dir=log_dir,
        dry_run=False,
    )
    assert result.name == f"{today}_002-second-log.md"


def test_write_task_log_counter_format():
    from src.docgen import _next_counter
    today = date.today().isoformat()
    existing = [f"{today}_001-first.md", f"{today}_003-third.md", "other-date_001-other.md"]
    assert _next_counter(existing) == 4


def test_write_task_log_empty_dir():
    from src.docgen import _next_counter
    assert _next_counter([]) == 1


def test_write_code_review_creates_file(tmp_path: Path):
    from src.docgen import write_code_review
    output_dir = tmp_path / "code-review"
    findings = [
        {"severity": "HIGH", "file": "src/docgen.py", "line": 10, "issue": "No error handling", "fix": "Add try/except"},
        {"severity": "MEDIUM", "file": "src/docgen.py", "line": 25, "issue": "Missing docstring", "fix": "Add docstring"},
    ]
    result = write_code_review(
        milestone="M11",
        verdict="PASS with minor issues",
        findings=findings,
        output_dir=output_dir,
        dry_run=False,
    )
    assert result.exists()
    content = result.read_text()
    assert "# M11 Code Review" in content
    assert "HIGH" in content
    assert "No error handling" in content


def test_write_code_review_dry_run(tmp_path: Path):
    from src.docgen import write_code_review
    output_dir = tmp_path / "code-review"
    result = write_code_review(
        milestone="M11",
        verdict="PASS",
        findings=[],
        output_dir=output_dir,
        dry_run=True,
    )
    assert result is None
