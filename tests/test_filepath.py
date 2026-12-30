import importlib
from typing_test import filepath


def test_filepath_dir(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    importlib.reload(filepath)
    expected = tmp_path / "typing_test" / "database.db"
    assert filepath.DB_PATH == expected


def test_xdg_data_home_isnt_set(monkeypatch, tmp_path):
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    importlib.reload(filepath)
    expected = tmp_path / ".local" / "share" / "typing_test" / "database.db"
    assert filepath.DB_PATH == expected
