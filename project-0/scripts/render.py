#!/usr/bin/env python3
"""
Project 0 — Template Renderer

Reads .j2 template files from a source directory, substitutes variables,
and writes the results to a target directory.

Usage:
    python scripts/render.py ./templates ./my-project \
        --var project_name=my-project \
        --var author=anon \
        --var language=python \
        --var license=MIT

    python scripts/render.py ./templates ./my-project --interactive

When Jinja2 is installed, full template syntax (if/for blocks, filters) is supported.
Without it, only simple {{placeholder}} substitution works.
"""

import argparse
import os
import re
import sys
from pathlib import Path

try:
    import jinja2
    HAS_JINJA = True
except ImportError:
    HAS_JINJA = False

SIMPLE_VAR_RE = re.compile(r'\{\{(\s*\w+\s*)\}\}')


def collect_defaults(template_dir: Path) -> dict:
    """Scrape {{placeholder}} names from template files to suggest defaults."""
    vars_found: set = {"project_name", "author", "language", "license"}
    if not template_dir.is_dir():
        return {v: "" for v in sorted(vars_found)}
    for path in template_dir.rglob("*.j2"):
        try:
            text = path.read_text(encoding="utf-8")
        except Exception:
            continue
        for m in SIMPLE_VAR_RE.finditer(text):
            name = m.group(1).strip()
            if name not in ("project_name", "author", "language", "license"):
                vars_found.add(name)
    return {v: "" for v in sorted(vars_found)}


def gather_vars(defaults: dict, cli_vars: dict, interactive: bool) -> dict:
    """Merge variables from CLI args and/or interactive prompts."""
    result = dict(defaults)
    result.update(cli_vars)
    if interactive:
        print("Enter template variables (press Enter to skip):")
        for key in sorted(result.keys()):
            current = result[key] or ""
            prompt = f"  {key} [{current}]: " if current else f"  {key}: "
            val = input(prompt).strip()
            if val:
                result[key] = val
    return result


def render_simple(template_text: str, vars_dict: dict) -> str:
    """Simple regex-based {{placeholder}} substitution (no control flow)."""
    def repl(m: re.Match) -> str:
        name = m.group(1).strip()
        return str(vars_dict.get(name, m.group(0)))
    return SIMPLE_VAR_RE.sub(repl, template_text)


def render_template(template_text: str, vars_dict: dict) -> str:
    """Render a template string with available engine."""
    if HAS_JINJA:
        env = jinja2.Environment(
            undefined=jinja2.DebugUndefined,
            variable_start_string="{{",
            variable_end_string="}}",
        )
        tpl = env.from_string(template_text)
        return tpl.render(**vars_dict)
    return render_simple(template_text, vars_dict)


def render_tree(
    template_dir: Path,
    target_dir: Path,
    vars_dict: dict,
    dry_run: bool = False,
) -> None:
    """Walk template_dir, render .j2 files, write to target_dir."""
    if not template_dir.is_dir():
        print(f"Error: template directory not found: {template_dir}", file=sys.stderr)
        sys.exit(1)

    target_dir.mkdir(parents=True, exist_ok=True)
    rendered_count = 0
    copied_count = 0

    for src_path in template_dir.rglob("*"):
        rel_path = src_path.relative_to(template_dir)

        if src_path.is_dir():
            (target_dir / rel_path).mkdir(parents=True, exist_ok=True)
            continue

        if src_path.suffix == ".j2":
            text = src_path.read_text(encoding="utf-8")
            output = render_template(text, vars_dict)

            out_name = src_path.stem  # strip .j2
            if out_name.startswith("."):
                # .gitignore.j2 -> .gitignore (preserve leading dot)
                out_path = target_dir / rel_path.parent / out_name
            else:
                out_path = target_dir / rel_path.with_suffix("")

            if dry_run:
                print(f"  [DRY] {rel_path} -> {out_path.relative_to(target_dir)}")
                continue

            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(output, encoding="utf-8")
            rendered_count += 1
        else:
            if dry_run:
                print(f"  [DRY] {rel_path} (copy)")
                continue
            dest = target_dir / rel_path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(src_path.read_bytes())
            copied_count += 1

    if not dry_run:
        print(
            f"Done: {rendered_count} template(s) rendered, "
            f"{copied_count} file(s) copied to {target_dir}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Project 0 — Template Renderer")
    parser.add_argument("template_dir", type=Path, help="Path to template directory")
    parser.add_argument("target_dir", type=Path, help="Path to output directory")
    parser.add_argument("--var", "-v", action="append", default=[],
                        help="Variable in key=value format (can repeat)")
    parser.add_argument("--interactive", "-i", action="store_true",
                        help="Prompt for variable values interactively")
    parser.add_argument("--dry-run", "-n", action="store_true",
                        help="Print what would be done without writing")
    parser.add_argument("--engine", choices=["auto", "jinja2", "simple"],
                        default="auto", help="Template engine to use")

    args = parser.parse_args()

    if args.engine == "jinja2" and not HAS_JINJA:
        print("Error: jinja2 engine selected but not installed.", file=sys.stderr)
        print("Install: pip install jinja2", file=sys.stderr)
        sys.exit(1)

    cli_vars: dict = {}
    for kv in args.var:
        if "=" not in kv:
            print(f"Warning: --var '{kv}' missing '=', skipping", file=sys.stderr)
            continue
        key, _, val = kv.partition("=")
        cli_vars[key.strip()] = val.strip()

    defaults = collect_defaults(args.template_dir)
    vars_dict = gather_vars(defaults, cli_vars, args.interactive)

    if not HAS_JINJA and args.engine != "simple":
        print("Note: jinja2 not found; using simple {{placeholder}} substitution.")
        print("      Install with: pip install jinja2")
        print()

    render_tree(args.template_dir, args.target_dir, vars_dict, args.dry_run)


if __name__ == "__main__":
    main()
