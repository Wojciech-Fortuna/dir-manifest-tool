import hashlib

from dir_manifest import (
    check_manifest,
    format_manifest_path,
    manifest_entries,
    read_manifest,
    sha256_file,
)


def test_sha256_file(tmp_path):
    file_path = tmp_path / "data.txt"
    file_path.write_text("hello\n", encoding="utf-8")

    expected = hashlib.sha256(b"hello\n").hexdigest()

    assert sha256_file(file_path) == expected


def test_format_manifest_path_without_spaces():
    assert format_manifest_path("subdir/data.txt") == "subdir/data.txt"


def test_format_manifest_path_with_spaces():
    assert format_manifest_path("pictures/pic 1.png") == '"pictures/pic 1.png"'


def test_manifest_entries_include_relative_paths_and_checksums(tmp_path):
    (tmp_path / "subdir").mkdir()
    (tmp_path / "data.txt").write_text("hello\n", encoding="utf-8")
    (tmp_path / "subdir" / "other.txt").write_text("world\n", encoding="utf-8")

    entries = dict(manifest_entries(tmp_path))

    assert set(entries) == {"data.txt", "subdir/other.txt"}
    assert entries["data.txt"] == hashlib.sha256(b"hello\n").hexdigest()
    assert entries["subdir/other.txt"] == hashlib.sha256(b"world\n").hexdigest()


def test_read_manifest_supports_quoted_paths(tmp_path):
    manifest = tmp_path.parent / "manifest.txt"
    manifest.write_text(
        '"pictures/pic 1.png" abc123\n'
        "data.txt def456\n",
        encoding="utf-8",
    )

    assert read_manifest(manifest) == {
        "pictures/pic 1.png": "abc123",
        "data.txt": "def456",
    }


def test_check_manifest_returns_zero_when_directory_matches(tmp_path, capsys):
    data_file = tmp_path / "data.txt"
    data_file.write_text("hello\n", encoding="utf-8")

    checksum = hashlib.sha256(b"hello\n").hexdigest()

    manifest = tmp_path.parent / "manifest.txt"
    manifest.write_text(f"data.txt {checksum}\n", encoding="utf-8")

    result = check_manifest(tmp_path, manifest)

    captured = capsys.readouterr()

    assert result == 0
    assert captured.out.strip() == "OK"
    assert captured.err == ""


def test_check_manifest_reports_changed_file(tmp_path, capsys):
    data_file = tmp_path / "data.txt"
    data_file.write_text("changed\n", encoding="utf-8")

    old_checksum = hashlib.sha256(b"original\n").hexdigest()

    manifest = tmp_path.parent / "manifest.txt"
    manifest.write_text(f"data.txt {old_checksum}\n", encoding="utf-8")

    result = check_manifest(tmp_path, manifest)

    captured = capsys.readouterr()

    assert result == 1
    assert "CHANGED: data.txt" in captured.err


def test_check_manifest_reports_missing_file(tmp_path, capsys):
    manifest = tmp_path.parent / "manifest.txt"
    manifest.write_text("missing.txt abc123\n", encoding="utf-8")

    result = check_manifest(tmp_path, manifest)

    captured = capsys.readouterr()

    assert result == 1
    assert "MISSING: missing.txt" in captured.err


def test_check_manifest_reports_extra_file(tmp_path, capsys):
    (tmp_path / "extra.txt").write_text("extra\n", encoding="utf-8")

    manifest = tmp_path.parent / "manifest.txt"
    manifest.write_text("", encoding="utf-8")

    result = check_manifest(tmp_path, manifest)

    captured = capsys.readouterr()

    assert result == 1
    assert "EXTRA: extra.txt" in captured.err
