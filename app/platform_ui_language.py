"""Infer default UI language (ru/en) for first-run onboarding and config seed."""

from __future__ import annotations

import locale
import sys
from typing import Final

# Region: Russia, Belarus, Ukraine → Russian UI if locale did not already decide.
_CIS_ISO2: Final[frozenset[str]] = frozenset({"RU", "BY", "UA"})
# Locale primary language: Russian, Belarusian, Ukrainian → onboarding / defaults in Russian.
_EAST_SLAVIC_PRIMARY: Final[frozenset[str]] = frozenset({"ru", "be", "uk"})


def infer_default_ui_language() -> str:
    """
    Prefer **system UI language** (ru / be / uk → Russian), else **region** RU/BY/UA, else English.
    """
    primary = _locale_primary_language()
    if primary and primary in _EAST_SLAVIC_PRIMARY:
        return "ru"
    iso = _detect_region_iso2()
    if iso in _CIS_ISO2:
        return "ru"
    return "en"


def _locale_primary_language() -> str | None:
    """ISO 639-1 primary subtag from the user default locale (e.g. ``uk`` from ``uk_UA``)."""
    try:
        loc = locale.getdefaultlocale()[0]
    except Exception:
        loc = None
    if not loc:
        return None
    s = str(loc).replace("-", "_")
    if "_" in s:
        tag = s.split("_")[0].strip().lower()
    else:
        tag = s.strip().lower()
    return tag if len(tag) == 2 else None


def _detect_region_iso2() -> str | None:
    if sys.platform == "win32":
        iso = _windows_nation_iso2()
        if iso:
            return iso
    return _locale_territory_iso2()


def _windows_nation_iso2() -> str | None:
    """Windows user geographic region as ISO-3166 alpha-2 (e.g. RU, DE)."""
    import ctypes

    GEOCLASS_NATION = 16
    GEO_ISO2 = 4
    try:
        kid = int(ctypes.windll.kernel32.GetUserGeoID(GEOCLASS_NATION))
    except Exception:
        return None
    if not kid:
        return None
    buf = ctypes.create_unicode_buffer(8)
    rc = int(
        ctypes.windll.kernel32.GetGeoInfoW(
            ctypes.c_uint(kid),
            ctypes.c_uint(GEO_ISO2),
            buf,
            ctypes.sizeof(buf) // 2,
            0,
        )
    )
    if rc == 0:
        return None
    s = buf.value.strip().upper()
    return s if len(s) == 2 else None


def _locale_territory_iso2() -> str | None:
    """Fallback: territory from default locale (e.g. ``en_US`` → US)."""
    try:
        loc = locale.getdefaultlocale()[0]
    except Exception:
        loc = None
    if not loc or "_" not in str(loc):
        return None
    tag = str(loc).split("_")[-1].strip().upper()
    return tag if len(tag) == 2 else None


def apply_os_default_language_if_needed(db: "Database") -> None:
    """
    Once per database, set ``config.language`` from OS region before onboarding.

    Skips if ``os_language_seeded`` is already True (user finished a partial flow).
    """
    from app.storage.config import infer_provider_and_model_if_needed
    from app.storage.models import Config

    cfg = db.get_config()
    if getattr(cfg, "os_language_seeded", False):
        return
    lang = infer_default_ui_language()
    merged = Config(
        api_key=cfg.api_key,
        provider=cfg.provider,
        model=cfg.model,
        theme=cfg.theme,
        language=lang,
        use_web_main=cfg.use_web_main,
        os_language_seeded=True,
    )
    merged = infer_provider_and_model_if_needed(merged)
    merged.os_language_seeded = True
    db.save_config(merged)
    prof = db.get_profile_always()
    prof.language = merged.language or lang
    db.save_profile(prof)
