"""WiiM switch platform.

Provides toggle controls for device features like subwoofer output and 12V trigger,
and one switch per DLNA renderer the speaker can cast to (DLNA Out).
"""

from __future__ import annotations

import logging
from collections import Counter
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from pywiim import DlnaRenderer

from .const import DOMAIN
from .coordinator import WiiMCoordinator
from .entity import WiimEntity
from .subwoofer_helpers import main_speaker_bass_from_status, subwoofer_enabled_from_status

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up WiiM switch entities from a config entry."""
    coordinator: WiiMCoordinator = hass.data[DOMAIN][config_entry.entry_id]["coordinator"]
    player = coordinator.player

    entities: list[SwitchEntity] = []

    # 12V trigger output — ``client.capabilities["supports_trigger_out"]`` (pywiim detection).
    try:
        if player.client and bool(player.client.capabilities.get("supports_trigger_out")):
            entities.append(WiiMTriggerOutSwitch(coordinator, config_entry))
            _LOGGER.debug("Creating 12V trigger switch entity")
    except Exception as err:
        _LOGGER.debug("Skipping 12V trigger switch entity - error checking support: %s", err)

    # Subwoofer: pywiim capability only (supports_subwoofer); no integration-side probing.
    try:
        if player.supports_subwoofer:
            entities.append(WiiMSubwooferSwitch(coordinator, config_entry))
            entities.append(WiiMMainSpeakerBassSwitch(coordinator, config_entry))
            _LOGGER.debug("Creating subwoofer and main-speaker-bass switch entities (supports_subwoofer)")
        else:
            _LOGGER.debug("Skipping subwoofer switch entity - supports_subwoofer false")
    except Exception as err:
        _LOGGER.debug("Skipping subwoofer switch entity - error checking support: %s", err)

    async_add_entities(entities)

    # DLNA Out: one switch per renderer the speaker lists, added as renderers show up
    async_add_dlna_out_switches(coordinator, config_entry, async_add_entities)

    device_name = player.name or config_entry.title or "WiiM Speaker"
    _LOGGER.debug("Created %d switch entities for %s", len(entities), device_name)


class WiiMTriggerOutSwitch(WiimEntity, SwitchEntity):
    """Switch entity for 12V trigger output (WiiM Ultra / Pro / Pro Plus)."""

    _attr_icon = "mdi:flash"
    _attr_has_entity_name = True
    _attr_entity_registry_enabled_default = True

    def __init__(self, coordinator: WiiMCoordinator, config_entry: ConfigEntry) -> None:
        """Initialize the 12V trigger switch entity."""
        super().__init__(coordinator, config_entry)
        uuid = config_entry.unique_id or coordinator.player.host
        self._attr_unique_id = f"{uuid}_trigger_out"
        self._attr_name = "12V trigger"
        self._is_on: bool | None = None

    async def async_added_to_hass(self) -> None:
        """Run when entity is added to Home Assistant."""
        await super().async_added_to_hass()
        await self._update_state()

    async def _update_state(self) -> None:
        """Fetch current 12V trigger state from device."""
        try:
            # Use Player API so trigger_out_on cache stays in sync.
            status = await self.coordinator.player.get_trigger_out_status()
            if status is not None:
                self._is_on = status
            else:
                self._is_on = getattr(self.coordinator.player, "trigger_out_on", None)
        except Exception as err:
            _LOGGER.debug("Failed to get 12V trigger status: %s", err)

    def _update_state_from_cache(self) -> None:
        """Update state from pywiim's cached trigger status."""
        status = getattr(self.coordinator.player, "trigger_out_on", None)
        if status is not None:
            self._is_on = bool(status)

    @property
    def is_on(self) -> bool | None:
        """Return True if 12V trigger output is on."""
        return self._is_on

    @property
    def available(self) -> bool:
        """Return entity availability."""
        return self.coordinator.last_update_success and self._is_on is not None

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn 12V trigger output on."""
        async with self.wiim_command("12V trigger on"):
            await self.coordinator.player.set_trigger_out(True)
        self._is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn 12V trigger output off."""
        async with self.wiim_command("12V trigger off"):
            await self.coordinator.player.set_trigger_out(False)
        self._is_on = False
        self.async_write_ha_state()

    def _handle_coordinator_update(self) -> None:
        """Handle updated data from coordinator."""
        self._update_state_from_cache()
        super()._handle_coordinator_update()


class WiiMSubwooferSwitch(WiimEntity, SwitchEntity):
    """Switch entity for subwoofer enable/disable control."""

    _attr_icon = "mdi:speaker"
    _attr_has_entity_name = True
    _attr_entity_registry_enabled_default = True

    def __init__(self, coordinator: WiiMCoordinator, config_entry: ConfigEntry) -> None:
        """Initialize the subwoofer switch entity."""
        super().__init__(coordinator, config_entry)
        uuid = config_entry.unique_id or coordinator.player.host
        self._attr_unique_id = f"{uuid}_subwoofer"
        self._attr_name = "Subwoofer"
        # Cache the state locally since we need to fetch it async
        self._is_on: bool | None = None

    async def async_added_to_hass(self) -> None:
        """Run when entity is added to Home Assistant."""
        await super().async_added_to_hass()
        # Fetch initial state
        await self._update_state()

    async def _update_state(self) -> None:
        """Fetch current subwoofer state from device."""
        try:
            status = await self.coordinator.player.get_subwoofer_status()
            enabled = subwoofer_enabled_from_status(status)
            if enabled is not None:
                self._is_on = bool(enabled)
        except Exception as err:
            _LOGGER.debug("Failed to get subwoofer status: %s", err)

    def _update_state_from_cache(self) -> None:
        """Update state from pywiim's cached subwoofer status."""
        enabled = subwoofer_enabled_from_status(self.coordinator.player.subwoofer_status)
        if enabled is not None:
            self._is_on = bool(enabled)

    @property
    def is_on(self) -> bool | None:
        """Return True if subwoofer is enabled."""
        return self._is_on

    @property
    def available(self) -> bool:
        """Return entity availability."""
        return (
            self.coordinator.last_update_success
            and self.coordinator.player.supports_subwoofer
            and self._is_on is not None
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Enable subwoofer output."""
        async with self.wiim_command("enable subwoofer"):
            await self.coordinator.player.set_subwoofer_enabled(True)

        self._is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Disable subwoofer output."""
        async with self.wiim_command("disable subwoofer"):
            await self.coordinator.player.set_subwoofer_enabled(False)

        self._is_on = False
        self.async_write_ha_state()

    def _handle_coordinator_update(self) -> None:
        """Handle updated data from coordinator."""
        self._update_state_from_cache()
        super()._handle_coordinator_update()


class WiiMMainSpeakerBassSwitch(WiimEntity, SwitchEntity):
    """Switch for 'Main Speaker Output Bass' (send bass to mains vs sub only)."""

    _attr_icon = "mdi:sine-wave"
    _attr_has_entity_name = True
    _attr_entity_registry_enabled_default = True

    def __init__(self, coordinator: WiiMCoordinator, config_entry: ConfigEntry) -> None:
        """Initialize the main speaker bass switch entity."""
        super().__init__(coordinator, config_entry)
        uuid = config_entry.unique_id or coordinator.player.host
        self._attr_unique_id = f"{uuid}_main_speaker_bass"
        self._attr_name = "Main speaker bass"
        self._is_on: bool | None = None

    async def async_added_to_hass(self) -> None:
        """Run when entity is added to Home Assistant."""
        await super().async_added_to_hass()
        await self._update_state()

    async def _update_state(self) -> None:
        """Fetch current main-speaker bass state from the device."""
        try:
            status = await self.coordinator.player.get_subwoofer_status()
            enabled = main_speaker_bass_from_status(status)
            if enabled is not None:
                self._is_on = bool(enabled)
        except Exception as err:
            _LOGGER.debug("Failed to get main speaker bass status: %s", err)

    def _update_state_from_cache(self) -> None:
        """Update state from pywiim's cached subwoofer status."""
        player = self.coordinator.player
        cached = getattr(player, "main_speaker_bass", None)
        if isinstance(cached, bool):
            self._is_on = cached
            return
        enabled = main_speaker_bass_from_status(player.subwoofer_status)
        if enabled is not None:
            self._is_on = bool(enabled)

    @property
    def is_on(self) -> bool | None:
        """Return True if bass is sent to the main speakers."""
        return self._is_on

    @property
    def available(self) -> bool:
        """Return entity availability."""
        return (
            self.coordinator.last_update_success
            and self.coordinator.player.supports_subwoofer
            and self._is_on is not None
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Send bass to the main speakers."""
        async with self.wiim_command("enable main speaker bass"):
            await self.coordinator.player.set_main_speaker_bass(True)
        self._is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Filter bass from the main speakers (subwoofer only)."""
        async with self.wiim_command("disable main speaker bass"):
            await self.coordinator.player.set_main_speaker_bass(False)
        self._is_on = False
        self.async_write_ha_state()

    def _handle_coordinator_update(self) -> None:
        """Handle updated data from coordinator."""
        self._update_state_from_cache()
        super()._handle_coordinator_update()


def dlna_renderers_by_name(player: Any) -> dict[str, DlnaRenderer]:
    """Return the DLNA renderers the speaker lists now, by name.

    The name is the key because the speaker can give a renderer a new id. A renderer
    without a name, and a name listed more than once, cannot be told apart and are
    left out. Support comes from pywiim (ADR 0006/0007).
    """
    if not player.supports_dlna_out:
        return {}
    renderers = player.dlna_renderers or ()
    counts = Counter(renderer.name for renderer in renderers)
    return {renderer.name: renderer for renderer in renderers if renderer.name and counts[renderer.name] == 1}


@callback
def async_add_dlna_out_switches(
    coordinator: WiiMCoordinator,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add a DLNA Out switch for each renderer, now and when one is listed later.

    A renderer the speaker stops listing (a TV that is off) keeps its switch, which is
    unavailable until the renderer is listed again. Nothing is removed.
    """
    client = coordinator.player.client
    # None means the connect-time probe was inconclusive; pywiim sets True on the
    # first good list read (pywiim ADR 026). Only False rules DLNA Out out.
    if not client or client.capabilities.get("supports_dlna_out", False) is False:
        return

    known: set[str] = set()
    warned: set[str] = set()

    @callback
    def _add_new_renderers() -> None:
        player = coordinator.player
        by_name = dlna_renderers_by_name(player)

        if player.supports_dlna_out:
            listed = {renderer.name for renderer in player.dlna_renderers or () if renderer.name}
            for name in sorted(listed - by_name.keys() - warned):
                warned.add(name)
                _LOGGER.warning(
                    "%s lists more than one DLNA renderer named '%s'; no DLNA Out switch is available "
                    "for that name. Give the renderers different names to get a switch for each",
                    player.name or config_entry.title or "WiiM Speaker",
                    name,
                )

        new = [name for name in by_name if name not in known]
        if new:
            known.update(new)
            async_add_entities([WiiMDlnaOutSwitch(coordinator, config_entry, name) for name in new])

    _add_new_renderers()
    config_entry.async_on_unload(coordinator.async_add_listener(_add_new_renderers))


class WiiMDlnaOutSwitch(WiimEntity, SwitchEntity):
    """Switch that casts the speaker's audio to one DLNA renderer (DLNA Out).

    On is ``enable_dlna_renderer``, off is ``disable_dlna_renderer`` and the state is the
    renderer's ``selected`` flag, read from pywiim each time. Several renderers can be on
    at once. The switch belongs to the renderer's name; the id is looked up in the
    latest list for every command and is not kept.
    """

    _attr_icon = "mdi:cast-audio"
    _attr_has_entity_name = True

    def __init__(self, coordinator: WiiMCoordinator, config_entry: ConfigEntry, renderer_name: str) -> None:
        """Initialize the switch for the renderer with this name."""
        super().__init__(coordinator, config_entry)
        uuid = config_entry.unique_id or coordinator.player.host
        self._renderer_name = renderer_name
        self._attr_unique_id = f"{uuid}_dlna_out_{renderer_name}"
        self._attr_name = f"DLNA Out {renderer_name}"

    @property
    def _renderer(self) -> DlnaRenderer | None:
        """Return the renderer as the speaker lists it now, or None while it is not listed."""
        return dlna_renderers_by_name(self.coordinator.player).get(self._renderer_name)

    @property
    def is_on(self) -> bool | None:
        """Return True while the speaker casts to this renderer."""
        renderer = self._renderer
        return renderer.selected if renderer else None

    @property
    def available(self) -> bool:
        """Unavailable while the speaker is offline, DLNA Out is off in the app or the renderer is not listed."""
        return (
            self.coordinator.last_update_success
            and self.coordinator.player.dlna_out_enabled is not False
            and self._renderer is not None
        )

    async def _async_set_casting(self, cast: bool) -> None:
        """Start or stop casting to this renderer. pywiim updates the state after an accepted command."""
        renderer = self._renderer
        if renderer is None:
            raise HomeAssistantError(f"{self._renderer_name} is not listed for DLNA Out right now")

        player = self.coordinator.player
        operation = f"cast to {self._renderer_name}" if cast else f"stop casting to {self._renderer_name}"
        try:
            async with self.wiim_command(operation):
                if cast:
                    await player.enable_dlna_renderer(renderer.id)
                else:
                    await player.disable_dlna_renderer(renderer.id)
        except ValueError as err:
            # pywiim sends nothing for an id with characters other than A-Z, a-z, 0-9, '_' and '-'
            raise HomeAssistantError(
                f"Failed to {operation}: the speaker reported a renderer id that cannot be used"
            ) from err

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Start casting to this renderer."""
        await self._async_set_casting(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Stop casting to this renderer."""
        await self._async_set_casting(False)
