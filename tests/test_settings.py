import json

from windowtime.settings import (
    DEFAULT_FONT_SIZE,
    MAX_FONT_SIZE,
    MIN_FONT_SIZE,
    Settings,
    _config_root,
    clamp_font_size,
    config_path,
    load_settings,
    save_settings,
)


def test_defaults_when_file_is_missing(tmp_path) -> None:
    assert load_settings(tmp_path / "missing.json") == Settings()


def test_save_and_load_roundtrip(tmp_path) -> None:
    path = tmp_path / "nested" / "config.json"
    original = Settings(always_on_top=True, use_24h=False, font_size=96)

    save_settings(original, path)

    assert load_settings(path) == original
    assert json.loads(path.read_text(encoding="utf-8")) == {
        "always_on_top": True,
        "font_size": 96,
        "use_24h": False,
    }


def test_corrupt_and_non_object_files_fall_back_to_defaults(tmp_path) -> None:
    corrupt = tmp_path / "corrupt.json"
    corrupt.write_text("{not json", encoding="utf-8")
    assert load_settings(corrupt) == Settings()

    array = tmp_path / "array.json"
    array.write_text('["not", "an", "object"]', encoding="utf-8")
    assert load_settings(array) == Settings()


def test_invalid_values_fall_back_or_are_clamped(tmp_path) -> None:
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps(
            {
                "always_on_top": "yes",
                "use_24h": 0,
                "font_size": 9999,
            }
        ),
        encoding="utf-8",
    )

    loaded = load_settings(path)

    assert loaded.always_on_top is False
    assert loaded.use_24h is True
    assert loaded.font_size == MAX_FONT_SIZE


def test_bool_font_size_is_rejected(tmp_path) -> None:
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"font_size": True}), encoding="utf-8")

    assert load_settings(path).font_size == DEFAULT_FONT_SIZE


def test_font_size_is_clamped_on_construction() -> None:
    assert clamp_font_size(1) == MIN_FONT_SIZE
    assert clamp_font_size(10_000) == MAX_FONT_SIZE
    assert Settings(font_size=1).font_size == MIN_FONT_SIZE
    assert Settings(font_size=10_000).font_size == MAX_FONT_SIZE


def test_save_ignores_unwritable_destination(tmp_path) -> None:
    # A directory cannot be overwritten with a file; saving must not raise.
    path = tmp_path / "directory"
    path.mkdir()

    save_settings(Settings(), path)


def test_linux_config_root_uses_xdg_config_home(monkeypatch) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", "/custom/config")

    assert _config_root("linux").as_posix() == "/custom/config"


def test_macos_config_root_uses_application_support(monkeypatch) -> None:
    monkeypatch.setenv("HOME", "/home/tester")

    root = _config_root("darwin")

    assert root.as_posix().endswith("/Library/Application Support")


def test_windows_config_root_uses_appdata(monkeypatch) -> None:
    monkeypatch.setenv("APPDATA", "C:/Users/tester/AppData/Roaming")

    assert _config_root("win32").as_posix() == "C:/Users/tester/AppData/Roaming"


def test_config_path_uses_app_name_and_filename(monkeypatch) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", "/tmp/xdg-config")
    monkeypatch.setenv("APPDATA", "/tmp/appdata")
    monkeypatch.setenv("HOME", "/tmp/home")
    monkeypatch.setenv("USERPROFILE", "/tmp/home")

    path = config_path()

    assert path.name == "config.json"
    assert path.parent.name == "WindowTime"
