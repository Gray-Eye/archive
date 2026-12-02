"""Pull a GitHub repo and apply superclean's full cleaning pipeline."""

import argparse
import json
import logging
import shutil
import subprocess
import sys
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger("pull-and-clean")


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    log.info("Running: %s", " ".join(cmd))
    return subprocess.run(cmd, cwd=cwd, check=True)


def clone_repo(url: str, target: Path) -> None:
    if target.exists():
        log.warning("%s already exists. Skipping clone.", target)
        return
    log.info("Cloning %s into %s", url, target)
    run(["git", "clone", url, str(target)])


def make_archive(project_dir: Path) -> Path:
    history = project_dir / "v1" / "history"
    history.mkdir(parents=True, exist_ok=True)
    for item in project_dir.iterdir():
        if item.name.startswith(".") or item.name in ("v1", "v2"):
            continue
        dest = history / item.name
        if item.is_dir():
            shutil.copytree(item, dest, dirs_exist_ok=True)
            shutil.rmtree(item)
        else:
            shutil.copy2(item, dest)
            item.unlink()
    log.info("Archived originals to %s", history)
    return history


def create_structure(project_dir: Path) -> None:
    dirs = ["src", "tests", "config", "data"]
    for d in dirs:
        (project_dir / d).mkdir(exist_ok=True)
    (project_dir / "src").mkdir(exist_ok=True)


def clean_file(path: Path) -> list[str]:
    changes: list[str] = []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return changes

    original = text
    text = text.replace("\r\n", "\n")
    text = "\n".join(line.rstrip() for line in text.splitlines())
    text = text.strip() + "\n"

    if text != original:
        path.write_text(text, encoding="utf-8")
        changes.append(f"  Normalised: {path.relative_to(path.parent.parent)}")
    return changes


def clean_project(project_dir: Path) -> list[str]:
    changes: list[str] = []
    for path in sorted(project_dir.rglob("*")):
        if path.is_dir() or any(p.startswith(".") for p in path.parts):
            continue
        if path.suffix in (".py", ".md", ".json", ".txt", ".yaml", ".yml", ".toml"):
            changes.extend(clean_file(path))
    return changes


def inventory(project_dir: Path) -> dict:
    files: list[dict] = []
    for path in sorted(project_dir.rglob("*")):
        if path.is_dir() or any(p.startswith(".") for p in path.parts):
            continue
        files.append({
            "path": str(path.relative_to(project_dir)),
            "size": path.stat().st_size,
        })
    return {"root": str(project_dir), "file_count": len(files), "files": files}


def main() -> None:
    parser = argparse.ArgumentParser(description="Pull a GitHub repo and clean it.")
    parser.add_argument("url", help="GitHub repository URL")
    parser.add_argument("--target", "-t", default=None, help="Target directory")
    parser.add_argument("--archive", "-a", action="store_true", default=True,
                        help="Archive originals to v1/history/")
    args = parser.parse_args()

    repo_name = args.url.rstrip("/").split("/")[-1].replace(".git", "")
    target = Path(args.target or repo_name)

    clone_repo(args.url, target)
    inventory_before = inventory(target)

    if args.archive:
        make_archive(target)

    create_structure(target)
    changes = clean_project(target)

    inventory_after = inventory(target)

    log.info("Cleaning complete — %s files processed", len(changes))
    log.info("Files before: %d | Files after: %d",
             inventory_before["file_count"], inventory_after["file_count"])

    report = {
        "repo": args.url,
        "target": str(target),
        "files_before": inventory_before["file_count"],
        "files_after": inventory_after["file_count"],
        "changes": changes,
    }
    report_path = target / "superclean-report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    log.info("Report written to %s", report_path)


if __name__ == "__main__":
    main()
