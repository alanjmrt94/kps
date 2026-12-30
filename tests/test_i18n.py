"""Tests de idioma de la interfaz."""

from __future__ import annotations

from utils import i18n


def test_catalogs_same_keys() -> None:
    """Los catálogos ES y EN tienen las mismas claves."""
    assert set(i18n._ES) == set(i18n._EN)  # pylint: disable=protected-access


def test_normalize_and_override(monkeypatch) -> None:
    """auto|es|en y alias se normalizan."""
    monkeypatch.delenv("KPS_LANG", raising=False)
    monkeypatch.delenv("UI_LANG", raising=False)
    assert i18n.normalize_pref("ES") == "es"
    assert i18n.normalize_pref("en-US") == "en"
    assert i18n.normalize_pref("auto") == "auto"
    i18n.set_language("en")
    assert i18n.current_language() == "en"
    assert i18n.t("cli.lang").startswith("Interface language")
    i18n.set_language("es")
    assert i18n.t("cli.lang").startswith("Idioma de la interfaz")


def test_auto_honors_ui_lang_env(monkeypatch) -> None:
    """auto + UI_LANG=es usa español aunque el locale no lo sea."""
    monkeypatch.delenv("KPS_LANG", raising=False)
    monkeypatch.setenv("UI_LANG", "es")
    monkeypatch.setenv("LC_ALL", "en_US.UTF-8")
    i18n.set_language("auto")
    assert i18n.current_language() == "es"


def test_detect_os_language(monkeypatch) -> None:
    """El locale del sistema elige es o, si no, inglés."""
    monkeypatch.setenv("LANGUAGE", "")
    monkeypatch.setenv("LC_ALL", "es_AR.UTF-8")
    monkeypatch.setenv("LC_MESSAGES", "")
    monkeypatch.setenv("LANG", "en_US.UTF-8")
    assert i18n.detect_os_language() == "es"
    monkeypatch.setenv("LC_ALL", "C")
    monkeypatch.setenv("LANG", "fr_FR.UTF-8")
    monkeypatch.setattr(i18n.Path, "is_file", lambda self: False)
    assert i18n.detect_os_language() == "en"
    i18n.set_language("auto")
    assert i18n.current_language() == "en"
