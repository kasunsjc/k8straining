#!/usr/bin/env python3
"""Validate applicable files changed on a branch without deploying anything."""

import argparse
from pathlib import Path
import subprocess
import sys

def changed_files(root, base, head):
    result = subprocess.run(
        ["git", "diff", "--name-only", "-z", "--diff-filter=ACMR", f"{base}...{head}"],
        cwd=root,
        check=True,
        stdout=subprocess.PIPE,
    )
    return [Path(name) for name in result.stdout.decode("utf-8").split("\0") if name]


def run_check(command, root):
    try:
        return subprocess.run(command, cwd=root, check=False).returncode == 0
    except FileNotFoundError:
        print(f"Required tool not found: {command[0]}", file=sys.stderr)
        return False


def validate_file(root, path):
    full_path = root / path
    if not full_path.is_file():
        print(f"Changed file is missing: {path}", file=sys.stderr)
        return False

    success = True
    if path.suffix.lower() in (".yaml", ".yml"):
        print(f"Checking YAML syntax: {path}", flush=True)
        success = run_check(
            ["ruby", "-rpsych", "-e", "Psych.parse_stream(File.read(ARGV.fetch(0)))", "--", str(path)],
            root,
        )

    if path.parent == Path(".github/workflows") and path.suffix.lower() in (".yaml", ".yml"):
        print(f"Checking GitHub Actions workflow: {path}", flush=True)
        success = run_check(["actionlint", str(path)], root) and success
    elif path.suffix.lower() == ".bicep":
        print(f"Compiling Bicep: {path}", flush=True)
        success = run_check(["bicep", "build", str(path), "--stdout", "--no-restore"], root) and success
    elif path.suffix.lower() == ".sh":
        try:
            with full_path.open("rb") as source:
                has_shebang = source.read(2) == b"#!"
        except OSError as error:
            print(f"Cannot read {path}: {error}", file=sys.stderr)
            return False
        if has_shebang:
            print(f"Checking shell script: {path}", flush=True)
            success = run_check(["shellcheck", "-S", "warning", str(path)], root) and success
        else:
            print(f"Skipping command collection without shebang: {path}")
    return success


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="Base commit")
    parser.add_argument("head", help="Head commit")
    args = parser.parse_args()
    root = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
    try:
        files = changed_files(root, args.base, args.head)
    except subprocess.CalledProcessError as error:
        print(f"Could not determine changed files: {error}", file=sys.stderr)
        return 1
    failures = [path for path in files if not validate_file(root, path)]
    if failures:
        print(f"Validation failed for {len(failures)} file(s).", file=sys.stderr)
        return 1
    print(f"Validation passed for {len(files)} changed file(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
