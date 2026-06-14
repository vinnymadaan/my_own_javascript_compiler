#!/usr/bin/env python3
import argparse
import subprocess
import sys
from pathlib import Path

def read_code_from_source(args):
    if args.code is not None:
        return args.code
    if args.file is not None:
        path = Path(args.file)
        if not path.exists():
            sys.stderr.write(f"Error: file not found: {path}\n")
            sys.exit(1)
        return path.read_text()
    return sys.stdin.read()

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Execute JavaScript code using Node.js and print the exact output to stdout."
    )
    parser.add_argument(
        "-f",
        "--file",
        help="Path to a JavaScript source file to execute.",
        metavar="FILE",
    )
    parser.add_argument(
        "-c",
        "--code",
        help="JavaScript code string to execute.",
        metavar="CODE",
    )
    args = parser.parse_args()

    code = read_code_from_source(args)
    if code is None:
        sys.stderr.write("Error: no JavaScript code provided. Use --file, --code, or pipe code to stdin.\n")
        return 1

    process = subprocess.run(
        ["node", "-"],
        input=code.encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    if process.stdout:
        sys.stdout.buffer.write(process.stdout)

    if process.returncode != 0:
        if process.stderr:
            sys.stderr.buffer.write(process.stderr)
        return process.returncode

    return 0

if __name__ == "__main__":
    raise SystemExit(main())
