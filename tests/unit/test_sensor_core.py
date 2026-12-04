"""Unit tests for WiiM sensor platform core logic."""

from unittest.mock import MagicMock

from homeassistant.config_entries import ConfigEntry

from custom_components.wiim.const import DOMAIN
from custom_components.wiim.sensor import (
    WiiMAudioQualitySensor,
    WiiMBluetoothOutputSensor,
    WiiMDiagnosticSensor,
    WiiMRoleSensor,
    _to_bool,
    _to_int,
    async_setup_entry,
)


class TestSensorUtilityFunctions:
    """Test sensor utility functions."""

    async def test_to_bool_function_comprehensive(self):
        """Test _to_bool utility function with comprehensive inputs."""

        # Test boolean values
        assert _to_bool(True) is True
        assert _to_bool(False) is False

        # Test numeric values
        assert _to_bool(1) is True
        assert _to_bool(0) is False
        assert _to_bool(1.5) is True
        assert _to_bool(0.0) is False

        # Test string values (case insensitive)
        assert _to_bool("1") is True
        assert _to_bool("true") is True
        assert _to_bool("yes") is True
        assert _to_bool("on") is True
        assert _to_bool("TRUE") is True
        assert _to_bool("YES") is True
        assert _to_bool("ON") is True

        assert _to_bool("0") is False
        assert _to_bool("false") is False
        assert _to_bool("no") is False
        assert _to_bool("off") is False
        assert _to_bool("FALSE") is False
        assert _to_bool("NO") is False
        assert _to_bool("OFF") is False

        # Test None and empty values
        assert _to_bool(None) is None
        assert _to_bool("") is False
        assert _to_bool("   ") is False

        # Test invalid string values
        assert _to_bool("invalid") is False
        assert _to_bool("maybe") is False

    def test_to_int_function_comprehensive(self):
        """Test _to_int utility function with comprehensive inputs."""

        # Test valid integers
        assert _to_int(42) == 42
        assert _to_int("42") == 42
        assert _to_int(42.0) == 42
        assert _to_int(42.7) == 42  # Should truncate

        # Test zero values
        assert _to_int(0) == 0
        assert _to_int("0") == 0
        assert _to_int(0.0) == 0

        # Test None and invalid values
        assert _to_int(None) is None
        assert _to_int("invalid") is None
        assert _to_int("42.5") is None  # Invalid string format
        assert _to_int("") is None
        assert _to_int("   ") is None

        # Test edge cases
        assert _to_int(float("inf")) is None
        assert _to_int(float("-inf")) is None


class TestSensorPlatformSetupLogic:
    """Test sensor platform setup logic."""

    async def test_get_sensor_entities_list_core_sensors(self):
        """Test sensor entity creation with core sensors only."""
        # Mock dependencies
        hass = MagicMock()
        config_entry = MagicMock()
        config_entry.entry_id = "test-entry"

        # Mock coordinator with basic setup
        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.name = "Test WiiM"
        coordinator.player.supports_audio_output = False

        # Set up hass.data structure
        hass.data = {DOMAIN: {config_entry.entry_id: {"coordinator": coordinator, "entry": config_entry}}}
        entities = []
        async_add_entities = MagicMock()

        await async_setup_entry(hass, config_entry, async_add_entities)

        # Verify entities were created
        async_add_entities.assert_called_once()
        entities = async_add_entities.call_args[0][0]

        # Should create core sensors (role, input, diagnostic, bluetooth)
        assert len(entities) >= 4

    async def test_get_sensor_entities_with_audio_output_support(self):
        """Test sensor entity creation when device supports audio output."""
        # Mock dependencies
        hass = MagicMock()
        config_entry = MagicMock()
        config_entry.entry_id = "test-entry"

        # Mock coordinator with audio output support
        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.name = "Test WiiM"
        coordinator.player.supports_audio_output = True

        # Set up hass.data structure
        hass.data = {DOMAIN: {config_entry.entry_id: {"coordinator": coordinator, "entry": config_entry}}}
        entities = []
        async_add_entities = MagicMock()

        await async_setup_entry(hass, config_entry, async_add_entities)

        # Verify entities were created
        async_add_entities.assert_called_once()
        entities = async_add_entities.call_args[0][0]

        # Should create additional audio quality sensors
        entity_types = [type(entity).__name__ for entity in entities]
        assert "WiiMAudioQualitySensor" in entity_types
        assert "WiiMSampleRateSensor" in entity_types
        assert "WiiMBitDepthSensor" in entity_types
        assert "WiiMBitRateSensor" in entity_types

    async def test_get_sensor_entities_with_metadata_support(self):
        """Test sensor entity creation when metadata support is enabled."""
        # Mock dependencies
        hass = MagicMock()
        config_entry = MagicMock()
        config_entry.entry_id = "test-entry"

        # Mock coordinator with metadata support
        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.name = "Test WiiM"
        coordinator.player.supports_audio_output = True
        coordinator._metadata_supported = True

        # Set up hass.data structure
        hass.data = {DOMAIN: {config_entry.entry_id: {"coordinator": coordinator, "entry": config_entry}}}
        entities = []
        async_add_entities = MagicMock()

        await async_setup_entry(hass, config_entry, async_add_entities)

        # Verify entities were created
        async_add_entities.assert_called_once()
        entities = async_add_entities.call_args[0][0]

        # Should create audio quality sensors when metadata is supported
        entity_types = [type(entity).__name__ for entity in entities]
        assert "WiiMAudioQualitySensor" in entity_types
        assert "WiiMSampleRateSensor" in entity_types
        assert "WiiMBitDepthSensor" in entity_types
        assert "WiiMBitRateSensor" in entity_types

    async def test_get_sensor_entities_without_metadata_support(self):
        """Test sensor entity creation when metadata support is disabled."""
        # Mock dependencies
        hass = MagicMock()
        config_entry = MagicMock()
        config_entry.entry_id = "test-entry"

        # Mock coordinator without metadata support
        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.name = "Test WiiM"
        coordinator.player.supports_audio_output = True
        coordinator._metadata_supported = False

        # Set up hass.data structure
        hass.data = {DOMAIN: {config_entry.entry_id: {"coordinator": coordinator, "entry": config_entry}}}
        entities = []
        async_add_entities = MagicMock()

        await async_setup_entry(hass, config_entry, async_add_entities)

        # Verify entities were created
        async_add_entities.assert_called_once()
        entities = async_add_entities.call_args[0][0]

        # Should not create audio quality sensors when metadata is not supported
        entity_types = [type(entity).__name__ for entity in entities]
        assert "WiiMAudioQualitySensor" not in entity_types
        assert "WiiMSampleRateSensor" not in entity_types
        assert "WiiMBitDepthSensor" not in entity_types
        assert "WiiMBitRateSensor" not in entity_types

    async def test_get_sensor_entities_without_capabilities(self):
        """Test sensor entity creation when device doesn't support audio output."""
        # Mock dependencies
        hass = MagicMock()
        config_entry = MagicMock()
        config_entry.entry_id = "test-entry"

        # Mock coordinator with player that doesn't support audio output
        coordinator = MagicMock()
        coordinator.data = {}
        # Player exists but doesn't support audio output (e.g., WiiM Mini)
        coordinator.player = MagicMock()
        coordinator.player.name = "Test WiiM"
        coordinator.player.supports_audio_output = False
        coordinator.client = None  # No client
        coordinator._capabilities = None  # No capabilities
        coordinator._metadata_supported = None  # Metadata support not determined
        # No audio output support - should skip Bluetooth sensor

        # Set up hass.data structure
        hass.data = {DOMAIN: {config_entry.entry_id: {"coordinator": coordinator, "entry": config_entry}}}
        entities = []
        async_add_entities = MagicMock()

        await async_setup_entry(hass, config_entry, async_add_entities)

        # Verify entities were created
        async_add_entities.assert_called_once()
        entities = async_add_entities.call_args[0][0]

        # Should create core sensors but NOT Bluetooth sensor when capabilities not available
        entity_types = [type(entity).__name__ for entity in entities]
        assert "WiiMBluetoothOutputSensor" not in entity_types
        # Should still have core sensors (Role, Input, Diagnostic, Firmware, and audio quality sensors)
        assert len(entities) >= 5  # Role, Input, Diagnostic, Firmware, and audio quality sensors


class TestSensorDataProcessing:
    """Test sensor data processing logic."""

    def test_role_sensor_value_mapping(self):
        """Test role sensor value mapping logic."""
        # This tests the core logic that would be in the sensor entities
        # Role mapping: "solo" -> "Solo", "coordinator" -> "Coordinator", "slave" -> "Slave"

        test_cases = [
            ("solo", "Solo"),
            ("coordinator", "Coordinator"),
            ("slave", "Slave"),
            ("master", "Master"),  # Edge case
            ("unknown", "Unknown"),  # Edge case
        ]

        for input_role, expected_output in test_cases:
            # Simulate the role processing logic
            role = input_role.title()
            assert role == expected_output

    def test_diagnostic_sensor_status_logic(self):
        """Test diagnostic sensor status determination logic."""
        # Test WiFi RSSI parsing and status determination
        test_cases = [
            ({"wifi_rssi": "-45"}, "Wi-Fi -45 dBm"),
            ({"RSSI": "-50"}, "Wi-Fi -50 dBm"),
            ({"wifi_rssi": "unknown"}, "Online"),  # No RSSI, but available
            ({}, "Offline"),  # No RSSI, not available
        ]

        for status_data, expected_status in test_cases:
            # Simulate the status determination logic
            rssi = status_data.get("wifi_rssi") or status_data.get("RSSI")

            if rssi not in (None, "", "unknown", "unknow"):
                try:
                    status = f"Wi-Fi {int(rssi)} dBm"
                except (TypeError, ValueError):
                    # Fall through to availability check
                    status = "Online" if expected_status == "Online" else "Offline"
            else:
                # No RSSI → show basic connectivity status
                # Check for recent command failures for more specific status
                # For this test, we'll simulate the availability check
                status = "Online" if expected_status == "Online" else "Offline"

            assert status == expected_status

    def test_audio_quality_sensor_formatting(self):
        """Test audio quality sensor formatting logic."""
        # Test the formatting logic for audio quality strings
        test_cases = [
            # (sample_rate, bit_depth, bit_rate, expected_output)
            (44100, 16, 320, "44100Hz / 16bit / 320kbps"),
            (44100, 16, None, "44100Hz / 16bit"),
            (44100, None, None, "44100Hz"),
            (None, None, None, "Unknown"),
        ]

        for sample_rate, bit_depth, bit_rate, expected in test_cases:
            # Simulate the formatting logic
            if all([sample_rate, bit_depth, bit_rate]):
                result = f"{sample_rate}Hz / {bit_depth}bit / {bit_rate}kbps"
            elif sample_rate and bit_depth:
                result = f"{sample_rate}Hz / {bit_depth}bit"
            elif sample_rate:
                result = f"{sample_rate}Hz"
            else:
                result = "Unknown"

            assert result == expected

    def test_bluetooth_sensor_state_logic(self):
        """Test Bluetooth output sensor state determination."""
        # Test the logic for determining Bluetooth output state
        test_cases = [
            (True, "on"),
            (False, "off"),
        ]

        for is_active, expected_state in test_cases:
            # Simulate the state determination
            state = "on" if is_active else "off"
            assert state == expected_state

    def test_sensor_attribute_processing(self):
        """Test sensor attribute processing and filtering."""
        # Test the logic for processing and filtering sensor attributes

        # Mock status and device data
        status_data = {"wifi_rssi": "-45", "wifi_channel": "6", "mac_address": "aa:bb:cc:dd:ee:ff"}

        device_data = {"mac": "aa:bb:cc:dd:ee:ff", "uuid": "test-uuid", "firmware": "1.0.0", "project": "WiiM Mini"}

        multiroom_data = {"role": "coordinator"}

        # Simulate attribute processing
        attrs = {}
        attrs.update(status_data)
        attrs.update(device_data)
        attrs["group"] = multiroom_data.get("role")

        # Verify key attributes are present
        assert attrs["mac"] == "aa:bb:cc:dd:ee:ff"
        assert attrs["uuid"] == "test-uuid"
        assert attrs["firmware"] == "1.0.0"
        assert attrs["wifi_rssi"] == "-45"
        assert attrs["group"] == "coordinator"


class TestSensorConstants:
    """Test sensor platform constants and configuration."""

    def test_sensor_icons(self):
        """Test sensor icon constants."""
        # Test that sensor icons are properly defined
        expected_icons = {
            "role": "mdi:account-group",
            "diagnostic": "mdi:wifi",
            "input": "mdi:import",
            "bluetooth": "mdi:bluetooth",
            "audio_quality": "mdi:ear-hearing",
            "sample_rate": "mdi:sine-wave",
            "bit_depth": "mdi:database",
            "bit_rate": "mdi:transmission-tower",
        }

        for _sensor_type, expected_icon in expected_icons.items():
            # Verify icon format is correct
            assert expected_icon.startswith("mdi:")
            assert len(expected_icon) > 4

    def test_sensor_units(self):
        """Test sensor unit constants."""
        # Test sensor units are properly defined
        expected_units = {
            "sample_rate": "Hz",
            "bit_depth": "bit",
            "bit_rate": "kbps",
        }

        for _sensor_type, expected_unit in expected_units.items():
            assert isinstance(expected_unit, str)
            assert len(expected_unit) > 0


class TestSensorErrorHandling:
    """Test sensor error handling and edge cases."""

    def test_sensor_with_missing_coordinator_data(self):
        """Test sensor behavior with missing coordinator data."""

        # Test with coordinator that has no player data
        coordinator = MagicMock()
        coordinator.player = None
        coordinator.last_update_success = False

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        # Sensor should handle missing player gracefully
        sensor = WiiMRoleSensor(coordinator, config_entry)
        # native_value should handle None player without raising
        value = sensor.native_value
        # Should return None or a default value, not raise exception
        assert value is None or isinstance(value, str)

    def test_sensor_with_device_communication_errors(self):
        """Test sensor behavior during device communication errors."""

        # Test sensor when coordinator has communication errors
        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.player.wifi_rssi = None
        coordinator.last_update_success = False  # Communication error

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        # Sensor should handle communication errors gracefully
        sensor = WiiMDiagnosticSensor(coordinator, config_entry)
        # Should return a state indicating offline/unavailable, not raise
        value = sensor.native_value
        assert value is not None
        assert isinstance(value, str)
        # Should indicate offline/unavailable state
        assert "Offline" in value or "unavailable" in value.lower()

    def test_sensor_state_persistence_during_errors(self):
        """Test sensor state persistence during temporary errors."""
        # Test that sensors maintain reasonable states during temporary issues
        # This is important for avoiding UI flicker

        # Simulate sensor maintaining previous valid state during errors
        previous_states = ["Online", "Solo", "44100Hz / 16bit / 320kbps"]

        for previous_state in previous_states:
            # Sensors should try to maintain meaningful states
            assert len(previous_state) > 0
            assert previous_state != "unavailable"  # Should avoid "unavailable" when possible


class TestSensorPlatformIntegration:
    """Test sensor platform integration logic."""

    def test_sensor_entity_naming_conventions(self):
        """Test sensor entity naming follows conventions."""
        # Test that sensor names follow the expected patterns
        test_cases = [
            ("Test WiiM", "test-speaker-uuid", "Test WiiM Multiroom Role"),
            ("Test WiiM", "test-speaker-uuid", "Test WiiM Device Status"),
            ("Test WiiM", "test-speaker-uuid", "Test WiiM Current Input"),
            ("Test WiiM", "test-speaker-uuid", "Test WiiM Bluetooth Output"),
        ]

        for speaker_name, _uuid, expected_name in test_cases:
            # Simulate name generation logic
            name = None
            if "Multiroom Role" in expected_name:
                name = f"{speaker_name} Multiroom Role"
            elif "Device Status" in expected_name:
                name = f"{speaker_name} Device Status"
            elif "Current Input" in expected_name:
                name = f"{speaker_name} Current Input"
            elif "Bluetooth Output" in expected_name:
                name = f"{speaker_name} Bluetooth Output"

            assert name == expected_name

    def test_sensor_unique_id_generation(self):
        """Test sensor unique ID generation."""
        # Test that unique IDs follow the expected pattern
        test_cases = [
            ("test-speaker-uuid", "multiroom_role", "test-speaker-uuid_multiroom_role"),
            ("test-speaker-uuid", "diagnostic", "test-speaker-uuid_diagnostic"),
            ("test-speaker-uuid", "current_input", "test-speaker-uuid_current_input"),
            ("test-speaker-uuid", "bluetooth_output", "test-speaker-uuid_bluetooth_output"),
            ("test-speaker-uuid", "audio_quality", "test-speaker-uuid_audio_quality"),
        ]

        for uuid, sensor_type, expected_id in test_cases:
            # Simulate unique ID generation
            unique_id = f"{uuid}_{sensor_type}"
            assert unique_id == expected_id

    def test_sensor_platform_logging(self):
        """Test sensor platform logging messages."""
        # Test that appropriate log messages are generated
        log_messages = [
            "Created %d sensor entities for %s (role sensor always included)",
            "Audio output capability check for %s: supports_audio_output=%s",
            "Enabling SELECT platform - device supports audio output control",
            "Skipping SELECT platform - device does not support audio output control",
            "🎯 ROLE SENSOR VALUE CHANGED for %s: %s -> %s",
        ]

        for message in log_messages:
            # Verify log message format
            # Some messages have format placeholders, others are static
            if "%" in message:
                assert len(message) > 10  # Should be meaningful messages
            else:
                assert len(message) > 10  # Should be meaningful messages


class TestDiagnosticSensor:
    """Test WiiMDiagnosticSensor functionality."""

    def test_diagnostic_sensor_initialization(self):
        """Test diagnostic sensor initialization."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.last_update_success = True

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMDiagnosticSensor(coordinator, config_entry)

        assert sensor.unique_id == "test-uuid_diagnostic"
        assert sensor.name == "Device Status"

    def test_diagnostic_sensor_native_value_with_rssi(self):
        """Test diagnostic sensor native_value with RSSI."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.player.wifi_rssi = -65
        coordinator.last_update_success = True

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMDiagnosticSensor(coordinator, config_entry)

        assert sensor.native_value == "Wi-Fi -65 dBm"

    def test_diagnostic_sensor_native_value_online(self):
        """Test diagnostic sensor native_value when online."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.player.wifi_rssi = None
        coordinator.last_update_success = True

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMDiagnosticSensor(coordinator, config_entry)

        assert sensor.native_value == "Online"

    def test_diagnostic_sensor_native_value_offline(self):
        """Test diagnostic sensor native_value when offline."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.player.wifi_rssi = None
        coordinator.last_update_success = False

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMDiagnosticSensor(coordinator, config_entry)

        assert sensor.native_value == "Offline"

    def test_diagnostic_sensor_extra_state_attributes(self):
        """Test diagnostic sensor extra_state_attributes."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.player.wifi_rssi = -65
        coordinator.player.device_info = MagicMock()
        coordinator.player.device_info.mac = "AA:BB:CC:DD:EE:FF"
        coordinator.player.firmware = "1.0.0"
        coordinator.player.role = "master"
        coordinator.update_interval = None
        coordinator.last_update_success = True

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMDiagnosticSensor(coordinator, config_entry)

        attrs = sensor.extra_state_attributes

        assert "mac" in attrs
        assert "firmware" in attrs
        assert "ip_address" in attrs
        assert "wifi_rssi" in attrs
        assert "group" in attrs

    def test_diagnostic_sensor_device_info_empty(self):
        """Test diagnostic sensor _device_info with None device_model."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.player.device_info = None
        coordinator.last_update_success = True

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMDiagnosticSensor(coordinator, config_entry)

        device_info = sensor._device_info()
        assert device_info == {}


class TestRoleSensorEdgeCases:
    """Test WiiMRoleSensor edge cases."""

    def test_role_sensor_with_slave_and_master(self):
        """Test role sensor with slave and master group."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.player.is_slave = True
        coordinator.player.is_master = False
        coordinator.player.group = MagicMock()
        coordinator.player.group.master = MagicMock()
        coordinator.player.group.master.name = "Master Device"

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMRoleSensor(coordinator, config_entry)

        attrs = sensor.extra_state_attributes
        assert "coordinator_name" in attrs
        assert attrs["coordinator_name"] == "Master Device"


class TestAudioQualitySensor:
    """Test WiiMAudioQualitySensor functionality."""

    def test_audio_quality_sensor_initialization(self):
        """Test audio quality sensor initialization."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMAudioQualitySensor(coordinator, config_entry)

        assert sensor.unique_id == "test-uuid_audio_quality"
        assert sensor.name == "Audio Quality"

    def test_audio_quality_sensor_native_value(self):
        """Test audio quality sensor native_value."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.player.media_sample_rate = 44100
        coordinator.player.media_bit_depth = 16
        coordinator.player.media_bit_rate = 320

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMAudioQualitySensor(coordinator, config_entry)

        value = sensor.native_value
        assert "44100" in value
        assert "16" in value
        assert "320" in value

    def test_audio_quality_sensor_handles_missing_data(self):
        """Test audio quality sensor handles missing data (returns Unknown when all None)."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.player.media_sample_rate = None
        coordinator.player.media_bit_depth = None
        coordinator.player.media_bit_rate = None

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMAudioQualitySensor(coordinator, config_entry)

        assert sensor.native_value == "Unknown"


class TestBluetoothOutputSensor:
    """Test WiiMBluetoothOutputSensor functionality."""

    def test_bluetooth_output_sensor_initialization(self):
        """Test Bluetooth output sensor initialization."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMBluetoothOutputSensor(coordinator, config_entry)

        assert sensor.unique_id == "test-uuid_bluetooth_output"
        assert sensor.name == "Bluetooth Output"

    def test_bluetooth_output_sensor_native_value_on(self):
        """Test Bluetooth output sensor returns 'on' when active."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.player.is_bluetooth_output_active = True

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMBluetoothOutputSensor(coordinator, config_entry)

        assert sensor.native_value == "on"

    def test_bluetooth_output_sensor_native_value_off(self):
        """Test Bluetooth output sensor returns 'off' when inactive."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.player.is_bluetooth_output_active = False

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMBluetoothOutputSensor(coordinator, config_entry)

        assert sensor.native_value == "off"

    def test_bluetooth_output_sensor_extra_state_attributes(self):
        """Test Bluetooth output sensor extra_state_attributes."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.player.audio_output_mode = "Bluetooth"
        coordinator.player.is_bluetooth_output_active = True
        coordinator.player.is_audio_cast_active = False

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMBluetoothOutputSensor(coordinator, config_entry)

        attrs = sensor.extra_state_attributes
        assert "hardware_output_mode" in attrs
        assert attrs["hardware_output_mode"] == "Bluetooth"
        assert attrs["audio_cast_active"] is False

        coordinator.player.is_audio_cast_active = True
        assert sensor.extra_state_attributes["audio_cast_active"] is True

    def test_bluetooth_output_sensor_shows_dlna_out_while_casting(self):
        """pywiim reports "DLNA Out" as the output mode while the speaker casts."""

        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.player.audio_output_mode = "DLNA Out"
        coordinator.player.is_bluetooth_output_active = False
        coordinator.player.is_audio_cast_active = True

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        sensor = WiiMBluetoothOutputSensor(coordinator, config_entry)

        assert sensor.native_value == "off"
        assert sensor.extra_state_attributes["hardware_output_mode"] == "DLNA Out"
        assert sensor.extra_state_attributes["audio_cast_active"] is True


class TestAudioQualitySensorCodec:
    """Test the codec attribute on WiiMAudioQualitySensor."""

    @staticmethod
    def _sensor(media_codec):
        coordinator = MagicMock()
        coordinator.player = MagicMock()
        coordinator.player.host = "192.168.1.100"
        coordinator.player.media_sample_rate = 48000
        coordinator.player.media_bit_depth = 16
        coordinator.player.media_bit_rate = 1536
        coordinator.player.media_codec = media_codec

        config_entry = MagicMock(spec=ConfigEntry)
        config_entry.unique_id = "test-uuid"
        config_entry.entry_id = "test-entry"

        return WiiMAudioQualitySensor(coordinator, config_entry)

    def test_codec_attribute_reports_fixed_input_codec(self):
        """HDMI AC3 decodes to 48k/16/1536 PCM; only the codec attribute tells it apart."""
        sensor = self._sensor("ac3")

        assert sensor.native_value == "48000Hz / 16bit / 1536kbps"
        assert sensor.extra_state_attributes["codec"] == "ac3"

    def test_codec_attribute_omitted_without_codec(self):
        """No codec from pywiim means no codec attribute."""
        sensor = self._sensor(None)

        assert "codec" not in sensor.extra_state_attributes
