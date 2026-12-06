"""Unit tests for WiiM Switch Entity - testing subwoofer control."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.config_entries import ConfigEntry

from custom_components.wiim.switch import (
    WiiMMainSpeakerBassSwitch,
    WiiMNightModeSwitch,
    WiiMSubwooferSwitch,
    WiiMTriggerOutSwitch,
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
    coordinator.player.client = MagicMock()
    coordinator.player.client.capabilities = {
        "supports_trigger_out": False,
        "supports_display_config": False,
    }
    coordinator.player.supports_subwoofer = True
    coordinator.player.supports_mcu_eq = False
    coordinator.player.night_mode = None
    coordinator.player.set_night_mode = AsyncMock()
    coordinator.player.subwoofer_status = {"plugged": True, "status": True, "level": 0}
    coordinator.player.trigger_out_on = None
    coordinator.player.get_subwoofer_status = AsyncMock(return_value={"plugged": True, "status": True, "level": 0})
    coordinator.player.set_subwoofer_enabled = AsyncMock()
    coordinator.player.set_main_speaker_bass = AsyncMock()
    coordinator.player.main_speaker_bass = True
    return coordinator


@pytest.fixture
def mock_hass():
    """Create a mock Home Assistant instance."""
    hass = MagicMock()
    hass.data = {"wiim": {"test_entry_id": {"coordinator": MagicMock()}}}
    hass.async_create_task = MagicMock()
    return hass


class TestSubwooferSwitchSetup:
    """Test subwoofer switch setup."""

    @pytest.mark.asyncio
    async def test_setup_creates_entity_when_subwoofer_connected(self, mock_hass, mock_config_entry, mock_coordinator):
        """Test setup creates entity when subwoofer is connected."""
        mock_hass.data["wiim"]["test_entry_id"]["coordinator"] = mock_coordinator
        mock_coordinator.player.supports_subwoofer = True
        mock_coordinator.player.subwoofer_status = {"plugged": True, "status": True}

        entities = []

        def mock_add_entities(new_entities):
            entities.extend(new_entities)

        await async_setup_entry(mock_hass, mock_config_entry, mock_add_entities)

        # With supports_trigger_out false we get subwoofer + main speaker bass
        assert len(entities) >= 2
        subwoofer_entities = [e for e in entities if isinstance(e, WiiMSubwooferSwitch)]
        bass_entities = [e for e in entities if isinstance(e, WiiMMainSpeakerBassSwitch)]
        assert len(subwoofer_entities) == 1
        assert len(bass_entities) == 1

    @pytest.mark.asyncio
    async def test_setup_waits_until_subwoofer_is_plugged(self, mock_hass, mock_config_entry, mock_coordinator):
        """Subwoofer and main speaker bass appear once a subwoofer is plugged in."""
        mock_hass.data["wiim"]["test_entry_id"]["coordinator"] = mock_coordinator
        mock_coordinator.player.client.capabilities["supports_trigger_out"] = False
        mock_coordinator.player.supports_subwoofer = True
        mock_coordinator.player.subwoofer_status = {"plugged": False, "status": False}
        listeners = _capture_listeners(mock_coordinator)

        entities = []

        def mock_add_entities(new_entities):
            entities.extend(new_entities)

        await async_setup_entry(mock_hass, mock_config_entry, mock_add_entities)

        assert not any(isinstance(entity, (WiiMSubwooferSwitch, WiiMMainSpeakerBassSwitch)) for entity in entities)
        mock_coordinator.player.subwoofer_status = {"plugged": True, "status": True}
        listeners[0]()
        assert len([entity for entity in entities if isinstance(entity, WiiMSubwooferSwitch)]) == 1
        assert len([entity for entity in entities if isinstance(entity, WiiMMainSpeakerBassSwitch)]) == 1

    @pytest.mark.asyncio
    async def test_setup_skips_entity_when_not_supported(self, mock_hass, mock_config_entry, mock_coordinator):
        """Test setup skips entity when device doesn't support subwoofer."""
        mock_hass.data["wiim"]["test_entry_id"]["coordinator"] = mock_coordinator
        mock_coordinator.player.client.capabilities["supports_trigger_out"] = False
        mock_coordinator.player.supports_subwoofer = False

        entities = []

        def mock_add_entities(new_entities):
            entities.extend(new_entities)

        await async_setup_entry(mock_hass, mock_config_entry, mock_add_entities)

        subwoofer_entities = [e for e in entities if isinstance(e, WiiMSubwooferSwitch)]
        assert len(subwoofer_entities) == 0


class TestSubwooferSwitchBasic:
    """Test basic subwoofer switch functionality."""

    def test_initialization(self, mock_coordinator, mock_config_entry):
        """Test subwoofer switch initialization."""
        entity = WiiMSubwooferSwitch(mock_coordinator, mock_config_entry)
        assert entity.unique_id == "test-uuid_subwoofer"
        assert entity.name == "Subwoofer"

    def test_icon(self, mock_coordinator, mock_config_entry):
        """Test icon property."""
        entity = WiiMSubwooferSwitch(mock_coordinator, mock_config_entry)
        assert entity.icon == "mdi:speaker"

    def test_has_entity_name(self, mock_coordinator, mock_config_entry):
        """Test has_entity_name property."""
        entity = WiiMSubwooferSwitch(mock_coordinator, mock_config_entry)
        assert entity._attr_has_entity_name is True


class TestSubwooferSwitchState:
    """Test subwoofer switch state."""

    def test_is_on_returns_cached_state(self, mock_coordinator, mock_config_entry):
        """Test is_on returns cached state."""
        entity = WiiMSubwooferSwitch(mock_coordinator, mock_config_entry)
        entity._is_on = True
        assert entity.is_on is True

        entity._is_on = False
        assert entity.is_on is False

    def test_is_on_returns_none_when_not_set(self, mock_coordinator, mock_config_entry):
        """Test is_on returns None when not initialized."""
        entity = WiiMSubwooferSwitch(mock_coordinator, mock_config_entry)
        assert entity.is_on is None

    def test_available_when_state_set(self, mock_coordinator, mock_config_entry):
        """Test available is True when state is set."""
        entity = WiiMSubwooferSwitch(mock_coordinator, mock_config_entry)
        entity._is_on = True
        assert entity.available is True

    def test_unavailable_when_state_none(self, mock_coordinator, mock_config_entry):
        """Test available is False when state is None."""
        entity = WiiMSubwooferSwitch(mock_coordinator, mock_config_entry)
        entity._is_on = None
        assert entity.available is False

    def test_unavailable_when_unplugged(self, mock_coordinator, mock_config_entry):
        """The switch stays, and is unavailable, while the subwoofer is unplugged."""
        entity = WiiMSubwooferSwitch(mock_coordinator, mock_config_entry)
        entity._is_on = True
        mock_coordinator.player.subwoofer_status = {"plugged": 0, "status": True}
        assert entity.available is False


class TestSubwooferSwitchControl:
    """Test subwoofer switch control methods."""

    @pytest.mark.asyncio
    async def test_turn_on(self, mock_coordinator, mock_config_entry):
        """Test turn on enables subwoofer."""
        entity = WiiMSubwooferSwitch(mock_coordinator, mock_config_entry)
        entity.async_write_ha_state = MagicMock()

        await entity.async_turn_on()

        mock_coordinator.player.set_subwoofer_enabled.assert_called_once_with(True)
        assert entity._is_on is True
        entity.async_write_ha_state.assert_called_once()

    @pytest.mark.asyncio
    async def test_turn_off(self, mock_coordinator, mock_config_entry):
        """Test turn off disables subwoofer."""
        entity = WiiMSubwooferSwitch(mock_coordinator, mock_config_entry)
        entity.async_write_ha_state = MagicMock()

        await entity.async_turn_off()

        mock_coordinator.player.set_subwoofer_enabled.assert_called_once_with(False)
        assert entity._is_on is False
        entity.async_write_ha_state.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_state_fetches_status(self, mock_coordinator, mock_config_entry):
        """Test _update_state fetches subwoofer status."""
        mock_coordinator.player.get_subwoofer_status = AsyncMock(return_value={"plugged": True, "status": True})
        entity = WiiMSubwooferSwitch(mock_coordinator, mock_config_entry)

        await entity._update_state()

        mock_coordinator.player.get_subwoofer_status.assert_called_once()
        assert entity._is_on is True

    @pytest.mark.asyncio
    async def test_update_state_fetches_model_status(self, mock_coordinator, mock_config_entry):
        """Test _update_state accepts current pywiim model return type."""
        mock_coordinator.player.get_subwoofer_status = AsyncMock(return_value=SimpleNamespace(enabled=True, plugged=True))
        entity = WiiMSubwooferSwitch(mock_coordinator, mock_config_entry)

        await entity._update_state()

        assert entity._is_on is True

    @pytest.mark.asyncio
    async def test_update_state_handles_error(self, mock_coordinator, mock_config_entry):
        """Test _update_state handles errors gracefully."""
        mock_coordinator.player.get_subwoofer_status = AsyncMock(side_effect=Exception("Connection error"))
        entity = WiiMSubwooferSwitch(mock_coordinator, mock_config_entry)
        entity._is_on = True  # Set initial state

        await entity._update_state()

        # Should not crash and should not change state on error
        assert entity._is_on is True

    def test_handle_coordinator_update_reads_cache_without_fetch(self, mock_coordinator, mock_config_entry):
        """Coordinator updates use cached subwoofer status without HTTP fetch."""
        mock_coordinator.player.subwoofer_status = {"plugged": True, "status": False, "level": 0}
        mock_coordinator.player.get_subwoofer_status = AsyncMock()
        entity = WiiMSubwooferSwitch(mock_coordinator, mock_config_entry)
        entity.async_write_ha_state = MagicMock()

        entity._handle_coordinator_update()

        assert entity._is_on is False
        mock_coordinator.player.get_subwoofer_status.assert_not_called()


# =============================================================================
# 12V trigger switch (WiiM Ultra / Pro / Pro Plus - pywiim 2.1.89+)
# =============================================================================


class TestTriggerOutSwitchSetup:
    """Test 12V trigger switch setup."""

    @pytest.mark.asyncio
    async def test_setup_creates_entity_when_trigger_supported(self, mock_hass, mock_config_entry, mock_coordinator):
        """Test setup creates 12V trigger entity when device supports it."""
        mock_hass.data["wiim"]["test_entry_id"]["coordinator"] = mock_coordinator
        mock_coordinator.player.client.capabilities["supports_trigger_out"] = True
        mock_coordinator.player.supports_subwoofer = False
        mock_coordinator.player.subwoofer_status = {}
        mock_coordinator.player.get_trigger_out_status = AsyncMock(return_value=False)
        mock_coordinator.player.set_trigger_out = AsyncMock()

        entities = []

        def mock_add_entities(new_entities):
            entities.extend(new_entities)

        await async_setup_entry(mock_hass, mock_config_entry, mock_add_entities)

        trigger_entities = [e for e in entities if isinstance(e, WiiMTriggerOutSwitch)]
        assert len(trigger_entities) == 1

    @pytest.mark.asyncio
    async def test_setup_skips_trigger_when_not_supported(self, mock_hass, mock_config_entry, mock_coordinator):
        """Test setup skips 12V trigger when device does not support it."""
        mock_hass.data["wiim"]["test_entry_id"]["coordinator"] = mock_coordinator
        mock_coordinator.player.client.capabilities["supports_trigger_out"] = False
        mock_coordinator.player.supports_subwoofer = False

        entities = []

        def mock_add_entities(new_entities):
            entities.extend(new_entities)

        await async_setup_entry(mock_hass, mock_config_entry, mock_add_entities)

        trigger_entities = [e for e in entities if isinstance(e, WiiMTriggerOutSwitch)]
        assert len(trigger_entities) == 0

    @pytest.mark.asyncio
    async def test_setup_handles_trigger_check_exception(self, mock_hass, mock_config_entry, mock_coordinator):
        """Test setup skips 12V trigger when client/capabilities are unavailable."""
        mock_hass.data["wiim"]["test_entry_id"]["coordinator"] = mock_coordinator
        mock_coordinator.player.supports_subwoofer = False
        mock_coordinator.player.client = None

        entities = []

        def mock_add_entities(new_entities):
            entities.extend(new_entities)

        await async_setup_entry(mock_hass, mock_config_entry, mock_add_entities)

        trigger_entities = [e for e in entities if isinstance(e, WiiMTriggerOutSwitch)]
        assert len(trigger_entities) == 0


class TestTriggerOutSwitchBasic:
    """Test basic 12V trigger switch functionality."""

    @pytest.fixture
    def trigger_coordinator(self, mock_coordinator):
        """Coordinator with 12V trigger support."""
        mock_coordinator.player.client.capabilities["supports_trigger_out"] = True
        mock_coordinator.player.get_trigger_out_status = AsyncMock(return_value=True)
        mock_coordinator.player.set_trigger_out = AsyncMock()
        return mock_coordinator

    def test_initialization(self, trigger_coordinator, mock_config_entry):
        """Test 12V trigger switch initialization."""
        entity = WiiMTriggerOutSwitch(trigger_coordinator, mock_config_entry)
        assert entity.unique_id == "test-uuid_trigger_out"
        assert entity.name == "12V trigger"
        assert entity.icon == "mdi:flash"

    def test_is_on_and_available(self, trigger_coordinator, mock_config_entry):
        """Test is_on and available."""
        entity = WiiMTriggerOutSwitch(trigger_coordinator, mock_config_entry)
        entity._is_on = True
        assert entity.is_on is True
        assert entity.available is True
        entity._is_on = None
        assert entity.available is False


class TestTriggerOutSwitchControl:
    """Test 12V trigger switch turn on/off."""

    @pytest.fixture
    def trigger_coordinator(self, mock_coordinator):
        """Coordinator with 12V trigger support."""
        mock_coordinator.player.client.capabilities["supports_trigger_out"] = True
        mock_coordinator.player.get_trigger_out_status = AsyncMock(return_value=False)
        mock_coordinator.player.set_trigger_out = AsyncMock()
        return mock_coordinator

    @pytest.mark.asyncio
    async def test_turn_on(self, trigger_coordinator, mock_config_entry):
        """Test turn on calls set_trigger_out(True)."""
        entity = WiiMTriggerOutSwitch(trigger_coordinator, mock_config_entry)
        entity.async_write_ha_state = MagicMock()

        await entity.async_turn_on()

        trigger_coordinator.player.set_trigger_out.assert_called_once_with(True)
        assert entity._is_on is True
        entity.async_write_ha_state.assert_called_once()

    @pytest.mark.asyncio
    async def test_turn_off(self, trigger_coordinator, mock_config_entry):
        """Test turn off calls set_trigger_out(False)."""
        entity = WiiMTriggerOutSwitch(trigger_coordinator, mock_config_entry)
        entity.async_write_ha_state = MagicMock()

        await entity.async_turn_off()

        trigger_coordinator.player.set_trigger_out.assert_called_once_with(False)
        assert entity._is_on is False
        entity.async_write_ha_state.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_state_from_status(self, trigger_coordinator, mock_config_entry):
        """Test _update_state fetches status from get_trigger_out_status."""
        trigger_coordinator.player.get_trigger_out_status = AsyncMock(return_value=True)
        entity = WiiMTriggerOutSwitch(trigger_coordinator, mock_config_entry)

        await entity._update_state()

        trigger_coordinator.player.get_trigger_out_status.assert_called_once()
        assert entity._is_on is True

    @pytest.mark.asyncio
    async def test_update_state_from_bool_status(self, trigger_coordinator, mock_config_entry):
        """Test _update_state accepts current pywiim bool return type."""
        trigger_coordinator.player.get_trigger_out_status = AsyncMock(return_value=True)
        entity = WiiMTriggerOutSwitch(trigger_coordinator, mock_config_entry)

        await entity._update_state()

        assert entity._is_on is True

    @pytest.mark.asyncio
    async def test_update_state_handles_error(self, trigger_coordinator, mock_config_entry):
        """Test _update_state handles errors gracefully."""
        trigger_coordinator.player.get_trigger_out_status = AsyncMock(side_effect=Exception("Connection error"))
        entity = WiiMTriggerOutSwitch(trigger_coordinator, mock_config_entry)
        entity._is_on = False

        await entity._update_state()

        assert entity._is_on is False

    @pytest.mark.asyncio
    async def test_update_state_uses_trigger_out_on_when_status_not_dict(self, trigger_coordinator, mock_config_entry):
        """Test _update_state uses player.trigger_out_on when status is not a dict."""
        trigger_coordinator.player.get_trigger_out_status = AsyncMock(return_value=None)
        trigger_coordinator.player.trigger_out_on = True
        entity = WiiMTriggerOutSwitch(trigger_coordinator, mock_config_entry)

        await entity._update_state()

        assert entity._is_on is True

    def test_handle_coordinator_update_reads_cache_without_fetch(self, trigger_coordinator, mock_config_entry):
        """Coordinator updates use cached trigger status without HTTP fetch."""
        trigger_coordinator.player.trigger_out_on = False
        trigger_coordinator.player.get_trigger_out_status = AsyncMock()
        entity = WiiMTriggerOutSwitch(trigger_coordinator, mock_config_entry)
        entity._is_on = True
        entity.async_write_ha_state = MagicMock()

        entity._handle_coordinator_update()

        assert entity._is_on is False
        trigger_coordinator.player.get_trigger_out_status.assert_not_called()


class TestMainSpeakerBassSwitch:
    """Test main speaker bass switch (issue #265)."""

    def test_initialization(self, mock_coordinator, mock_config_entry):
        """Test main speaker bass switch initialization."""
        entity = WiiMMainSpeakerBassSwitch(mock_coordinator, mock_config_entry)
        assert entity.unique_id == "test-uuid_main_speaker_bass"
        assert entity.name == "Main speaker bass"

    def test_is_on_from_cache(self, mock_coordinator, mock_config_entry):
        """Cached player.main_speaker_bass drives is_on."""
        mock_coordinator.player.main_speaker_bass = False
        entity = WiiMMainSpeakerBassSwitch(mock_coordinator, mock_config_entry)
        entity._update_state_from_cache()
        assert entity.is_on is False
        assert entity.available is True

    @pytest.mark.asyncio
    async def test_turn_on_calls_player(self, mock_coordinator, mock_config_entry):
        """Turning on sends bass to the main speakers."""
        entity = WiiMMainSpeakerBassSwitch(mock_coordinator, mock_config_entry)
        entity.async_write_ha_state = MagicMock()
        await entity.async_turn_on()
        mock_coordinator.player.set_main_speaker_bass.assert_called_once_with(True)
        assert entity.is_on is True

    @pytest.mark.asyncio
    async def test_turn_off_calls_player(self, mock_coordinator, mock_config_entry):
        """Turning off filters bass from the main speakers."""
        entity = WiiMMainSpeakerBassSwitch(mock_coordinator, mock_config_entry)
        entity.async_write_ha_state = MagicMock()
        await entity.async_turn_off()
        mock_coordinator.player.set_main_speaker_bass.assert_called_once_with(False)
        assert entity.is_on is False

    @pytest.mark.asyncio
    async def test_update_state_from_status(self, mock_coordinator, mock_config_entry):
        """Initial fetch uses inverted main_filter from subwoofer status."""
        mock_coordinator.player.get_subwoofer_status = AsyncMock(return_value={"main_filter": 1})
        entity = WiiMMainSpeakerBassSwitch(mock_coordinator, mock_config_entry)
        await entity._update_state()
        assert entity.is_on is False

    @pytest.mark.asyncio
    async def test_setup_skips_bass_when_subwoofer_unsupported(
        self, mock_hass, mock_config_entry, mock_coordinator
    ):
        """Main speaker bass is gated on supports_subwoofer only."""
        mock_hass.data["wiim"]["test_entry_id"]["coordinator"] = mock_coordinator
        mock_coordinator.player.supports_subwoofer = False
        mock_coordinator.player.client.capabilities["supports_trigger_out"] = False
        entities: list = []
        await async_setup_entry(mock_hass, mock_config_entry, entities.extend)
        assert [e for e in entities if isinstance(e, WiiMMainSpeakerBassSwitch)] == []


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


class TestNightModeSwitch:
    """Audio Pro night mode."""

    @pytest.mark.asyncio
    async def test_setup_creates_switch_when_supported(self, mock_hass, mock_config_entry, mock_coordinator):
        """Night mode is created from supports_mcu_eq, with no subwoofer required."""
        mock_hass.data["wiim"]["test_entry_id"]["coordinator"] = mock_coordinator
        mock_coordinator.player.supports_mcu_eq = True
        mock_coordinator.player.supports_subwoofer = False
        mock_coordinator.player.night_mode = False
        mock_coordinator.player.client.capabilities["supports_trigger_out"] = False

        entities = []
        await async_setup_entry(mock_hass, mock_config_entry, entities.extend)

        switches = [entity for entity in entities if isinstance(entity, WiiMNightModeSwitch)]
        assert len(switches) == 1
        assert switches[0].is_on is False
        assert switches[0].available is True

    def test_unavailable_until_reported(self, mock_coordinator, mock_config_entry):
        """A missing night-mode read leaves the switch unavailable."""
        mock_coordinator.player.supports_mcu_eq = True
        mock_coordinator.player.night_mode = None
        entity = WiiMNightModeSwitch(mock_coordinator, mock_config_entry)
        assert entity.available is False

    @pytest.mark.asyncio
    async def test_turn_on_and_off(self, mock_coordinator, mock_config_entry):
        """On and off write the MCU night-mode register."""
        mock_coordinator.player.supports_mcu_eq = True
        mock_coordinator.player.night_mode = False
        entity = WiiMNightModeSwitch(mock_coordinator, mock_config_entry)
        entity.async_write_ha_state = MagicMock()

        await entity.async_turn_on()
        mock_coordinator.player.set_night_mode.assert_called_with(True)
        await entity.async_turn_off()
        mock_coordinator.player.set_night_mode.assert_called_with(False)
