#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="dir-manifest-tool"
ENGINE=""

if [[ "${CONTAINER_ENGINE:-}" == "docker" || "${CONTAINER_ENGINE:-}" == "podman" ]]; then
    if command -v "$CONTAINER_ENGINE" >/dev/null 2>&1; then
        ENGINE="$CONTAINER_ENGINE"
    else
        echo "ERROR: requested container engine '$CONTAINER_ENGINE' is not installed" >&2
        exit 1
    fi
elif command -v docker >/dev/null 2>&1; then
    ENGINE="docker"
elif command -v podman >/dev/null 2>&1; then
    ENGINE="podman"
else
    echo "ERROR: neither docker nor podman is installed" >&2
    exit 1
fi

INPUT_DIR=""
OUTPUT=""
CHECK=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --input_dir|--input-dir)
            if [[ $# -lt 2 ]]; then
                echo "ERROR: $1 requires a value" >&2
                exit 2
            fi
            INPUT_DIR="$2"
            shift 2
            ;;
        --output)
            if [[ $# -lt 2 ]]; then
                echo "ERROR: $1 requires a value" >&2
                exit 2
            fi
            OUTPUT="$2"
            shift 2
            ;;
        --check)
            if [[ $# -lt 2 ]]; then
                echo "ERROR: $1 requires a value" >&2
                exit 2
            fi
            CHECK="$2"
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

if [[ -n "$OUTPUT" && -n "$CHECK" ]]; then
    echo "ERROR: use either --output or --check, not both" >&2
    exit 2
fi

if [[ -z "$OUTPUT" && -z "$CHECK" ]]; then
    echo "ERROR: either --output or --check is required" >&2
    exit 2
fi

if [[ ! -d "$INPUT_DIR" ]]; then
    echo "ERROR: input directory does not exist: $INPUT_DIR" >&2
    exit 2
fi

INPUT_DIR_ABS="$(realpath "$INPUT_DIR")"

"$ENGINE" build -t "$IMAGE_NAME" -f Containerfile .

if [[ -n "$OUTPUT" ]]; then
    OUTPUT_ABS="$(realpath -m "$OUTPUT")"
    OUTPUT_DIR="$(dirname "$OUTPUT_ABS")"
    OUTPUT_FILE="$(basename "$OUTPUT_ABS")"

    if [[ "$OUTPUT_ABS" == "$INPUT_DIR_ABS"/* ]]; then
        echo "ERROR: output manifest cannot be inside input directory" >&2
        exit 2
    fi

    mkdir -p "$OUTPUT_DIR"

    "$ENGINE" run --rm \
        -v "$INPUT_DIR_ABS:/input:ro" \
        -v "$OUTPUT_DIR:/output:rw" \
        "$IMAGE_NAME" \
        --input-dir /input \
        --output "/output/$OUTPUT_FILE"
else
    if [[ ! -f "$CHECK" ]]; then
        echo "ERROR: manifest file does not exist: $CHECK" >&2
        exit 2
    fi
    CHECK_ABS="$(realpath "$CHECK")"

    "$ENGINE" run --rm \
        -v "$INPUT_DIR_ABS:/input:ro" \
        -v "$CHECK_ABS:/manifest:ro" \
        "$IMAGE_NAME" \
        --input-dir /input \
        --check /manifest
fi
