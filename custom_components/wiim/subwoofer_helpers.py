"""Helpers for pywiim subwoofer status: legacy dict vs SubwooferStatus dataclass."""

from __future__ import annotations

from typing import Any


def subwoofer_enabled_from_status(status: Any) -> bool | None:
    """Return whether subwoofer output is enabled (None if unknown)."""
    if status is None:
        return None
    if isinstance(status, dict):
        return bool(status.get("status"))
    return getattr(status, "enabled", None)


def main_speaker_bass_from_status(status: Any) -> bool | None:
    """Return True when bass is sent to the main speakers (None if unknown).

    Device API uses inverted ``main_filter``: 1 = filter bass from mains,
    0 = send bass to mains. ``SubwooferStatus.main_filter_enabled`` follows
    that same inverted flag.
    """
    if status is None:
        return None
    if isinstance(status, dict):
        if "main_filter" not in status:
            return None
        return int(status.get("main_filter", 0)) == 0
    main_filter_enabled = getattr(status, "main_filter_enabled", None)
    if main_filter_enabled is None:
        return None
    return not bool(main_filter_enabled)


def subwoofer_is_plugged(status: Any) -> bool:
    """True only when the status says a subwoofer is connected.

    A missing status, a missing ``plugged`` field, or ``0`` is not connected.
    """
    if status is None:
        return False
    plugged = status.get("plugged") if isinstance(status, dict) else getattr(status, "plugged", None)
    return plugged in (True, 1)


def subwoofer_level_from_status(status: Any) -> float | None:
    """Return subwoofer level in dB, or None if unknown."""
    if status is None:
        return None
    if isinstance(status, dict):
        return float(status.get("level", 0))
    level = getattr(status, "level", None)
    if level is None:
        return None
    return float(level)


def subwoofer_status_for_diagnostics(status: Any) -> dict[str, Any]:
    """Build diagnostics dict from cached dict or SubwooferStatus."""
    if status is None:
        return {}
    if isinstance(status, dict):
        return {
            "connected": bool(status.get("plugged")),
            "enabled": bool(status.get("status")),
            "level_db": status.get("level"),
            "crossover_hz": status.get("cross"),
            "phase_degrees": status.get("phase"),
            "sub_delay_ms": status.get("sub_delay"),
            "main_filter_enabled": status.get("main_filter"),
            "sub_filter_enabled": status.get("sub_filter"),
        }
    return {
        "connected": bool(getattr(status, "plugged", False)),
        "enabled": bool(getattr(status, "enabled", False)),
        "level_db": getattr(status, "level", None),
        "crossover_hz": getattr(status, "crossover", None),
        "phase_degrees": getattr(status, "phase", None),
        "sub_delay_ms": getattr(status, "sub_delay", None),
        "main_filter_enabled": getattr(status, "main_filter_enabled", None),
        "sub_filter_enabled": getattr(status, "sub_filter_enabled", None),
    }
