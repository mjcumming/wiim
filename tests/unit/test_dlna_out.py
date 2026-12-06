"""Unit tests for the DLNA Out switches (one per renderer the speaker lists)."""

from __future__ import annotations

import json
import logging
from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.config_entries import ConfigEntry
from homeassistant.exceptions import HomeAssistantError
from pywiim import DlnaRenderer
from pywiim.exceptions import WiiMConnectionError, WiiMError, WiiMRequestError

from custom_components.wiim.const import DOMAIN
from custom_components.wiim.diagnostics import async_get_device_diagnostics
from custom_components.wiim.switch import (
    WiiMDlnaOutToggleSwitch,
    WiiMDlnaOutSwitch,
    async_add_dlna_out_switches,
    async_setup_entry,
    dlna_renderers_by_id,
)

# Fake ids; real ones are not kept in the repo
RECEIVER_ID = "900000001"
PC_ID = "900000002"
TV_ID = "900000003"


def renderer(name: str, renderer_id: str, *, selected: bool = False) -> DlnaRenderer:
    return DlnaRenderer(id=renderer_id, name=name, type="Upnp", selected=selected)


def receiver(**kwargs) -> DlnaRenderer:
    return renderer("Living Room", RECEIVER_ID, **kwargs)


def pc(**kwargs) -> DlnaRenderer:
    return renderer("OFFICE-PC", PC_ID, **kwargs)


def tv(**kwargs) -> DlnaRenderer:
    return renderer("[TV]Bedroom", TV_ID, **kwargs)


@pytest.fixture
def config_entry():
    entry = MagicMock(spec=ConfigEntry)
    entry.entry_id = "test_entry_id"
    entry.unique_id = "test-uuid"
    entry.title = "Test WiiM"
    entry.data = {"host": "192.168.1.100"}
    entry.options = {}
    return entry


@pytest.fixture
def coordinator():
    coordinator = MagicMock()
    coordinator.last_update_success = True
    player = MagicMock()
    player.host = "192.168.1.100"
    player.name = "Test WiiM"
    player.supports_subwoofer = False
    player.supports_dlna_out = True
    player.client.capabilities = {"supports_dlna_out": True}
    player.dlna_out_enabled = True
    player.dlna_renderers = (receiver(), pc())
    player.enable_dlna_renderer = AsyncMock()
    player.disable_dlna_renderer = AsyncMock()
    player.set_dlna_out_enabled = AsyncMock()
    coordinator.player = player
    return coordinator


def set_capability(coordinator, flag) -> None:
    """Set the pywiim capability the way Player reports it: only True is support."""
    coordinator.player.client.capabilities = {"supports_dlna_out": flag}
    coordinator.player.supports_dlna_out = flag is True
    if flag is False:
        coordinator.player.dlna_out_enabled = None
        coordinator.player.dlna_renderers = None


def created(add: MagicMock) -> list[WiiMDlnaOutSwitch]:
    return [e for call in add.call_args_list for e in call.args[0] if isinstance(e, WiiMDlnaOutSwitch)]


def toggles(add: MagicMock) -> list[WiiMDlnaOutToggleSwitch]:
    return [e for call in add.call_args_list for e in call.args[0] if isinstance(e, WiiMDlnaOutToggleSwitch)]


def names(add: MagicMock) -> list[str]:
    return [entity.name for entity in created(add)]


def run_update(coordinator) -> None:
    """Call the coordinator listener the platform registered."""
    coordinator.async_add_listener.call_args.args[0]()


def switch_for(coordinator, config_entry, target: DlnaRenderer | None = None) -> WiiMDlnaOutSwitch:
    entity = WiiMDlnaOutSwitch(coordinator, config_entry, target or receiver())
    entity.async_write_ha_state = MagicMock()
    return entity


def update(entity: WiiMDlnaOutSwitch) -> None:
    """Deliver a coordinator update to one switch."""
    entity._handle_coordinator_update()


# ------------------------------------------------------------------ creation


def test_one_switch_per_listed_renderer(coordinator, config_entry):
    add = MagicMock()

    async_add_dlna_out_switches(coordinator, config_entry, add)

    assert names(add) == ["DLNA Out Living Room", "DLNA Out OFFICE-PC"]


def test_unsupported_speaker_gets_no_switch_and_no_listener(coordinator, config_entry):
    set_capability(coordinator, False)
    add = MagicMock()

    async_add_dlna_out_switches(coordinator, config_entry, add)

    assert created(add) == []
    coordinator.async_add_listener.assert_not_called()


def test_missing_capability_key_is_unsupported(coordinator, config_entry):
    coordinator.player.client.capabilities = {}
    add = MagicMock()

    async_add_dlna_out_switches(coordinator, config_entry, add)

    assert created(add) == []
    coordinator.async_add_listener.assert_not_called()


def test_speaker_without_client_gets_nothing(coordinator, config_entry):
    coordinator.player.client = None
    add = MagicMock()

    async_add_dlna_out_switches(coordinator, config_entry, add)

    assert created(add) == []
    coordinator.async_add_listener.assert_not_called()


def test_inconclusive_probe_waits_for_pywiim(coordinator, config_entry):
    """None means pywiim may still set True on the first good list read."""
    set_capability(coordinator, None)
    add = MagicMock()

    async_add_dlna_out_switches(coordinator, config_entry, add)
    assert created(add) == []
    coordinator.async_add_listener.assert_called_once()

    set_capability(coordinator, True)
    run_update(coordinator)

    assert names(add) == ["DLNA Out Living Room", "DLNA Out OFFICE-PC"]


def test_renderer_listed_later_gets_a_switch_without_a_restart(coordinator, config_entry):
    add = MagicMock()
    async_add_dlna_out_switches(coordinator, config_entry, add)

    coordinator.player.dlna_renderers = (receiver(), pc(), tv())
    run_update(coordinator)
    run_update(coordinator)

    assert names(add) == ["DLNA Out Living Room", "DLNA Out OFFICE-PC", "DLNA Out [TV]Bedroom"]


def test_nothing_is_added_when_nothing_is_new(coordinator, config_entry):
    add = MagicMock()
    async_add_dlna_out_switches(coordinator, config_entry, add)

    run_update(coordinator)

    assert add.call_count == 1


def test_no_renderers_yet(coordinator, config_entry):
    coordinator.player.dlna_renderers = None
    add = MagicMock()

    async_add_dlna_out_switches(coordinator, config_entry, add)

    assert created(add) == []


def test_listener_is_removed_on_unload(coordinator, config_entry):
    async_add_dlna_out_switches(coordinator, config_entry, MagicMock())

    config_entry.async_on_unload.assert_called_once_with(coordinator.async_add_listener.return_value)


@pytest.mark.asyncio
async def test_switch_platform_adds_the_switches(coordinator, config_entry):
    hass = MagicMock()
    hass.data = {DOMAIN: {config_entry.entry_id: {"coordinator": coordinator}}}
    add = MagicMock()

    await async_setup_entry(hass, config_entry, add)

    assert names(add) == ["DLNA Out Living Room", "DLNA Out OFFICE-PC"]


# ------------------------------------------------------- names and ids


def test_renderer_without_a_name_gets_a_plain_switch(coordinator, config_entry):
    coordinator.player.dlna_renderers = (receiver(), renderer("", PC_ID))
    add = MagicMock()

    async_add_dlna_out_switches(coordinator, config_entry, add)

    assert names(add) == ["DLNA Out Living Room", "DLNA Out renderer"]


def test_two_renderers_with_one_name_are_two_switches(coordinator, config_entry, caplog):
    coordinator.player.dlna_renderers = (renderer("TV", PC_ID, selected=True), renderer("TV", TV_ID))
    add = MagicMock()

    with caplog.at_level(logging.WARNING, logger="custom_components.wiim.switch"):
        async_add_dlna_out_switches(coordinator, config_entry, add)

    first, second = created(add)
    assert names(add) == ["DLNA Out TV", "DLNA Out TV"]
    assert first.unique_id != second.unique_id
    assert (first.is_on, second.is_on) == (True, False)
    assert not [record for record in caplog.records if record.levelno >= logging.WARNING]


def test_renderer_without_an_id_gets_no_switch(coordinator, config_entry):
    coordinator.player.dlna_renderers = (receiver(), renderer("No id", ""))
    add = MagicMock()

    async_add_dlna_out_switches(coordinator, config_entry, add)

    assert names(add) == ["DLNA Out Living Room"]


def test_renderers_by_id(coordinator):
    coordinator.player.dlna_renderers = (receiver(), renderer("", PC_ID), renderer("No id", ""))

    assert dlna_renderers_by_id(coordinator.player) == {RECEIVER_ID: receiver(), PC_ID: renderer("", PC_ID)}


@pytest.mark.parametrize("renderers", [None, ()])
def test_renderers_by_id_when_nothing_is_listed(coordinator, renderers):
    coordinator.player.dlna_renderers = renderers

    assert dlna_renderers_by_id(coordinator.player) == {}


def test_renderers_by_id_on_an_unsupported_speaker(coordinator):
    coordinator.player.supports_dlna_out = False

    assert dlna_renderers_by_id(coordinator.player) == {}


# -------------------------------------------------------------- the entity


def test_entity_basics(coordinator, config_entry):
    entity = switch_for(coordinator, config_entry)

    assert entity.unique_id == f"test-uuid_dlna_out_{RECEIVER_ID}"
    assert entity.name == "DLNA Out Living Room"
    assert entity.has_entity_name is True
    assert entity.icon == "mdi:dlna"
    assert entity.entity_category is None
    assert entity.extra_state_attributes is None


def test_unique_id_uses_host_when_entry_has_no_unique_id(coordinator, config_entry):
    config_entry.unique_id = None

    assert switch_for(coordinator, config_entry).unique_id == f"192.168.1.100_dlna_out_{RECEIVER_ID}"


def test_switch_is_on_the_speaker_device(coordinator, config_entry):
    player = coordinator.player
    player.model_name = "WiiM Pro Plus"
    player.model = "WiiM_Pro_Plus"
    player.firmware = "Linkplay.4.8.833841"
    player.device_info = None
    player.eth_mac_address = None
    player.client.discovered_endpoint = None

    assert switch_for(coordinator, config_entry).device_info["identifiers"] == {(DOMAIN, "test-uuid")}


def test_state_follows_selected(coordinator, config_entry):
    entity = switch_for(coordinator, config_entry)
    assert entity.is_on is False

    coordinator.player.dlna_renderers = (receiver(selected=True), pc())

    assert entity.is_on is True


def test_several_renderers_can_be_on_at_once(coordinator, config_entry):
    coordinator.player.dlna_renderers = (receiver(selected=True), pc(selected=True), tv())

    states = [switch_for(coordinator, config_entry, target).is_on for target in (receiver(), pc(), tv())]

    assert states == [True, True, False]


# ------------------------------------------------------------ availability


def test_absent_renderer_is_unavailable_and_comes_back(coordinator, config_entry):
    coordinator.player.dlna_renderers = (receiver(), tv())
    entity = switch_for(coordinator, config_entry, tv())
    assert entity.available is True

    coordinator.player.dlna_renderers = (receiver(),)
    assert entity.available is False
    assert entity.is_on is None

    coordinator.player.dlna_renderers = (receiver(), tv(selected=True))
    assert entity.available is True
    assert entity.is_on is True


def test_unavailable_while_dlna_out_is_off_in_the_app(coordinator, config_entry):
    entity = switch_for(coordinator, config_entry)

    coordinator.player.dlna_out_enabled = False
    coordinator.player.dlna_renderers = ()

    assert entity.available is False


def test_toggle_off_wins_over_a_stale_list(coordinator, config_entry):
    entity = switch_for(coordinator, config_entry)

    coordinator.player.dlna_out_enabled = False

    assert entity.available is False


def test_unavailable_before_the_first_read(coordinator, config_entry):
    entity = switch_for(coordinator, config_entry)

    coordinator.player.dlna_out_enabled = None
    coordinator.player.dlna_renderers = None

    assert entity.available is False


def test_unavailable_while_the_speaker_is_offline(coordinator, config_entry):
    entity = switch_for(coordinator, config_entry)

    coordinator.last_update_success = False

    assert entity.available is False


def test_unavailable_when_support_is_gone(coordinator, config_entry):
    entity = switch_for(coordinator, config_entry)

    set_capability(coordinator, False)

    assert entity.available is False


# ------------------------------------------------------------- on and off


@pytest.mark.asyncio
async def test_turn_on_enables_the_renderer(coordinator, config_entry):
    await switch_for(coordinator, config_entry).async_turn_on()

    coordinator.player.enable_dlna_renderer.assert_awaited_once_with(RECEIVER_ID)
    coordinator.player.disable_dlna_renderer.assert_not_awaited()


@pytest.mark.asyncio
async def test_turn_off_disables_the_renderer(coordinator, config_entry):
    coordinator.player.dlna_renderers = (receiver(selected=True), pc(selected=True))

    await switch_for(coordinator, config_entry, pc()).async_turn_off()

    coordinator.player.disable_dlna_renderer.assert_awaited_once_with(PC_ID)
    coordinator.player.enable_dlna_renderer.assert_not_awaited()


def test_a_renamed_renderer_keeps_its_switch_with_the_new_name(coordinator, config_entry):
    add = MagicMock()
    async_add_dlna_out_switches(coordinator, config_entry, add)
    entity = created(add)[0]
    entity.async_write_ha_state = MagicMock()

    coordinator.player.dlna_renderers = (renderer("[TV] Living Room", RECEIVER_ID, selected=True), pc())
    run_update(coordinator)
    update(entity)

    assert len(created(add)) == 2
    assert entity.name == "DLNA Out [TV] Living Room"
    assert entity.unique_id == f"test-uuid_dlna_out_{RECEIVER_ID}"
    assert entity.available is True
    assert entity.is_on is True
    entity.async_write_ha_state.assert_called_once()


def test_renamed_to_an_empty_name(coordinator, config_entry):
    entity = switch_for(coordinator, config_entry)

    coordinator.player.dlna_renderers = (renderer("", RECEIVER_ID), pc())
    update(entity)

    assert entity.name == "DLNA Out renderer"


def test_renderer_without_a_name_does_not_take_the_toggle_name(coordinator, config_entry):
    nameless = WiiMDlnaOutSwitch(coordinator, config_entry, renderer("", RECEIVER_ID))

    assert nameless.name == "DLNA Out renderer"
    assert nameless.name != toggle_for(coordinator, config_entry).name


def test_last_known_name_is_kept_while_the_renderer_is_not_listed(coordinator, config_entry):
    entity = switch_for(coordinator, config_entry)
    coordinator.player.dlna_renderers = (renderer("Denon", RECEIVER_ID), pc())
    update(entity)

    coordinator.player.dlna_renderers = (pc(),)
    update(entity)

    assert entity.available is False
    assert entity.name == "DLNA Out Denon"


@pytest.mark.asyncio
async def test_a_new_id_is_a_new_switch_and_the_old_one_is_unavailable(coordinator, config_entry):
    """Seen once on a Pro Plus, cause unknown: the speaker gave a renderer a new id."""
    add = MagicMock()
    async_add_dlna_out_switches(coordinator, config_entry, add)
    old = created(add)[0]

    coordinator.player.dlna_renderers = (renderer("Living Room", "900000004"), pc())
    run_update(coordinator)

    assert names(add) == ["DLNA Out Living Room", "DLNA Out OFFICE-PC", "DLNA Out Living Room"]
    new = created(add)[2]
    assert old.available is False
    assert old.is_on is None
    assert new.available is True
    assert new.unique_id == "test-uuid_dlna_out_900000004"

    await new.async_turn_on()
    coordinator.player.enable_dlna_renderer.assert_awaited_once_with("900000004")
    with pytest.raises(HomeAssistantError, match="not listed"):
        await old.async_turn_on()
    coordinator.player.enable_dlna_renderer.assert_awaited_once()


@pytest.mark.asyncio
async def test_commands_use_the_switch_id_and_the_current_name(coordinator, config_entry):
    entity = switch_for(coordinator, config_entry)
    coordinator.player.dlna_renderers = (renderer("Denon", RECEIVER_ID), pc())
    coordinator.player.enable_dlna_renderer.side_effect = WiiMConnectionError("Cannot connect")

    with pytest.raises(HomeAssistantError, match="cast to Denon"):
        await entity.async_turn_on()

    coordinator.player.enable_dlna_renderer.assert_awaited_once_with(RECEIVER_ID)


@pytest.mark.asyncio
async def test_error_text_for_a_renderer_without_a_name(coordinator, config_entry):
    coordinator.player.dlna_renderers = (renderer("", RECEIVER_ID),)
    coordinator.player.disable_dlna_renderer.side_effect = WiiMConnectionError("Cannot connect")

    with pytest.raises(HomeAssistantError, match="stop casting to the DLNA renderer"):
        await switch_for(coordinator, config_entry, renderer("", RECEIVER_ID)).async_turn_off()


@pytest.mark.asyncio
@pytest.mark.parametrize("method", ["async_turn_on", "async_turn_off"])
async def test_renderer_not_listed_is_an_error_and_sends_nothing(coordinator, config_entry, method):
    entity = switch_for(coordinator, config_entry, tv())

    with pytest.raises(HomeAssistantError, match="not listed"):
        await getattr(entity, method)()

    coordinator.player.enable_dlna_renderer.assert_not_awaited()
    coordinator.player.disable_dlna_renderer.assert_not_awaited()


@pytest.mark.asyncio
async def test_dlna_out_turned_off_in_the_app_is_a_readable_error(coordinator, config_entry):
    coordinator.player.enable_dlna_renderer.side_effect = WiiMRequestError(
        "DLNA Out is turned off (DLNA Out enable answered Failed)"
    )

    with pytest.raises(HomeAssistantError, match=r"Failed to cast to Living Room: DLNA Out is turned off \("):
        await switch_for(coordinator, config_entry).async_turn_on()


@pytest.mark.asyncio
async def test_rejected_command_is_a_home_assistant_error(coordinator, config_entry):
    coordinator.player.disable_dlna_renderer.side_effect = WiiMRequestError(
        "DLNA Out disable was not accepted by the device (code -1)"
    )

    with pytest.raises(HomeAssistantError, match=r"code -1"):
        await switch_for(coordinator, config_entry).async_turn_off()


@pytest.mark.asyncio
async def test_unreachable_speaker_is_a_home_assistant_error(coordinator, config_entry):
    coordinator.player.enable_dlna_renderer.side_effect = WiiMConnectionError("Cannot connect")

    with pytest.raises(HomeAssistantError, match="device unreachable"):
        await switch_for(coordinator, config_entry).async_turn_on()


@pytest.mark.asyncio
async def test_unsupported_speaker_error_is_a_home_assistant_error(coordinator, config_entry):
    coordinator.player.enable_dlna_renderer.side_effect = WiiMError("DLNA Out is not supported on this device")

    with pytest.raises(HomeAssistantError, match="not supported"):
        await switch_for(coordinator, config_entry).async_turn_on()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("method", "player_method"),
    [("async_turn_on", "enable_dlna_renderer"), ("async_turn_off", "disable_dlna_renderer")],
)
async def test_id_pywiim_refuses_is_a_home_assistant_error(coordinator, config_entry, method, player_method):
    getattr(coordinator.player, player_method).side_effect = ValueError("DLNA renderer id must be 1-64 characters")

    with pytest.raises(HomeAssistantError, match="cannot be used") as excinfo:
        await getattr(switch_for(coordinator, config_entry), method)()

    assert isinstance(excinfo.value.__cause__, ValueError)


# ------------------------------------------- the DLNA Out switch (the toggle)


def toggle_for(coordinator, config_entry) -> WiiMDlnaOutToggleSwitch:
    return WiiMDlnaOutToggleSwitch(coordinator, config_entry)


def test_toggle_is_added_once_with_the_renderers(coordinator, config_entry):
    add = MagicMock()

    async_add_dlna_out_switches(coordinator, config_entry, add)
    coordinator.player.dlna_renderers = (receiver(), pc(), tv())
    run_update(coordinator)
    run_update(coordinator)

    assert len(toggles(add)) == 1
    assert add.call_args_list[0].args[0][0] is toggles(add)[0]


def test_toggle_is_added_when_no_renderer_is_listed(coordinator, config_entry):
    coordinator.player.dlna_renderers = ()
    coordinator.player.dlna_out_enabled = False
    add = MagicMock()

    async_add_dlna_out_switches(coordinator, config_entry, add)

    assert len(toggles(add)) == 1
    assert created(add) == []


@pytest.mark.parametrize("capabilities", [{"supports_dlna_out": False}, {}])
def test_toggle_is_not_added_on_an_unsupported_speaker(coordinator, config_entry, capabilities):
    coordinator.player.client.capabilities = capabilities
    coordinator.player.supports_dlna_out = False
    add = MagicMock()

    async_add_dlna_out_switches(coordinator, config_entry, add)

    assert toggles(add) == []


def test_toggle_waits_for_an_inconclusive_probe(coordinator, config_entry):
    set_capability(coordinator, None)
    add = MagicMock()

    async_add_dlna_out_switches(coordinator, config_entry, add)
    assert toggles(add) == []

    set_capability(coordinator, True)
    run_update(coordinator)
    run_update(coordinator)

    assert len(toggles(add)) == 1


def test_toggle_basics(coordinator, config_entry):
    entity = toggle_for(coordinator, config_entry)

    assert entity.unique_id == "test-uuid_enable_dlna_out"
    assert entity.name == "DLNA Out"
    assert entity.has_entity_name is True
    assert entity.icon == "mdi:dlna"
    assert entity.icon == switch_for(coordinator, config_entry).icon
    assert entity.entity_category is None
    assert entity.extra_state_attributes is None


def test_toggle_unique_id_cannot_collide_with_a_renderer(coordinator, config_entry):
    """A renderer whose id is the word "enabled" still gets a different unique id."""
    odd = switch_for(coordinator, config_entry, renderer("Odd", "enabled"))

    assert odd.unique_id != toggle_for(coordinator, config_entry).unique_id


@pytest.mark.parametrize(("enabled", "expected"), [(True, True), (False, False)])
def test_toggle_state_follows_dlna_out_enabled(coordinator, config_entry, enabled, expected):
    coordinator.player.dlna_out_enabled = enabled
    entity = toggle_for(coordinator, config_entry)

    assert entity.is_on is expected
    assert entity.available is True


def test_toggle_is_unavailable_before_the_first_read(coordinator, config_entry):
    coordinator.player.dlna_out_enabled = None

    assert toggle_for(coordinator, config_entry).available is False


def test_toggle_is_unavailable_while_the_speaker_is_offline(coordinator, config_entry):
    coordinator.last_update_success = False

    assert toggle_for(coordinator, config_entry).available is False


@pytest.mark.asyncio
@pytest.mark.parametrize(("method", "value"), [("async_turn_on", True), ("async_turn_off", False)])
async def test_toggle_calls_pywiim(coordinator, config_entry, method, value):
    await getattr(toggle_for(coordinator, config_entry), method)()

    coordinator.player.set_dlna_out_enabled.assert_awaited_once_with(value)


@pytest.mark.asyncio
async def test_toggle_rejected_command_is_a_home_assistant_error(coordinator, config_entry):
    coordinator.player.set_dlna_out_enabled.side_effect = WiiMRequestError(
        "DLNA Out could not be turned on (reply 'Failed')"
    )

    with pytest.raises(HomeAssistantError, match="Failed to enable casting: DLNA Out could not be turned on"):
        await toggle_for(coordinator, config_entry).async_turn_on()


@pytest.mark.asyncio
async def test_toggle_unreachable_speaker_is_a_home_assistant_error(coordinator, config_entry):
    coordinator.player.set_dlna_out_enabled.side_effect = WiiMConnectionError("Cannot connect")

    with pytest.raises(HomeAssistantError, match="^disable casting on DLNA Out: device unreachable$"):
        await toggle_for(coordinator, config_entry).async_turn_off()

    with pytest.raises(HomeAssistantError, match="^enable casting on DLNA Out: device unreachable$"):
        await toggle_for(coordinator, config_entry).async_turn_on()


def test_renderer_switches_follow_the_toggle_off_and_on(coordinator, config_entry):
    """Off: every renderer switch is unavailable. On: each returns when its id is listed again."""
    coordinator.player.dlna_renderers = (receiver(selected=True), pc())
    toggle = toggle_for(coordinator, config_entry)
    living_room = switch_for(coordinator, config_entry)
    office = switch_for(coordinator, config_entry, pc())

    coordinator.player.dlna_out_enabled = False  # pywiim after an accepted "off"
    coordinator.player.dlna_renderers = ()
    assert toggle.is_on is False
    assert (living_room.available, office.available) == (False, False)

    coordinator.player.dlna_out_enabled = True  # right after "on": nothing is listed yet
    assert toggle.is_on is True
    assert (living_room.available, office.available) == (False, False)

    coordinator.player.dlna_renderers = (receiver(selected=True), pc())  # the speaker resumed casting
    assert (living_room.available, office.available) == (True, True)
    assert (living_room.is_on, office.is_on) == (True, False)


# ---------------------------------------------------- a real entity platform


@pytest.mark.asyncio
async def test_switches_register_with_their_names(hass, coordinator, config_entry):
    from homeassistant.helpers import entity_registry as er
    from pytest_homeassistant_custom_component.common import MockConfigEntry, MockEntityPlatform

    player = coordinator.player
    player.model_name = "WiiM Pro Plus"
    player.model = "WiiM_Pro_Plus"
    player.firmware = "Linkplay.4.8.833841"
    player.device_info = None
    player.eth_mac_address = None
    player.client.discovered_endpoint = None
    player.dlna_renderers = (receiver(selected=True), pc(), tv())

    entry = MockConfigEntry(domain=DOMAIN, unique_id="test-uuid", title="Test WiiM")
    entry.add_to_hass(hass)
    platform = MockEntityPlatform(hass, domain="switch", platform_name=DOMAIN)
    platform.config_entry = entry
    await platform.async_add_entities(
        [
            WiiMDlnaOutToggleSwitch(coordinator, config_entry),
            *[WiiMDlnaOutSwitch(coordinator, config_entry, target) for target in (receiver(), pc(), tv())],
        ]
    )

    registry = er.async_get(hass)
    entities = {entry.unique_id: (entry.entity_id, entry.original_name) for entry in registry.entities.values()}
    assert entities == {
        f"test-uuid_dlna_out_{RECEIVER_ID}": ("switch.test_wiim_dlna_out_living_room", "DLNA Out Living Room"),
        f"test-uuid_dlna_out_{PC_ID}": ("switch.test_wiim_dlna_out_office_pc", "DLNA Out OFFICE-PC"),
        "test-uuid_enable_dlna_out": ("switch.test_wiim_dlna_out", "DLNA Out"),
        f"test-uuid_dlna_out_{TV_ID}": ("switch.test_wiim_dlna_out_tv_bedroom", "DLNA Out [TV]Bedroom"),
    }
    assert hass.states.get("switch.test_wiim_dlna_out_living_room").state == "on"
    assert hass.states.get("switch.test_wiim_dlna_out_office_pc").state == "off"
    assert hass.states.get("switch.test_wiim_dlna_out").state == "on"


# --------------------------------------------------------------- diagnostics


def diagnostics_player(renderers, *, enabled=True):
    player = MagicMock()
    player.supports_dlna_out = True
    player.dlna_out_enabled = enabled
    player.dlna_renderers = renderers
    player.is_audio_cast_active = any(r.selected for r in renderers or ())
    player.supports_ble_remote = False
    player.device_info = None
    player.client.capabilities = {"supports_dlna_out": True}
    return player


async def diagnostics_for(hass, config_entry, player):
    coordinator = MagicMock()
    coordinator.player = player
    coordinator.last_update_success = True
    hass.data = {DOMAIN: {config_entry.entry_id: {"coordinator": coordinator}}}
    device = MagicMock()
    device.id = "device-id"
    device.identifiers = {(DOMAIN, "test-uuid")}
    return await async_get_device_diagnostics(hass, config_entry, device)


@pytest.mark.asyncio
async def test_diagnostics_dlna_out_section_masks_ids(hass, config_entry):
    player = diagnostics_player((receiver(selected=True), pc()))

    result = await diagnostics_for(hass, config_entry, player)

    assert result["dlna_out"] == {
        "supported": True,
        "enabled": True,
        "audio_cast_active": True,
        "renderers": [
            {"id": "XXXXXXXXX", "name": "Living Room", "type": "Upnp", "selected": True},
            {"id": "XXXXXXXXX", "name": "OFFICE-PC", "type": "Upnp", "selected": False},
        ],
    }
    assert result["capabilities"]["supports_dlna_out"] is True
    dumped = json.dumps(result, default=str)
    assert RECEIVER_ID not in dumped
    assert PC_ID not in dumped


@pytest.mark.asyncio
async def test_diagnostics_dlna_out_turned_off_in_the_app(hass, config_entry):
    result = await diagnostics_for(hass, config_entry, diagnostics_player((), enabled=False))

    assert result["dlna_out"] == {"supported": True, "enabled": False, "audio_cast_active": False, "renderers": []}


@pytest.mark.asyncio
async def test_diagnostics_dlna_out_not_read_yet(hass, config_entry):
    result = await diagnostics_for(hass, config_entry, diagnostics_player(None, enabled=None))

    assert result["dlna_out"] == {"supported": True, "enabled": None, "audio_cast_active": False, "renderers": None}


@pytest.mark.asyncio
async def test_diagnostics_dlna_out_unsupported(hass, config_entry):
    player = diagnostics_player(None, enabled=None)
    player.supports_dlna_out = False
    player.client.capabilities = {"supports_dlna_out": False}

    result = await diagnostics_for(hass, config_entry, player)

    assert result["dlna_out"] == {"supported": False}
    assert result["capabilities"]["supports_dlna_out"] is False


@pytest.mark.asyncio
async def test_diagnostics_dlna_out_error_does_not_break_diagnostics(hass, config_entry):
    player = diagnostics_player((receiver(),))
    type(player).dlna_renderers = property(lambda self: (_ for _ in ()).throw(RuntimeError(RECEIVER_ID)))

    result = await diagnostics_for(hass, config_entry, player)

    assert result["dlna_out"] == {"error": "RuntimeError"}
    assert "device_info" in result
    assert RECEIVER_ID not in json.dumps(result, default=str)
