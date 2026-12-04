"""Provide diagnostics for WiiM integration."""

from __future__ import annotations

import logging
from importlib import metadata
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntry

from .capability_flags import client_has_capability, get_client_capability
from .data import get_all_coordinators, get_coordinator_from_entry
from .entity import remote_identifier
from .subwoofer_helpers import subwoofer_status_for_diagnostics

_LOGGER = logging.getLogger(__name__)


def _get_pywiim_version_sync() -> str:
    """Get pywiim package version (synchronous, must be called in executor)."""
    try:
        return metadata.version("pywiim")
    except metadata.PackageNotFoundError:
        return "unknown"


async def _get_pywiim_version(hass: HomeAssistant) -> str:
    """Get pywiim package version asynchronously."""
    return await hass.async_add_executor_job(_get_pywiim_version_sync)


# Sensitive data to redact from diagnostics
TO_REDACT = [
    "MAC",
    "ETH_MAC",
    "eth_mac",
    "eth_mac_address",
    "mac_address",
    "macaddress",
    "ip_address",
    "host",
    "SSID",
    "ssid",
    "bssid",
    "BSSID",
    "wifi_password",
    "password",
    "token",
    "auth",
    "serial",
    "serialnumber",
    "uuid",
    "deviceid",
    "device_id",
    # getStatusEx keys kept as DeviceInfo extras under the device's own names
    "BTMAC",
    "AP_MAC",
    "eth0",
    "eth2",
    "apcli0",
    "ra0",
    "essid",  # Wi-Fi network name (hex)
    "upnp_uuid",
    "temp_uuid",
    # DeviceInfo fields
    "ip",
    "master_ip",
    "master_uuid",
    # Config entry data: cached endpoint and SSDP location both contain the device IP;
    # the capabilities cache holds the UPnP UDN (a device uuid)
    "endpoint",
    "location",
    "upnp_udn",
]


def _ble_remote_diagnostics(player: Any) -> dict[str, Any]:
    """Return the WiiM Voice Remote section. pywiim masks the BLE MAC in ``diagnostics_dict()``."""
    try:
        if not player.supports_ble_remote:
            return {"supported": False}
        if player.ble_remote is None:
            return {"supported": True, "paired": None}
        section: dict[str, Any] = player.ble_remote.diagnostics_dict()
        section["volume_step"] = player.remote_volume_step
        return section
    except Exception as err:
        return {"error": type(err).__name__}


def _dlna_out_diagnostics(player: Any) -> dict[str, Any]:
    """Return the DLNA Out section. pywiim masks the renderer ids in ``diagnostics_dict()``; names are kept."""
    try:
        if not player.supports_dlna_out:
            return {"supported": False}
        renderers = player.dlna_renderers
        return {
            "supported": True,
            "enabled": player.dlna_out_enabled,
            "audio_cast_active": player.is_audio_cast_active,
            "renderers": None if renderers is None else [renderer.diagnostics_dict() for renderer in renderers],
        }
    except Exception as err:
        return {"error": type(err).__name__}


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    """Return diagnostics for a config entry (integration overview)."""
    try:
        coordinator = get_coordinator_from_entry(hass, entry)
        if not coordinator:
            return {
                "error": "Coordinator not found for config entry",
                "entry_data": async_redact_data(entry.data, TO_REDACT),
            }

        # Get all coordinators for integration overview
        all_coordinators = get_all_coordinators(hass)
        all_players = [coord.player for coord in all_coordinators if getattr(coord, "player", None)]

        # Role counts
        role_counts = {"solo": 0, "master": 0, "slave": 0}
        for player in all_players:
            if player.is_solo:
                role_counts["solo"] += 1
            elif player.is_master:
                role_counts["master"] += 1
            elif player.is_slave:
                role_counts["slave"] += 1

        player = coordinator.player
        return {
            "pywiim_version": await _get_pywiim_version(hass),
            "integration_overview": {
                "total_devices": len(all_players),
                "available_devices": sum(1 for p in all_players if p.available),
                "roles": role_counts,
                "models": list({p.model for p in all_players if p.model}),
            },
            "this_device": {
                "name": player.name or entry.title or "WiiM Speaker",
                "model": player.model,
                "firmware": player.firmware,
                "role": player.role,
                "available": coordinator.last_update_success,
            },
            "coordinator": {
                "update_interval_seconds": (
                    coordinator.update_interval.total_seconds() if coordinator.update_interval else None
                ),
                "last_update_success": coordinator.last_update_success,
            },
            "entry_data": async_redact_data(entry.data, TO_REDACT),
            "entry_options": async_redact_data(entry.options, TO_REDACT),
        }

    except Exception as err:
        _LOGGER.exception("Failed to generate config entry diagnostics")
        return {
            "error": f"Failed to generate diagnostics: {err}",
            "entry_data": async_redact_data(entry.data, TO_REDACT),
        }


async def async_get_device_diagnostics(hass: HomeAssistant, entry: ConfigEntry, device: DeviceEntry) -> dict[str, Any]:
    """Return diagnostics for a device (detailed debug info)."""
    try:
        coordinator = get_coordinator_from_entry(hass, entry)
        if not coordinator:
            return {"error": "Coordinator not found for device"}

        player = coordinator.player

        # The remote's own device gets only its section and the speaker it is linked to
        if remote_identifier(entry, player) in device.identifiers:
            return {"ble_remote": _ble_remote_diagnostics(player), "speaker_name": player.name}

        # =================================================================
        # DEVICE INFO
        # =================================================================
        mac_address = None
        if player.device_info and hasattr(player.device_info, "mac"):
            mac_address = player.device_info.mac

        device_info = {
            "name": player.name or entry.title or "WiiM Speaker",
            "model": player.model,
            "firmware": player.firmware,
            "ip_address": async_redact_data({"ip": player.host}, ["ip"]),
            "mac_address": async_redact_data({"mac": mac_address}, ["mac"]) if mac_address else None,
            "wifi_rssi": player.wifi_rssi,
            "available": coordinator.last_update_success,
        }

        # =================================================================
        # CAPABILITIES (all flags from pywiim)
        # =================================================================
        capabilities = {
            "supports_eq": getattr(player, "supports_eq", None),
            "supports_presets": getattr(player, "supports_presets", None),
            "supports_audio_output": getattr(player, "supports_audio_output", None),
            "supports_queue_browse": getattr(player, "supports_queue_browse", None),
            "supports_queue_add": getattr(player, "supports_queue_add", None),
            "supports_upnp": getattr(player, "supports_upnp", None),
            "supports_alarms": getattr(player, "supports_alarms", None),
            "supports_sleep_timer": getattr(player, "supports_sleep_timer", None),
            "supports_led_control": getattr(player, "supports_led_control", None),
            "supports_firmware_install": get_client_capability(player, "supports_firmware_install"),
            "supports_enhanced_grouping": getattr(player, "supports_enhanced_grouping", None),
            "supports_next_track": getattr(player, "supports_next_track", None),
            "supports_metadata": getattr(player, "supports_metadata", None),
            "supports_subwoofer": getattr(player, "supports_subwoofer", None),
            "supports_trigger_out": (
                player.client.capabilities.get("supports_trigger_out") if player.client else None
            ),
            "supports_display_config": (
                player.client.capabilities.get("supports_display_config") if player.client else None
            ),
            "supports_dlna_out": get_client_capability(player, "supports_dlna_out"),
        }

        # =================================================================
        # AVAILABLE OPTIONS (critical for debugging source/EQ issues)
        # =================================================================
        available_sources = player.available_sources
        eq_presets = getattr(player, "eq_presets", None)
        available_outputs = getattr(player, "available_outputs", None)
        presets = getattr(player, "presets", None)
        input_list = getattr(player, "input_list", None)

        # Build presets list with details
        presets_list = None
        if presets:
            presets_list = []
            for p in presets:
                preset_info = {"key": getattr(p, "key", None), "name": getattr(p, "name", None)}
                # Include URL if available (redacted)
                if hasattr(p, "url") and p.url:
                    preset_info["url"] = "***redacted***"
                presets_list.append(preset_info)

        available_options = {
            # Sources/Inputs
            "available_sources_raw": list(available_sources) if available_sources else None,
            "available_sources_display": ([str(s) for s in available_sources] if available_sources else None),
            "input_list_from_device": input_list,
            # EQ
            "eq_presets": list(eq_presets) if eq_presets else None,
            "current_eq_preset": player.eq_preset,
            # Audio outputs
            "available_outputs": list(available_outputs) if available_outputs else None,
            "current_output": getattr(player, "audio_output", None),
            # User presets
            "presets": presets_list,
            "presets_full_data_available": bool(getattr(player, "presets_full_data", None)),
        }

        # =================================================================
        # MULTIROOM / GROUP INFO
        # =================================================================
        group_info = {
            "role": player.role,
            "is_master": player.is_master,
            "is_slave": player.is_slave,
            "is_solo": player.is_solo,
        }

        if player.group:
            all_players = player.group.all_players or []
            group_info["group_size"] = len(all_players)
            group_info["group_member_names"] = [p.name for p in all_players if p.uuid != getattr(player, "uuid", None)]
            if player.is_slave and player.group.master:
                group_info["master_name"] = player.group.master.name

        # =================================================================
        # PLAYBACK STATE
        # =================================================================
        playback_state = {
            "play_state": player.play_state,
            "is_playing": player.is_playing,
            "is_paused": getattr(player, "is_paused", None),
            "is_buffering": getattr(player, "is_buffering", None),
            # pywiim 2.1.82+: `source` is a stable id; include both id + UI name.
            "source": getattr(player, "source_name", None) or player.source,
            "source_id": player.source,
            "volume_level": player.volume_level,
            "is_muted": player.is_muted,
            "shuffle": player.shuffle,
            "repeat": player.repeat,
        }

        # =================================================================
        # MEDIA INFO
        # =================================================================
        media_info = {
            "title": player.media_title,
            "artist": player.media_artist,
            "album": player.media_album,
            "duration": player.media_duration,
            "position": player.media_position,
            "image_url": player.media_image_url,
        }

        # =================================================================
        # AUDIO QUALITY (from metadata if available)
        # =================================================================
        audio_quality = {
            "sample_rate": getattr(player, "sample_rate", None),
            "bit_depth": getattr(player, "bit_depth", None),
            "bit_rate": getattr(player, "bit_rate", None),
            "audio_quality": getattr(player, "audio_quality", None),
        }

        # =================================================================
        # SUBWOOFER STATUS (WiiM Ultra with firmware 5.2+ only)
        # =================================================================
        subwoofer_info: dict[str, Any] | None = None
        try:
            if player.supports_subwoofer:
                # Use cached status from player (sync property); dict or SubwooferStatus
                status = player.subwoofer_status
                fields = subwoofer_status_for_diagnostics(status)
                subwoofer_info = {
                    "supported": True,
                    "connected": fields.get("connected", False),
                    "enabled": fields.get("enabled"),
                    "level_db": fields.get("level_db"),
                    "crossover_hz": fields.get("crossover_hz"),
                    "phase_degrees": fields.get("phase_degrees"),
                    "sub_delay_ms": fields.get("sub_delay_ms"),
                    "main_filter_enabled": fields.get("main_filter_enabled"),
                    "sub_filter_enabled": fields.get("sub_filter_enabled"),
                }
            else:
                subwoofer_info = {"supported": False}
        except Exception:
            subwoofer_info = {"supported": False, "error": "Failed to check subwoofer support"}

        # =================================================================
        # WIIM VOICE REMOTE (pywiim masks the BLE MAC)
        # =================================================================
        ble_remote_info = _ble_remote_diagnostics(player)

        # =================================================================
        # DLNA OUT (pywiim masks the renderer ids)
        # =================================================================
        dlna_out_info = _dlna_out_diagnostics(player)

        # =================================================================
        # FIRMWARE UPDATE STATUS
        # =================================================================
        firmware_update = {
            "update_available": getattr(player, "firmware_update_available", None),
            "latest_version": getattr(player, "latest_firmware_version", None),
            "current_version": player.firmware,
            "supports_api_install": client_has_capability(player, "supports_firmware_install"),
        }

        # =================================================================
        # CONNECTION INFO
        # =================================================================
        connection_info = {
            "host": async_redact_data({"host": player.host}, ["host"]),
            "port": player.port,
            "timeout": player.timeout,
        }

        # Infer connection type
        if player.port == 443:
            connection_info["connection_type"] = "HTTPS"
        elif player.port == 80:
            connection_info["connection_type"] = "HTTP"
        else:
            connection_info["connection_type"] = f"Port {player.port}"

        # UPnP availability
        upnp_client = getattr(player, "_upnp_client", None)
        connection_info["upnp_available"] = upnp_client is not None
        # Whether the speaker pushes state changes, and how many have arrived
        connection_info["upnp_events"] = coordinator.upnp_event_state

        # =================================================================
        # COORDINATOR INFO
        # =================================================================
        coordinator_info = {
            "update_interval_seconds": (
                coordinator.update_interval.total_seconds() if coordinator.update_interval else None
            ),
            "last_update_success": coordinator.last_update_success,
        }

        # =================================================================
        # RAW DEVICE INFO (from pywiim DeviceInfo model)
        # =================================================================
        raw_device_info = None
        if player.device_info:
            try:
                raw_device_info = async_redact_data(player.device_info.diagnostics_dict(), TO_REDACT)
            except Exception:
                raw_device_info = "Failed to serialize device_info"

        return {
            "pywiim_version": await _get_pywiim_version(hass),
            "device_info": device_info,
            "capabilities": capabilities,
            "available_options": available_options,
            "group_info": group_info,
            "playback_state": playback_state,
            "media_info": media_info,
            "audio_quality": audio_quality,
            "subwoofer_info": subwoofer_info,
            "ble_remote": ble_remote_info,
            "dlna_out": dlna_out_info,
            "firmware_update": firmware_update,
            "connection_info": connection_info,
            "coordinator_info": coordinator_info,
            "raw_device_info": raw_device_info,
        }

    except Exception as err:
        _LOGGER.exception("Failed to generate device diagnostics")
        return {
            "error": f"Failed to generate device diagnostics: {err}",
            "device_id": device.id,
        }
