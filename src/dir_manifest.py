#!/usr/bin/env python3

import argparse
import hashlib
import shlex
import stat
import sys
from pathlib import Path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def validate_manifest_path(relative_path: str) -> None:
    forbidden = ['"', '\n', '\r']

    for char in forbidden:
        if char in relative_path:
            raise RuntimeError(
                f"Unsupported character in path: {relative_path}"
            )


def format_manifest_path(relative_path: str) -> str:
    path_components = relative_path.split("/")

    if any(" " in component for component in path_components):
        return f'"{relative_path}"'

    return relative_path


def read_manifest(manifest_path: Path) -> dict[str, str]:
    entries = {}

    with manifest_path.open("r", encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue

            parts = shlex.split(line.strip())

            if len(parts) != 2:
                raise RuntimeError(f"Invalid manifest line: {line.rstrip()}")

            relative_path, checksum = parts
            entries[relative_path] = checksum

    return entries


def is_inside_directory(path: Path, directory: Path) -> bool:
    try:
        path.resolve(strict=True).relative_to(directory.resolve(strict=True))
        return True
    except ValueError:
        return False


def would_be_inside_directory(path: Path, directory: Path) -> bool:
    try:
        path.resolve().relative_to(directory.resolve())
        return True
    except ValueError:
        return False


def validate_supported_file_types(input_dir: Path) -> None:
    for path in input_dir.rglob("*"):
        mode = path.lstat().st_mode

        if stat.S_ISREG(mode):
            continue

        if stat.S_ISDIR(mode):
            continue

        if stat.S_ISLNK(mode):
            continue

        relative_path = path.relative_to(input_dir).as_posix()
        raise RuntimeError(f"Unsupported file type: {relative_path}")


def find_files(input_dir: Path) -> list[Path]:
    files = []

    for path in input_dir.rglob("*"):
        if path.is_symlink():
            try:
                path.resolve(strict=True)
            except FileNotFoundError:
                relative_path = path.relative_to(input_dir).as_posix()
                raise RuntimeError(f"Broken symlink: {relative_path}")

            files.append(path)
            continue

        if path.is_file():
            files.append(path)

    return sorted(files)


def manifest_entries(input_dir: Path) -> list[tuple[str, str]]:
    entries = []
    root = input_dir.resolve(strict=True)

    validate_supported_file_types(root)

    for path in find_files(root):
        relative_path = path.relative_to(root).as_posix()
        validate_manifest_path(relative_path)

        if path.is_symlink():
            target = path.resolve(strict=True)

            if not is_inside_directory(target, root):
                raise RuntimeError(f"Symlink points outside input directory: {relative_path}")

            if not target.is_file():
                raise RuntimeError(f"Symlink does not point to a regular file: {relative_path}")

            checksum = sha256_file(target)
        else:
            checksum = sha256_file(path)

        entries.append((relative_path, checksum))

    return entries


def check_manifest(input_dir: Path, manifest_path: Path) -> int:
    expected_entries = read_manifest(manifest_path)
    actual_entries = dict(manifest_entries(input_dir))

    success = True

    for relative_path, expected_checksum in expected_entries.items():
        if relative_path not in actual_entries:
            print(f"MISSING: {relative_path}", file=sys.stderr)
            success = False
        elif actual_entries[relative_path] != expected_checksum:
            print(f"CHANGED: {relative_path}", file=sys.stderr)
            success = False

    for relative_path in actual_entries:
        if relative_path not in expected_entries:
            print(f"EXTRA: {relative_path}", file=sys.stderr)
            success = False

    if success:
        print("OK")

    return 0 if success else 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create a manifest for a directory."
    )
    parser.add_argument(
        "--input-dir",
        "--input_dir",
        dest="input_dir",
        required=True,
        help="Directory to scan.",
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", help="Output manifest file.")
    mode.add_argument("--check", help="Existing manifest file to verify against.")

    args = parser.parse_args()

    input_dir = Path(args.input_dir)

    if not input_dir.is_dir():
        print(f"ERROR: input path is not a directory: {input_dir}", file=sys.stderr)
        return 2

    try:
        if args.output:
            output_path = Path(args.output)

            if would_be_inside_directory(output_path, input_dir):
                print("ERROR: output manifest cannot be inside input directory", file=sys.stderr)
                return 2

            entries = manifest_entries(input_dir)

            with output_path.open("w", encoding="utf-8") as file:
                for relative_path, checksum in entries:
                    file.write(f"{format_manifest_path(relative_path)} {checksum}\n")

            print("Manifest successfully written")

            return 0

        return check_manifest(input_dir, Path(args.check))

    except RuntimeError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
