"""WiiM number platform.

Provides configurable numeric settings for device configuration.
"""

from __future__ import annotations

import logging

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfSoundPressure
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import WiiMCoordinator
from .entity import WiimEntity, async_add_when_subwoofer_plugged, player_subwoofer_plugged
from .subwoofer_helpers import subwoofer_level_from_status

_LOGGER = logging.getLogger(__name__)

# Audio Pro MCU tone steps. Unitless, not dB. Matches pywiim's -5..+5 register range.
_MCU_EQ_MIN = -5.0
_MCU_EQ_MAX = 5.0
_MCU_BANDS = {
    "bass": ("Bass", "mcu_bass", "set_mcu_bass"),
    "treble": ("Treble", "mcu_treble", "set_mcu_treble"),
}


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up WiiM number entities from a config entry."""
    coordinator: WiiMCoordinator = hass.data[DOMAIN][config_entry.entry_id]["coordinator"]
    player = coordinator.player

    entities: list[NumberEntity] = []

    # Channel balance (stereo L/R); pywiim probes supports_channel_balance at runtime
    try:
        if player.supports_channel_balance:
            entities.append(WiiMChannelBalanceNumber(coordinator, config_entry))
            _LOGGER.debug("Creating channel balance number entity")
        else:
            _LOGGER.debug("Skipping channel balance entity - not supported on this device")
    except Exception as err:
        _LOGGER.debug("Skipping channel balance entity - error checking support: %s", err)

    # Audio Pro MCU bass and treble. The S register is not a connected subwoofer.
    try:
        if player.supports_mcu_eq:
            entities.append(WiiMMcuEqNumber(coordinator, config_entry, "bass"))
            entities.append(WiiMMcuEqNumber(coordinator, config_entry, "treble"))
            _LOGGER.debug("Creating Audio Pro bass and treble number entities")
    except Exception as err:
        _LOGGER.debug("Skipping Audio Pro tone entities - error checking support: %s", err)

    async_add_entities(entities)

    # Created once a subwoofer is plugged in, then kept and marked unavailable while it is not.
    try:
        async_add_when_subwoofer_plugged(
            coordinator,
            config_entry,
            async_add_entities,
            lambda: [WiiMSubwooferLevelNumber(coordinator, config_entry)],
        )
    except Exception as err:
        _LOGGER.debug("Skipping subwoofer level entity - error checking support: %s", err)
    device_name = player.name or config_entry.title or "WiiM Speaker"
    _LOGGER.debug("Created %d number entities for %s", len(entities), device_name)


class WiiMSubwooferLevelNumber(WiimEntity, NumberEntity):
    """Number entity for subwoofer level adjustment (-15 to +15 dB)."""

    _attr_icon = "mdi:speaker-wireless"
    _attr_has_entity_name = True
    _attr_entity_registry_enabled_default = True
    _attr_mode = NumberMode.SLIDER
    _attr_native_min_value = -15.0
    _attr_native_max_value = 15.0
    _attr_native_step = 1.0
    _attr_native_unit_of_measurement = UnitOfSoundPressure.DECIBEL

    def __init__(self, coordinator: WiiMCoordinator, config_entry: ConfigEntry) -> None:
        """Initialize the subwoofer level number entity."""
        super().__init__(coordinator, config_entry)
        uuid = config_entry.unique_id or coordinator.player.host
        self._attr_unique_id = f"{uuid}_subwoofer_level"
        self._attr_name = "Subwoofer Level"
        # Cache the value locally since we need to fetch it async
        self._value: float | None = None

    async def async_added_to_hass(self) -> None:
        """Run when entity is added to Home Assistant."""
        await super().async_added_to_hass()
        # Fetch initial state
        await self._update_state()

    async def _update_state(self) -> None:
        """Fetch current subwoofer level from device."""
        try:
            # Use async method for fresh data
            status = await self.coordinator.player.get_subwoofer_status()
            level = subwoofer_level_from_status(status)
            if level is not None:
                self._value = level
        except Exception as err:
            _LOGGER.debug("Failed to get subwoofer status: %s", err)

    def _update_state_from_cache(self) -> None:
        """Update state from pywiim's cached subwoofer status."""
        level = subwoofer_level_from_status(self.coordinator.player.subwoofer_status)
        if level is not None:
            self._value = level

    @property
    def native_value(self) -> float | None:
        """Return the current subwoofer level."""
        return self._value

    @property
    def available(self) -> bool:
        """Return entity availability.

        Unplugging the subwoofer keeps the entity and marks it unavailable.
        """
        return (
            self.coordinator.last_update_success
            and player_subwoofer_plugged(self.coordinator.player)
            and self._value is not None
        )

    async def async_set_native_value(self, value: float) -> None:
        """Set the subwoofer level."""
        level = int(value)
        async with self.wiim_command(f"set subwoofer level to {level} dB"):
            await self.coordinator.player.set_subwoofer_level(level)

        self._value = float(level)
        self.async_write_ha_state()

    def _handle_coordinator_update(self) -> None:
        """Handle updated data from coordinator."""
        self._update_state_from_cache()
        super()._handle_coordinator_update()

    async def _async_refresh_state(self) -> None:
        """Refresh state and push it to Home Assistant immediately."""
        await self._update_state()
        self.async_write_ha_state()


class WiiMChannelBalanceNumber(WiimEntity, NumberEntity):
    """Number entity for left/right channel balance (-1 = left, +1 = right)."""

    _attr_icon = "mdi:compare-horizontal"
    _attr_has_entity_name = True
    _attr_entity_registry_enabled_default = True
    _attr_mode = NumberMode.SLIDER
    _attr_native_min_value = -1.0
    _attr_native_max_value = 1.0
    _attr_native_step = 0.1

    def __init__(self, coordinator: WiiMCoordinator, config_entry: ConfigEntry) -> None:
        """Initialize the channel balance number entity."""
        super().__init__(coordinator, config_entry)
        uuid = config_entry.unique_id or coordinator.player.host
        self._attr_unique_id = f"{uuid}_channel_balance"
        self._attr_name = "Channel balance"
        self._value: float | None = None

    async def async_added_to_hass(self) -> None:
        """Run when entity is added to Home Assistant."""
        await super().async_added_to_hass()
        await self._update_state()

    async def _update_state(self) -> None:
        """Fetch current channel balance from the player cache or device."""
        player = self.coordinator.player
        try:
            cached = player.channel_balance
            if cached is not None:
                self._value = max(-1.0, min(1.0, float(cached)))
                return
            balance = await player.get_channel_balance()
            if balance is not None:
                self._value = max(-1.0, min(1.0, float(balance)))
        except Exception as err:
            _LOGGER.debug("Failed to get channel balance: %s", err)

    async def _async_refresh_state(self) -> None:
        """Refresh state and push it to Home Assistant immediately."""
        await self._update_state()
        self.async_write_ha_state()

    @property
    def native_value(self) -> float | None:
        """Return the current channel balance."""
        return self._value

    @property
    def available(self) -> bool:
        """Entity is available once we have read a value from the device."""
        return super().available and self._value is not None

    async def async_set_native_value(self, value: float) -> None:
        """Set the channel balance."""
        clamped = max(-1.0, min(1.0, float(value)))
        async with self.wiim_command(f"set channel balance to {clamped}"):
            await self.coordinator.player.set_channel_balance(clamped)

        self._value = clamped
        self.async_write_ha_state()

    def _handle_coordinator_update(self) -> None:
        """Handle updated data from coordinator."""
        player = self.coordinator.player
        cached = player.channel_balance
        if cached is not None:
            try:
                self._value = max(-1.0, min(1.0, float(cached)))
            except (TypeError, ValueError):
                _LOGGER.debug("Ignoring invalid cached channel balance: %s", cached)
        super()._handle_coordinator_update()


class WiiMMcuEqNumber(WiimEntity, NumberEntity):
    """Bass or treble on an Audio Pro speaker (-5 to +5)."""

    _attr_icon = "mdi:tune"
    _attr_has_entity_name = True
    _attr_mode = NumberMode.SLIDER
    _attr_native_min_value = _MCU_EQ_MIN
    _attr_native_max_value = _MCU_EQ_MAX
    _attr_native_step = 1.0

    def __init__(self, coordinator: WiiMCoordinator, config_entry: ConfigEntry, band: str) -> None:
        """Initialize one MCU tone number."""
        super().__init__(coordinator, config_entry)
        name, player_attr, setter = _MCU_BANDS[band]
        uuid = config_entry.unique_id or coordinator.player.host
        self._band = band
        self._player_attr = player_attr
        self._setter = setter
        self._attr_unique_id = f"{uuid}_mcu_{band}"
        self._attr_name = name
        self._attr_translation_key = f"mcu_{band}"

    @property
    def native_value(self) -> float | None:
        """Return the cached MCU level."""
        value = getattr(self.coordinator.player, self._player_attr)
        if value is None:
            return None
        return float(value)

    @property
    def available(self) -> bool:
        """Available once the speaker has reported this level."""
        return super().available and bool(self.coordinator.player.supports_mcu_eq) and self.native_value is not None

    async def async_set_native_value(self, value: float) -> None:
        """Set the MCU level."""
        level = int(max(_MCU_EQ_MIN, min(_MCU_EQ_MAX, value)))
        setter = getattr(self.coordinator.player, self._setter)
        async with self.wiim_command(f"set {self._band} to {level}"):
            await setter(level)
        self.async_write_ha_state()
