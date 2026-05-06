#!/usr/bin/env python3

import argparse
import sys
from pathlib import Path


def find_files(input_dir: Path) -> list[Path]:
    files = []

    for path in input_dir.rglob("*"):
        if path.is_file():
            files.append(path)

    return sorted(files)


def relative_paths(input_dir: Path) -> list[str]:
    return [
        path.relative_to(input_dir).as_posix()
        for path in find_files(input_dir)
    ]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create a manifest for a directory."
    )
    parser.add_argument(
        "--input-dir",
        required=True,
        help="Directory to scan."
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Output manifest file."
    )

    args = parser.parse_args()

    input_dir = Path(args.input_dir)

    if not input_dir.is_dir():
        print(f"ERROR: input path is not a directory: {input_dir}", file=sys.stderr)
        return 2

    paths = relative_paths(input_dir)

    output_path = Path(args.output)
    with output_path.open("w", encoding="utf-8") as f:
        for rel_path in paths:
            f.write(f"{rel_path}\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())