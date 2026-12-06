"""Unit tests for WiiM number platform - testing subwoofer level control."""

from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.config_entries import ConfigEntry

from custom_components.wiim.number import (
    WiiMChannelBalanceNumber,
    WiiMMcuEqNumber,
    WiiMSubwooferLevelNumber,
    async_setup_entry,
)


@pytest.fixture
def mock_config_entry():
    """Create a mock config entry."""
    entry = MagicMock(spec=ConfigEntry)
    entry.entry_id = "test_entry_id"
    entry.unique_id = "test-uuid"
    entry.data = {"host": "192.168.1.100"}
    entry.options = {}
    entry.title = "Test WiiM"
    return entry


@pytest.fixture
def mock_coordinator():
    """Create a mock coordinator."""
    coordinator = MagicMock()
    coordinator.data = {"player": MagicMock()}
    coordinator.last_update_success = True
    coordinator.async_request_refresh = AsyncMock()
    coordinator.player = MagicMock()
    coordinator.player.name = "Test WiiM"
    coordinator.player.host = "192.168.1.100"
    coordinator.player.supports_subwoofer = True
    coordinator.player.subwoofer_status = {"plugged": True, "status": True, "level": 5}
    coordinator.player.get_subwoofer_status = AsyncMock(return_value={"plugged": True, "status": True, "level": 5})
    coordinator.player.set_subwoofer_level = AsyncMock()
    coordinator.player.supports_channel_balance = False
    coordinator.player.supports_mcu_eq = False
    coordinator.player.mcu_bass = None
    coordinator.player.mcu_treble = None
    coordinator.player.set_mcu_bass = AsyncMock()
    coordinator.player.set_mcu_treble = AsyncMock()
    coordinator.player.channel_balance = None
    coordinator.player.get_channel_balance = AsyncMock(return_value=None)
    coordinator.player.set_channel_balance = AsyncMock()
    return coordinator


@pytest.fixture
def mock_hass():
    """Create a mock Home Assistant instance."""
    hass = MagicMock()
    hass.data = {"wiim": {"test_entry_id": {"coordinator": MagicMock()}}}
    hass.async_create_task = MagicMock()
    return hass


class TestSubwooferLevelSetup:
    """Test subwoofer level number setup."""

    @pytest.mark.asyncio
    async def test_setup_creates_entity_when_subwoofer_connected(self, mock_hass, mock_config_entry, mock_coordinator):
        """Test setup creates entity when subwoofer is connected."""
        mock_hass.data["wiim"]["test_entry_id"]["coordinator"] = mock_coordinator
        mock_coordinator.player.supports_subwoofer = True
        mock_coordinator.player.subwoofer_status = {"plugged": True, "status": True, "level": 5}

        entities = []

        def mock_add_entities(new_entities):
            entities.extend(new_entities)

        await async_setup_entry(mock_hass, mock_config_entry, mock_add_entities)

        assert len(entities) == 1
        assert isinstance(entities[0], WiiMSubwooferLevelNumber)

    @pytest.mark.asyncio
    async def test_setup_creates_subwoofer_and_balance_when_both_supported(
        self, mock_hass, mock_config_entry, mock_coordinator
    ):
        """Ultra-like device: subwoofer connected and channel balance probed true."""
        mock_hass.data["wiim"]["test_entry_id"]["coordinator"] = mock_coordinator
        mock_coordinator.player.supports_subwoofer = True
        mock_coordinator.player.subwoofer_status = {"plugged": True, "status": True, "level": 5}
        mock_coordinator.player.supports_channel_balance = True
        mock_coordinator.player.channel_balance = 0.0

        entities = []

        def mock_add_entities(new_entities):
            entities.extend(new_entities)

        await async_setup_entry(mock_hass, mock_config_entry, mock_add_entities)

        assert {type(entity) for entity in entities} == {WiiMSubwooferLevelNumber, WiiMChannelBalanceNumber}

    @pytest.mark.asyncio
    async def test_setup_waits_until_subwoofer_is_plugged(self, mock_hass, mock_config_entry, mock_coordinator):
        """The level appears once a subwoofer is plugged in, and is not added twice."""
        mock_hass.data["wiim"]["test_entry_id"]["coordinator"] = mock_coordinator
        mock_coordinator.player.supports_subwoofer = True
        mock_coordinator.player.subwoofer_status = {"plugged": 0, "status": False, "level": 0}
        listeners = _capture_listeners(mock_coordinator)

        entities = []

        def mock_add_entities(new_entities):
            entities.extend(new_entities)

        await async_setup_entry(mock_hass, mock_config_entry, mock_add_entities)

        assert not any(isinstance(entity, WiiMSubwooferLevelNumber) for entity in entities)
        callback = listeners[0]
        callback()
        assert not any(isinstance(entity, WiiMSubwooferLevelNumber) for entity in entities)

        mock_coordinator.player.subwoofer_status = {"plugged": 1, "status": True, "level": 3}
        callback()
        callback()
        levels = [entity for entity in entities if isinstance(entity, WiiMSubwooferLevelNumber)]
        assert len(levels) == 1

    @pytest.mark.asyncio
    async def test_setup_creates_balance_when_supported_no_sub(
        self, mock_hass, mock_config_entry, mock_coordinator
    ):
        """When only channel balance is supported, create that entity."""
        mock_hass.data["wiim"]["test_entry_id"]["coordinator"] = mock_coordinator
        mock_coordinator.player.supports_subwoofer = False
        mock_coordinator.player.supports_channel_balance = True
        mock_coordinator.player.channel_balance = 0.2
        mock_coordinator.player.get_channel_balance = AsyncMock(return_value=0.2)

        entities = []

        def mock_add_entities(new_entities):
            entities.extend(new_entities)

        await async_setup_entry(mock_hass, mock_config_entry, mock_add_entities)

        assert len(entities) == 1
        assert isinstance(entities[0], WiiMChannelBalanceNumber)

    @pytest.mark.asyncio
    async def test_setup_skips_entity_when_not_supported(self, mock_hass, mock_config_entry, mock_coordinator):
        """Test setup skips entity when device doesn't support subwoofer."""
        mock_hass.data["wiim"]["test_entry_id"]["coordinator"] = mock_coordinator
        mock_coordinator.player.supports_subwoofer = False

        entities = []

        def mock_add_entities(new_entities):
            entities.extend(new_entities)

        await async_setup_entry(mock_hass, mock_config_entry, mock_add_entities)

        assert len(entities) == 0


class TestSubwooferLevelBasic:
    """Test basic subwoofer level number functionality."""

    def test_initialization(self, mock_coordinator, mock_config_entry):
        """Test subwoofer level number initialization."""
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)
        assert entity.unique_id == "test-uuid_subwoofer_level"
        assert entity.name == "Subwoofer Level"

    def test_icon(self, mock_coordinator, mock_config_entry):
        """Test icon property."""
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)
        assert entity.icon == "mdi:speaker-wireless"

    def test_has_entity_name(self, mock_coordinator, mock_config_entry):
        """Test has_entity_name property."""
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)
        assert entity._attr_has_entity_name is True

    def test_min_max_step_values(self, mock_coordinator, mock_config_entry):
        """Test min, max, and step values."""
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)
        assert entity.native_min_value == -15.0
        assert entity.native_max_value == 15.0
        assert entity.native_step == 1.0


class TestSubwooferLevelState:
    """Test subwoofer level number state."""

    def test_native_value_returns_cached_value(self, mock_coordinator, mock_config_entry):
        """Test native_value returns cached value."""
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)
        entity._value = 5.0
        assert entity.native_value == 5.0

        entity._value = -10.0
        assert entity.native_value == -10.0

    def test_native_value_returns_none_when_not_set(self, mock_coordinator, mock_config_entry):
        """Test native_value returns None when not initialized."""
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)
        assert entity.native_value is None

    def test_available_when_value_set(self, mock_coordinator, mock_config_entry):
        """Test available is True when value is set."""
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)
        entity._value = 0.0
        assert entity.available is True

    def test_unavailable_when_value_none(self, mock_coordinator, mock_config_entry):
        """Test available is False when value is None."""
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)
        entity._value = None
        assert entity.available is False

    def test_unavailable_unless_plugged(self, mock_coordinator, mock_config_entry):
        """A known level is unavailable unless the status says plugged."""
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)
        entity._value = 0.0
        mock_coordinator.player.subwoofer_status = {"plugged": False, "status": True, "level": 0}
        assert entity.available is False
        mock_coordinator.player.subwoofer_status = {"status": True, "level": 0}
        assert entity.available is False
        mock_coordinator.player.subwoofer_status = None
        assert entity.available is False

    def test_available_when_disabled_but_plugged(self, mock_coordinator, mock_config_entry):
        """Turning the subwoofer off does not remove the level."""
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)
        entity._value = 0.0
        mock_coordinator.player.subwoofer_status = {"plugged": True, "status": False, "level": 0}
        assert entity.available is True


class TestSubwooferLevelControl:
    """Test subwoofer level number control methods."""

    @pytest.mark.asyncio
    async def test_set_native_value(self, mock_coordinator, mock_config_entry):
        """Test set_native_value sets subwoofer level."""
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)
        entity.async_write_ha_state = MagicMock()

        await entity.async_set_native_value(10.0)

        mock_coordinator.player.set_subwoofer_level.assert_called_once_with(10)
        assert entity._value == 10.0
        entity.async_write_ha_state.assert_called_once()

    @pytest.mark.asyncio
    async def test_set_native_value_negative(self, mock_coordinator, mock_config_entry):
        """Test set_native_value handles negative values."""
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)
        entity.async_write_ha_state = MagicMock()

        await entity.async_set_native_value(-5.0)

        mock_coordinator.player.set_subwoofer_level.assert_called_once_with(-5)
        assert entity._value == -5.0

    @pytest.mark.asyncio
    async def test_update_state_fetches_status(self, mock_coordinator, mock_config_entry):
        """Test _update_state fetches subwoofer status."""
        mock_coordinator.player.get_subwoofer_status = AsyncMock(
            return_value={"plugged": True, "status": True, "level": 7}
        )
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)

        await entity._update_state()

        mock_coordinator.player.get_subwoofer_status.assert_called_once()
        assert entity._value == 7.0

    @pytest.mark.asyncio
    async def test_update_state_subwoofer_status_dataclass(self, mock_coordinator, mock_config_entry):
        """Test _update_state with pywiim SubwooferStatus (not dict)."""
        from pywiim.api.subwoofer import SubwooferStatus

        mock_coordinator.player.get_subwoofer_status = AsyncMock(
            return_value=SubwooferStatus(
                enabled=True,
                plugged=True,
                crossover=80,
                phase=0,
                level=-2,
                main_filter_enabled=True,
                sub_filter_enabled=True,
                sub_delay=0,
            )
        )
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)

        await entity._update_state()

        assert entity._value == -2.0

    @pytest.mark.asyncio
    async def test_update_state_handles_error(self, mock_coordinator, mock_config_entry):
        """Test _update_state handles errors gracefully."""
        mock_coordinator.player.get_subwoofer_status = AsyncMock(side_effect=Exception("Connection error"))
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)
        entity._value = 3.0  # Set initial value

        await entity._update_state()

        # Should not crash and should not change value on error
        assert entity._value == 3.0

    def test_handle_coordinator_update_reads_cache_without_fetch(self, mock_coordinator, mock_config_entry):
        """Coordinator updates use cached subwoofer status without HTTP fetch."""
        mock_coordinator.player.subwoofer_status = {"plugged": True, "status": True, "level": -4}
        mock_coordinator.player.get_subwoofer_status = AsyncMock()
        entity = WiiMSubwooferLevelNumber(mock_coordinator, mock_config_entry)
        entity.async_write_ha_state = MagicMock()

        entity._handle_coordinator_update()

        assert entity.native_value == -4.0
        mock_coordinator.player.get_subwoofer_status.assert_not_called()


class TestNumberPlatformConstants:
    """Test number platform constants and configuration."""

    def test_number_platform_import(self):
        """Test that number platform can be imported."""
        from custom_components.wiim import number

        # Should be able to import the module
        assert hasattr(number, "async_setup_entry")
        assert callable(number.async_setup_entry)
        assert hasattr(number, "WiiMSubwooferLevelNumber")
        assert hasattr(number, "WiiMChannelBalanceNumber")


class TestChannelBalanceBasic:
    """Test channel balance number entity."""

    def test_initialization(self, mock_coordinator, mock_config_entry):
        """Test channel balance number initialization."""
        mock_coordinator.player.supports_channel_balance = True
        entity = WiiMChannelBalanceNumber(mock_coordinator, mock_config_entry)
        assert entity.unique_id == "test-uuid_channel_balance"
        assert entity.name == "Channel balance"
        assert entity.native_min_value == -1.0
        assert entity.native_max_value == 1.0
        assert entity.native_step == 0.1


class TestChannelBalanceControl:
    """Test channel balance control."""

    @pytest.mark.asyncio
    async def test_set_native_value(self, mock_coordinator, mock_config_entry):
        """Setting value calls pywiim and updates cache."""
        entity = WiiMChannelBalanceNumber(mock_coordinator, mock_config_entry)
        entity.async_write_ha_state = MagicMock()

        await entity.async_set_native_value(0.4)

        mock_coordinator.player.set_channel_balance.assert_called_once_with(0.4)
        assert entity.native_value == 0.4
        entity.async_write_ha_state.assert_called_once()

    @pytest.mark.asyncio
    async def test_set_native_value_clamps(self, mock_coordinator, mock_config_entry):
        """Out-of-range values are clamped."""
        entity = WiiMChannelBalanceNumber(mock_coordinator, mock_config_entry)
        entity.async_write_ha_state = MagicMock()

        await entity.async_set_native_value(3.0)

        mock_coordinator.player.set_channel_balance.assert_called_once_with(1.0)
        assert entity.native_value == 1.0

    @pytest.mark.asyncio
    async def test_update_state_from_getter(self, mock_coordinator, mock_config_entry):
        """When cache is empty, _update_state uses get_channel_balance."""
        mock_coordinator.player.channel_balance = None
        mock_coordinator.player.get_channel_balance = AsyncMock(return_value=-0.6)
        entity = WiiMChannelBalanceNumber(mock_coordinator, mock_config_entry)

        await entity._update_state()

        mock_coordinator.player.get_channel_balance.assert_called_once()
        assert entity.native_value == -0.6

    def test_handle_coordinator_update_reads_cache(self, mock_coordinator, mock_config_entry):
        """Coordinator update uses channel_balance when present."""
        mock_coordinator.player.channel_balance = -0.3
        entity = WiiMChannelBalanceNumber(mock_coordinator, mock_config_entry)
        entity.hass = MagicMock()
        entity.hass.async_create_task = MagicMock()
        entity.async_write_ha_state = MagicMock()

        entity._handle_coordinator_update()

        assert entity.native_value == -0.3
        entity.hass.async_create_task.assert_not_called()

    def test_handle_coordinator_update_no_fetch_when_no_cache(
        self, mock_coordinator, mock_config_entry
    ):
        """When cache is empty, coordinator updates do not fetch slow state."""
        mock_coordinator.player.channel_balance = None
        mock_coordinator.player.get_channel_balance = AsyncMock()
        entity = WiiMChannelBalanceNumber(mock_coordinator, mock_config_entry)
        entity.hass = MagicMock()
        entity.async_write_ha_state = MagicMock()

        entity._handle_coordinator_update()

        assert entity.native_value is None
        entity.hass.async_create_task.assert_not_called()
        mock_coordinator.player.get_channel_balance.assert_not_called()


def _capture_listeners(coordinator):
    """Replace the coordinator listener hook and return the callbacks it received."""
    listeners = []

    def add_listener(callback):
        listeners.append(callback)

        def remove():
            if callback in listeners:
                listeners.remove(callback)

        return remove

    coordinator.async_add_listener = add_listener
    return listeners


class TestMcuEqNumbers:
    """Audio Pro bass and treble."""

    @pytest.mark.asyncio
    async def test_setup_creates_bass_and_treble_without_a_sub_level(
        self, mock_hass, mock_config_entry, mock_coordinator
    ):
        """MCU tone controls do not create a subwoofer level."""
        mock_hass.data["wiim"]["test_entry_id"]["coordinator"] = mock_coordinator
        mock_coordinator.player.supports_mcu_eq = True
        mock_coordinator.player.supports_subwoofer = False
        mock_coordinator.player.mcu_bass = 1
        mock_coordinator.player.mcu_treble = -2

        entities = []
        await async_setup_entry(mock_hass, mock_config_entry, entities.extend)

        bands = {entity.translation_key: entity for entity in entities if isinstance(entity, WiiMMcuEqNumber)}
        assert set(bands) == {"mcu_bass", "mcu_treble"}
        assert bands["mcu_bass"].native_value == 1.0
        assert bands["mcu_treble"].native_value == -2.0
        assert not any(isinstance(entity, WiiMSubwooferLevelNumber) for entity in entities)

    def test_unavailable_until_level_is_known(self, mock_coordinator, mock_config_entry):
        """A missing register read leaves the number unavailable."""
        mock_coordinator.player.supports_mcu_eq = True
        mock_coordinator.player.mcu_bass = None
        entity = WiiMMcuEqNumber(mock_coordinator, mock_config_entry, "bass")
        assert entity.available is False

    @pytest.mark.asyncio
    async def test_set_bass_clamps_to_register_range(self, mock_coordinator, mock_config_entry):
        """Values outside -5..+5 are clamped before the write."""
        mock_coordinator.player.supports_mcu_eq = True
        entity = WiiMMcuEqNumber(mock_coordinator, mock_config_entry, "bass")
        entity.async_write_ha_state = MagicMock()

        await entity.async_set_native_value(9)

        mock_coordinator.player.set_mcu_bass.assert_called_once_with(5)
