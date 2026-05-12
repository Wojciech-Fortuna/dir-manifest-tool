# Directory Manifest Tool

Python tool for generating and verifying directory manifest files inside a containerized environment.

The tool supports both:
- manifest generation,
- manifest verification against an existing manifest file.

## Requirements

- Docker or Podman
- Linux host system

## Build

Build the container image manually using Docker:

```bash
docker build -t dir-manifest-tool -f Containerfile .
```

Or using Podman:

```bash
podman build -t dir-manifest-tool -f Containerfile .
```

The container image uses fully qualified image references to ensure compatibility with both Docker and Podman.

The wrapper script automatically builds the container image before execution.

## Usage

Generate manifest:

```bash
./dir_manifest.sh --input_dir sample --output manifest.txt
```

Verify directory against existing manifest:

```bash
./dir_manifest.sh --input_dir sample --check manifest.txt
```

Both `--input_dir` and `--input-dir` are accepted for the input directory option.

## Manifest Format

Each line contains:

```text
relative/path sha256checksum
```

If any path component contains spaces, the path is wrapped in double quotes:

```text
"pictures/pic 1.png" <sha256>
```

## Design Decisions

### Relative paths

Manifest entries use paths relative to the input directory.

### Deterministic ordering

Manifest entries are sorted alphabetically to ensure deterministic output.

### Symlink handling

Symlinks are allowed only if they resolve inside the input directory.

For symlinks pointing to files:
- the manifest contains the symlink path,
- but the checksum is calculated from the target file content.

Broken symlinks are rejected.

### Unsupported file types

The tool exits with an error when encountering unsupported file types such as:
- FIFOs,
- sockets,
- block devices,
- character devices.

### Manifest path limitations

To keep the manifest format deterministic and easy to parse,
paths containing double quotes (`"`), carriage returns, or newline
characters are rejected.

### Output manifest location

When generating a manifest, the output manifest file cannot be placed
inside the input directory.

This prevents the generated manifest from becoming part of its own
directory scan and affecting deterministic output.

### Container runtime

The wrapper script automatically detects Docker or Podman.

If both runtimes are installed, Docker is preferred by default.

A specific runtime can be selected explicitly:

```bash
CONTAINER_ENGINE=podman ./dir_manifest.sh ...
```

The input directory is mounted read-only inside the container.

### Python 3.13 runtime

AlmaLinux 9 repositories do not currently provide python3.13 packages directly.

To satisfy both requirements:
- AlmaLinux 9 base image,
- Python 3.13 runtime,

Python 3.13 is compiled from source in a multi-stage container build.

## Testing

### Automated tests

Run the automated test suite using:

```bash
pytest -v
```

### Manual testing

The following scenarios were manually verified:

- recursive directory traversal,
- SHA256 checksum generation,
- paths with spaces,
- filenames containing unsupported manifest characters,
- symlinks inside input directory,
- symlinks outside input directory,
- broken symlinks,
- unsupported file types,
- output manifest outside input directory validation,
- manifest verification mode,
- missing files,
- changed files,
- extra files,
- Docker-based wrapper execution,
- Podman-based wrapper execution.
