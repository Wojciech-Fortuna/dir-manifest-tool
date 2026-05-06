#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="dir-manifest-tool"

if command -v docker >/dev/null 2>&1; then
    ENGINE="docker"
elif command -v podman >/dev/null 2>&1; then
    ENGINE="podman"
else
    echo "ERROR: neither docker nor podman is installed" >&2
    exit 1
fi

INPUT_DIR=""
OUTPUT=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --input_dir|--input-dir)
            INPUT_DIR="$2"
            shift 2
            ;;
        --output)
            OUTPUT="$2"
            shift 2
            ;;
        *)
            echo "ERROR: unknown argument: $1" >&2
            exit 2
            ;;
    esac
done

if [[ -z "$INPUT_DIR" ]]; then
    echo "ERROR: --input_dir is required" >&2
    exit 2
fi

if [[ -z "$OUTPUT" ]]; then
    echo "ERROR: --output is required" >&2
    exit 2
fi

INPUT_DIR_ABS="$(realpath "$INPUT_DIR")"
OUTPUT_ABS="$(realpath -m "$OUTPUT")"
OUTPUT_DIR="$(dirname "$OUTPUT_ABS")"
OUTPUT_FILE="$(basename "$OUTPUT_ABS")"

mkdir -p "$OUTPUT_DIR"

"$ENGINE" build -t "$IMAGE_NAME" -f Containerfile .

"$ENGINE" run --rm \
    -v "$INPUT_DIR_ABS:/input:ro" \
    -v "$OUTPUT_DIR:/output:rw" \
    "$IMAGE_NAME" \
    --input-dir /input \
    --output "/output/$OUTPUT_FILE"