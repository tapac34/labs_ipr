import errno
from pathlib import Path

import pytest
import main


def test_read_count_missing_file(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "DATA_FILE", tmp_path / "counter.txt")
    assert main.read_count() == 0


def test_read_count_existing_file(monkeypatch, tmp_path):
    path = tmp_path / "counter.txt"
    path.write_text("7\n", encoding="utf-8")
    monkeypatch.setattr(main, "DATA_FILE", path)
    assert main.read_count() == 7


def test_save_count_creates_file(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "DATA_FILE", tmp_path / "counter.txt")
    main.save_count(42)
    assert (tmp_path / "counter.txt").read_text(encoding="utf-8").strip() == "42"


def test_increment(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "DATA_FILE", tmp_path / "counter.txt")
    main.save_count(main.read_count() + 1)
    assert main.read_count() == 1
    main.save_count(main.read_count() + 1)
    assert main.read_count() == 2


def test_save_count_read_only(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "DATA_FILE", tmp_path / "counter.txt")

    def fail(*args, **kwargs):
        raise OSError(errno.EROFS, "Read-only file system")

    monkeypatch.setattr(Path, "write_text", fail)
    with pytest.raises(OSError) as exc:
        main.save_count(1)
    assert exc.value.errno == errno.EROFS


def test_counter_returns_500_on_write_error(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "DATA_FILE", tmp_path / "counter.txt")

    def fail(*args, **kwargs):
        raise OSError(errno.EROFS, "Read-only file system")

    monkeypatch.setattr(Path, "write_text", fail)
    client = main.app.test_client()
    response = client.get("/")
    assert response.status_code == 500
    data = response.get_json()
    assert data["count"] == 0
    assert "запрещена" in data["error"]
