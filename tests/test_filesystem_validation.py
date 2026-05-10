import os

import pytest

from dir_manifest import manifest_entries


def test_symlink_to_file_inside_input_directory_is_allowed(tmp_path):
    target = tmp_path / "target.txt"
    target.write_text("hello\n", encoding="utf-8")

    link = tmp_path / "link.txt"
    link.symlink_to(target)

    entries = dict(manifest_entries(tmp_path))

    assert "target.txt" in entries
    assert "link.txt" in entries
    assert entries["target.txt"] == entries["link.txt"]


def test_symlink_to_file_outside_input_directory_is_rejected(tmp_path):
    input_dir = tmp_path / "input"
    input_dir.mkdir()

    outside_file = tmp_path / "outside.txt"
    outside_file.write_text("secret\n", encoding="utf-8")

    link = input_dir / "bad-link.txt"
    link.symlink_to(outside_file)

    with pytest.raises(RuntimeError, match="Symlink points outside input directory"):
        manifest_entries(input_dir)


def test_broken_symlink_is_rejected(tmp_path):
    link = tmp_path / "broken-link.txt"
    link.symlink_to(tmp_path / "does-not-exist.txt")

    with pytest.raises(RuntimeError):
        manifest_entries(tmp_path)


def test_fifo_is_rejected(tmp_path):
    fifo_path = tmp_path / "myfifo"
    os.mkfifo(fifo_path)

    with pytest.raises(RuntimeError, match="Unsupported file type: myfifo"):
        manifest_entries(tmp_path)


def test_symlink_to_directory_inside_input_directory_is_rejected(tmp_path):
    target_dir = tmp_path / "target_dir"
    target_dir.mkdir()

    link = tmp_path / "link-to-dir"
    link.symlink_to(target_dir)

    with pytest.raises(RuntimeError, match="Symlink does not point to a regular file"):
        manifest_entries(tmp_path)


def test_path_with_double_quote_is_rejected(tmp_path):
    bad_file = tmp_path / 'bad"name.txt'
    bad_file.write_text("hello\n", encoding="utf-8")

    with pytest.raises(RuntimeError, match="Unsupported character in path"):
        manifest_entries(tmp_path)
