# WiiM Integration - User Guide

Complete guide to using your WiiM speakers with Home Assistant.

> **Built on [pywiim](https://github.com/mjcumming/pywiim)** - This integration uses the pywiim library for all device communication, providing reliable and feature-rich control of your speakers.

---

## Part 1: Essential Features

Everything you need for everyday use - playing music, controlling volume, and grouping speakers.

### Basic Playback

**Play, Pause, Stop, and Turn Off**

```yaml
action: media_player.media_play
target:
  entity_id: media_player.living_room

action: media_player.media_pause
target:
  entity_id: media_player.living_room

action: media_player.media_stop
target:
  entity_id: media_player.living_room

action: media_player.turn_off
target:
  entity_id: media_player.living_room
```

**Turn off** stops playback and clears the displayed media state (title, artist, etc.) so the entity shows as "off" with no track info—useful when using a Universal Media Player (e.g. WiiM + AVR) and switching the AVR to another source.

**Next and Previous Track**

```yaml
action: media_player.media_next_track
target:
  entity_id: media_player.living_room

action: media_player.media_previous_track
target:
  entity_id: media_player.living_room
```

### Volume Control

**Set Volume**

```yaml
action: media_player.volume_set
target:
  entity_id: media_player.living_room
data:
  volume_level: 0.5 # 0.0 to 1.0 (0% to 100%)
```

**Volume Up/Down**

```yaml
action: media_player.volume_up
target:
  entity_id: media_player.living_room

action: media_player.volume_down
target:
  entity_id: media_player.living_room
```

**Mute**

```yaml
action: media_player.volume_mute
target:
  entity_id: media_player.living_room
data:
  is_volume_muted: true
```

**Volume Step Size** - Configurable in device options (default: 5%)

### Playing Media

**Play from URL**

```yaml
action: wiim.play_url
target:
  entity_id: media_player.living_room
data:
  url: "http://ice2.somafm.com/groovesalad-128-mp3"
```

> **Note:** WiiM devices accept play commands silently even if the stream fails (geo-blocked, invalid URL, etc.). If nothing plays, check that the device state changed to "playing". HTTP streams are more reliable than HTTPS. See [FAQ](faq-and-troubleshooting.md#playback-questions) for troubleshooting.

**Play Preset** (configured in WiiM app)

```yaml
action: wiim.play_preset
target:
  entity_id: media_player.living_room
data:
  preset: 1 # Preset number 1-20
```

**Using Home Assistant Media Browser**

Access via any media player card → **Browse Media**:

- A **Presets** folder with the presets saved in the WiiM Home app
- Home Assistant media sources

### Audio Sources

**Switch Input Source**

```yaml
action: media_player.select_source
target:
  entity_id: media_player.living_room
data:
  source: "Bluetooth" # or "Line In", "Optical", "USB", etc.
```

On WiiM devices, names you set in the WiiM app appear in this list, and inputs you disabled in the app are hidden. Existing automations that use the previous names still work.

**Smart Source Detection**

The integration shows what's actually playing instead of technical details:

| Display      | Actual Input | Description            |
| ------------ | ------------ | ---------------------- |
| Amazon Music | WiFi         | Streaming from Amazon  |
| Spotify      | WiFi         | Streaming from Spotify |
| AirPlay      | WiFi         | Casting from iOS/Mac   |
| Bluetooth    | Bluetooth    | Direct BT connection   |
| Line In      | Line In      | Physical audio input   |

### Multiroom Grouping

**Understanding Speaker Roles**

Every speaker has a role that determines its behavior:

| Role       | What It Means              | What You See               |
| ---------- | -------------------------- | -------------------------- |
| **Solo**   | Playing independently      | Speaker works on its own   |
| **Master** | Controlling other speakers | Speaker is leading a group |
| **Slave**  | Following another speaker  | Speaker is part of a group |

**The Role Sensor** - Essential for automations:

```yaml
sensor.living_room_multiroom_role: "Master"
sensor.kitchen_multiroom_role: "Slave"
sensor.bedroom_multiroom_role: "Solo"
```

**Create a Group**

```yaml
action: media_player.join
target:
  entity_id: media_player.living_room # This becomes the master
data:
  group_members:
    - media_player.kitchen
    - media_player.bedroom
```

**Ungroup Speakers**

```yaml
action: media_player.unjoin
target:
  entity_id: media_player.living_room
```

### Group Master Entity

When a speaker becomes a master controlling other speakers, Home Assistant shows the **group master** entity:

```yaml
media_player.living_room_group_master
```

**What It Does:**

- Controls the entire group with one entity
- Hidden until this speaker is a group master, then shown again
- Stays available while hidden. `unavailable` means the speaker cannot be reached
- `group_status` is `active` while coordinating and `inactive` otherwise

**Using the Group Master:**

```yaml
# Control entire group volume
action: media_player.volume_set
target:
  entity_id: media_player.living_room_group_master
data:
  volume_level: 0.5

# Mute entire group
action: media_player.volume_mute
target:
  entity_id: media_player.living_room_group_master
data:
  is_volume_muted: true
```

**Group Volume Behavior:**

- Displays the **maximum volume** of any member
- Setting volume moves every speaker by the same proportion, so the differences between them are kept
- Individual speakers can still be adjusted separately

**Group Mute Behavior:**

- Group is muted only when **ALL** members are muted
- Muting the group mutes all speakers
- Unmuting the group unmutes all speakers

**Announcements / TTS in a group**

- **`tts.speak` / `media_player.play_media` with `announce: true`:** Use the **master** `media_player` for that group or the **`media_player.*_group_master`** entity. You will hear the announcement on **all grouped speakers** (the master drives group playback, including notification URLs).
- **Slave `media_player` entities** also advertise `play_media` / announce (for compatibility with tools that require those feature bits), but **playing a notification directly on a slave** can **remove it from the group** on firmware. Prefer master or coordinator for group-wide TTS; see [ADR 0005](adr/0005-slave-supported-features.md).
- Details: [TTS Guide](TTS_GUIDE.md#group-behavior-master-slave-coordinator).

### Dashboard Cards

**Basic Media Control**

```yaml
type: media-control
entity: media_player.living_room
```

**Group Control**

```yaml
type: media-control
entity: media_player.living_room_group_master
```

**System Status**

```yaml
type: entities
title: Speaker Status
entities:
  - sensor.living_room_multiroom_role
  - sensor.kitchen_multiroom_role
  - sensor.bedroom_multiroom_role
```

---

## Part 2: Advanced Features

Power user features for customization, automation, and advanced control.

### Alarms and Timers

**Sleep Timer** (WiiM devices only)

Set a timer to automatically stop playback:

```yaml
# Set sleep timer for 30 minutes
action: wiim.set_sleep_timer
target:
  entity_id: media_player.living_room
data:
  sleep_time: 1800  # Seconds (0-7200)

# Clear sleep timer
action: wiim.clear_sleep_timer
target:
  entity_id: media_player.living_room
```

**Alarm Clock** (WiiM devices only)

WiiM devices support 3 alarm slots (0-2). Alarm times must be in **UTC format**.

```yaml
# Create a daily alarm at 7:00 AM UTC
action: wiim.update_alarm
target:
  entity_id: media_player.bedroom
data:
  alarm_id: 0
  time: "07:00:00"  # UTC time (HH:MM:SS)
  trigger: "daily"  # or "2" for ALARM_TRIGGER_DAILY
  operation: "playback"  # or "1" for ALARM_OP_PLAYBACK

# Update existing alarm (change time only)
action: wiim.update_alarm
target:
  entity_id: media_player.bedroom
data:
  alarm_id: 0
  time: "08:00:00"  # New UTC time
```

**Important:** Alarm times are in UTC. Convert your local time to UTC when setting alarms. For example, 7:00 AM EST (UTC-5) would be `12:00:00` in UTC.

### Equalizer Control

**Select EQ Preset**

Devices that support EQ get a dedicated **EQ Preset** select (`select.{device}_eq_preset`). The same list is also the media player's sound mode. Available names come from the device (typically including Off, Flat, Rock, Jazz, and others).

The current input's unsaved graphic bands appear as **Custom**. While EQ is off and that unsaved curve is still stored, Custom stays in the list and selecting it turns the curve back on. Save the bands in WiiM Home to keep them as a named preset. An unknown state means the device has not supplied a usable EQ reading yet.

```yaml
# Recommended: dedicated select entity
action: select.select_option
target:
  entity_id: select.living_room_eq_preset
data:
  option: "Rock"

# Same control via the media player
action: media_player.select_sound_mode
target:
  entity_id: media_player.living_room
data:
  sound_mode: "Rock"
```

**Custom EQ** (10-band control: 31.5Hz to 16kHz)

Custom-band writes use pywiim's verified graphic EQ path. This was tested on a WiiM Pro running firmware `Linkplay.4.8.833748`; other models, firmware and inputs remain unconfirmed. A device that cannot confirm the requested bands reports an error. Supply all ten gains; index-keyed maps must contain each band from 0 through 9 exactly once.

```yaml
action: wiim.set_eq
target:
  entity_id: media_player.living_room
data:
  preset: "custom"
  custom_values: [-2, 0, 2, 3, 1, 0, 0, -1, 2, 4] # -12dB to +12dB per band
```

**Parametric EQ presets**

On a compatible player, the **Parametric EQ Preset** select can turn active PEQ **Off**, including when there are no saved presets. It can also load a saved preset for the current input. It shows Off when PEQ is inactive and unknown when its state cannot be read. Create and edit presets in WiiM Home. Saved graphic and parametric preset lists normally refresh within about 15 minutes while the player is reachable; reload that player's WiiM integration to refresh them sooner. The select can also be used in an automation with `select.select_option`.

If a saved PEQ preset is itself named **Off**, it retains that name and the separate disable option is **Off (disable)**. If that name is also taken, the disable option uses an available numbered variant.

### Audio Output Modes

**Select Output Mode**

While the speaker casts to a DLNA renderer, this select shows **DLNA Out**, as the WiiM Home app does. DLNA Out is in the list only then. It cannot be picked to start casting; each DLNA renderer has its own switch for that (see **DLNA Out** under Switches). Choosing another output here ends casting. When casting ends another way, the select returns to the output the speaker had before, which is not always Line Out.

Available options are the outputs the speaker reports, using the speaker's own label. A WiiM Amp shows **Speaker Out** for its built-in speakers. When the speaker does not report a list, Sound, Sound Lite, and Amp Ultra list **Speaker Out**, a streamer lists its jacks (Line Out, Optical Out, Coax Out, plus USB or Headphone where that model has them), and a WiiM Amp lists only the output it is using.

```yaml
action: select.select_option
target:
  entity_id: select.living_room_audio_output_mode
data:
  option: "Line Out" # or "Optical Out", "Coax Out", "Speaker Out", "USB Out", "HDMI Out"
```

**Bluetooth Output**

Connect to previously paired Bluetooth devices:

```yaml
# Select paired Bluetooth device
action: select.select_option
target:
  entity_id: select.living_room_audio_output_mode
data:
  option: "BT: TOZO-T6"
```

**Note:** Bluetooth pairing must be done via the WiiM app. Home Assistant can only connect to already-paired devices.

**Detecting Bluetooth Output Status**

The **Audio Output Mode** select entity (`select.{device}_audio_output_mode`) is the recommended way to check if Bluetooth output is active:

- Shows the current hardware mode ("Line Out", "Speaker Out", "Optical Out", and so on) when that output is active
- Shows "BT: [Device Name]" when audio is being sent to a Bluetooth device

Use this in automations to detect Bluetooth output:

```yaml
# Check if ANY Bluetooth output is active
conditions:
  - condition: template
    value_template: "{{ states('select.living_room_audio_output_mode').startswith('BT:') }}"

# Check for a specific Bluetooth device
conditions:
  - condition: state
    entity_id: select.living_room_audio_output_mode
    state: "BT: Sony WH-1000XM4"
```

See the [Automation Cookbook](automation-cookbook.md#bluetooth-output-detection) for complete automation examples.

### Text-to-Speech

The integration supports TTS announcements with automatic group coordination. See the [TTS Guide](TTS_GUIDE.md) for complete details.

**Basic TTS Example:**

```yaml
action: media_player.play_media
target:
  entity_id: media_player.living_room
data:
  media_content_type: music
  media_content_id: "media-source://tts?message=Hello, this is a test"
  announce: true
```

### Device Maintenance

**Reboot Device**

```yaml
action: wiim.reboot_device
target:
  entity_id: media_player.living_room
```

**Sync Time**

```yaml
action: wiim.sync_time
target:
  entity_id: media_player.living_room
```

### Group-Aware Automations

**Target Only Master Speakers**

```yaml
action: media_player.volume_set
target:
  entity_id: >
    {{ states.sensor
       | selectattr('entity_id', 'match', '.*_multiroom_role$')
       | selectattr('state', 'eq', 'Master')
       | map(attribute='entity_id')
       | map('replace', 'sensor.', 'media_player.')
       | map('replace', '_multiroom_role', '_group_master')
       | list }}
data:
  volume_level: 0.5
```

**Detect Role Changes**

```yaml
automation:
  - alias: "Group Formation Alert"
    triggers:
      - trigger: state
        entity_id: sensor.living_room_multiroom_role
        to: "Master"
    actions:
      - action: notify.mobile_app
        data:
          message: "Living Room is now controlling a speaker group"
```

### Queue Management

Enqueue a URL with Home Assistant's native `play_media` action, or use the WiiM queue actions below. Gate on the device: queue add/play/remove needs AVTransport `AddURIToQueue` **or** WiiM PlayQueue (Pro / Pro Plus). `get_queue` needs ContentDirectory (Amp/Ultra USB) or PlayQueue `BrowseQueue`. `queue_position` and `queue_count` are on the media player for all devices (HTTP `plicurr`/`plicount`, or a PlayQueue overlay when those stay empty).

> See [pywiim documentation](https://github.com/mjcumming/pywiim/blob/main/docs/integration/HA_CAPABILITIES.md) for technical details.

**Enqueue a URL** (AVTransport or PlayQueue)

```yaml
action: media_player.play_media
target:
  entity_id: media_player.living_room
data:
  media_content_type: music
  media_content_id: "http://example.com/track.mp3"
  enqueue: add # or next / play / replace
```

Queued URLs play through in order (PlayQueue auto-advance). Streaming apps such as Spotify keep their own queue — `queue_count` may stay `0` even when next/previous still work.

**Play from Queue Position** (AVTransport or PlayQueue)

```yaml
action: wiim.play_queue
target:
  entity_id: media_player.living_room
data:
  queue_position: 0 # 0-based index
```

**Remove from Queue** (AVTransport or PlayQueue)

```yaml
action: wiim.remove_from_queue
target:
  entity_id: media_player.living_room
data:
  queue_position: 3 # Remove item at position 3
```

**Get Queue Contents** (ContentDirectory or PlayQueue `BrowseQueue`)

```yaml
action: wiim.get_queue
target:
  entity_id: media_player.living_room
# Returns: queue items with title, artist, album, URL
# Works on Amp/Ultra USB (ContentDirectory) and WiiM Pro / Pro Plus (PlayQueue)
```

**Check Queue Support**

You can check if your device supports queue operations by looking at the `capabilities` attribute:

```jinja
{# In a template or automation #}
{{ state_attr('media_player.living_room', 'capabilities').queue_browse }}  {# Full queue retrieval #}
{{ state_attr('media_player.living_room', 'capabilities').queue_add }}     {# Add/remove from queue #}
```

### Unofficial API Actions

These actions use reverse-engineered endpoints that may not work on all firmware versions. Test thoroughly before using in production.

**Audio Settings**

```yaml
# Channel balance (-1.0 left to 1.0 right)
action: wiim.set_channel_balance
target:
  entity_id: media_player.living_room
data:
  balance: 0.2 # Slightly right
```

**Bluetooth Scanning**

```yaml
# Scan for nearby Bluetooth devices
action: wiim.scan_bluetooth
target:
  entity_id: media_player.living_room
data:
  duration: 5 # Scan for 5 seconds (3-10 recommended)
```

---

## Part 3: Configuration & Reference

Complete reference for all entities, configuration options, and technical details.

### Available Entities

**Media Players**

- `media_player.{device_name}` - Main device control
- `media_player.{device_name}_group_master` - Group master (hidden unless this speaker is master)

**Sensors** (always created)

- `sensor.{device_name}_multiroom_role` - Current role (Solo/Master/Slave)
- `sensor.{device_name}_current_input` - Current source, including streaming services
- `sensor.{device_name}_firmware` - Firmware version
- `sensor.{device_name}_device_status` - Device health: Wi-Fi signal or Online/Offline, with details in the attributes

**Audio Quality Sensors** (when supported)

- `sensor.{device_name}_audio_quality` - Overall quality indicator
  - **`codec` attribute**: the current codec in lowercase, for example `flac` or `mp3` for streams. On HDMI, optical, and line inputs it reports the device input codec when firmware sends one, for example `ac3` for Dolby Digital. Decoded surround and stereo PCM share the same sample rate, bit depth, and bit rate. The last codec remains until the source changes or a new value arrives.
- `sensor.{device_name}_sample_rate` - Sample rate (Hz)
- `sensor.{device_name}_bit_depth` - Bit depth
- `sensor.{device_name}_bit_rate` - Bit rate (kbps)

**Bluetooth Sensor** (when supported)

- `sensor.{device_name}_bluetooth_output` - Bluetooth output status (on/off)
  - **Tip**: For automations, the `select.{device}_audio_output_mode` entity is often more useful as it shows the specific Bluetooth device name (e.g., "BT: Sony WH-1000XM4")

**Selects** (each is created only when the speaker supports it)

- `select.{device_name}_eq_preset` - Equalizer preset: Off, the speaker's presets, or Custom. The same list is the media player's sound mode.
- `select.{device_name}_parametric_eq_preset` - Saved parametric EQ preset for the current input, or Off
- `select.{device_name}_audio_output_mode` - Output mode (model-specific: Line Out, Speaker Out, Optical, `BT: …`, and so on)
- `select.{device_name}_dac_filter` - DAC digital filter, when the device returns a filter list (WiiM Pro Plus). Applies to analog Line Out only.
- `select.{device_name}_standby_timeout` - How long the speaker stays idle before standby, when the device reports that setting. The choices match the WiiM Home app, from 30 seconds through 4 hours, plus Never.
- `select.{device_name}_roomfit` - Saved RoomFit profile, when the device has at least one. `Off` turns RoomFit off. Choosing a name loads that profile. A device with no saved profiles does not get this select until the integration is reloaded after the first profile is saved.
- `select.{device_name}_channel` - Output channel: Stereo, Left, Right, or Mono, when the device supports channel selection. Mono is offered only while the player is solo and supports standalone channel mode. Solo and grouped playback can have separate settings. Set one grouped speaker to Left and another to Right for a stereo pair. This is not the balance control.

**WiiM Voice Remote** (its own device, linked to the speaker; created when the speaker supports a remote and one is paired)

- `select.{remote_name}_volume_adjustment_step` - Volume adjustment step: how far one press on the remote moves the volume: Fine Adjustment, Small Step, Medium Step, Large Step or Quick Adjustment. These are the WiiM Home app's labels for steps 1 to 5.
- `sensor.{remote_name}_battery` - Battery level in percent
- `binary_sensor.{remote_name}_connected` - Whether the remote is connected to the speaker
- `binary_sensor.{remote_name}_charging` - Whether the remote is charging. Only for a rechargeable remote (WiiM Remote 2 LE); a remote on replaceable batteries does not get it. A Remote 2 LE that is full and still on the charger is not charging.
- `sensor.{remote_name}_signal_strength` - Bluetooth signal in dBm. A diagnostic sensor, disabled by default.

`{remote_name}` is the name the remote reports, usually `wiim_voice_remote`. Battery, charging, signal strength and the volume adjustment step are unavailable while the remote is not connected, and every remote entity is unavailable while no remote is paired. The device's model is that same name (`WiiM Voice Remote`, `WiiM Remote 2 LE`). After a different remote is paired to the same speaker, reload the integration to see its name, model and Charging sensor. The device shows the remote's firmware without leading zeros, as the app does (`0054` shows as `54`). The remote's diagnostics download holds only the `ble_remote` section, with the BLE address masked, and the speaker's name. The speaker's diagnostics download includes that same section. The remote's state is read from the speaker about once a minute while it is paired, so a change can take that long to show. The battery value can lag after a battery change. A remote paired after Home Assistant has started gets its device without a restart, within about five minutes, which is how often the speaker is asked while no remote is paired.

The Charging sensor is created only for a rechargeable remote, currently the WiiM Remote 2 LE. If you later switch to a remote that does not charge, the Charging entity stays in Home Assistant. It shows unknown at first, and unavailable after the integration is reloaded or Home Assistant is restarted. This is standard Home Assistant behaviour. You can delete it from the entity's settings. If you go back to the rechargeable remote, it works again.

**Switches** (each is created only when the speaker supports it)

- `switch.{device_name}_subwoofer` - Subwoofer output on or off. Created when a subwoofer is plugged in. It stays, and is unavailable, while the subwoofer is unplugged. Turning the output on or off does not remove it.
- `switch.{device_name}_main_speaker_bass` - Whether the main speakers keep their bass when a subwoofer is in use. Same plugged rule as the Subwoofer switch.
- `switch.{device_name}_night_mode` - Night mode on an Audio Pro speaker that reports MCU tone controls. Bass and treble for that speaker are number entities.
- `switch.{device_name}_12v_trigger` - 12V trigger output, on WiiM models that have one
- `switch.{device_name}_dlna_out_{renderer_name}` - DLNA Out to one DLNA renderer, when the speaker supports DLNA Out. One switch per renderer the speaker lists. The entity id uses the renderer's name at the time the switch was created.
- `switch.{device_name}_dlna_out` - DLNA Out on or off, the speaker's Enable DLNA Out setting, when the speaker supports DLNA Out.

**DLNA Out.** DLNA Out casts the speaker's audio to DLNA renderers on your network, such as a network receiver, a TV or a media player on a PC. Each renderer the speaker lists gets a switch named `DLNA Out <renderer name>`. On starts casting to that renderer, off stops it, and several can be on at once, as in the WiiM Home app.

- The **DLNA Out** switch, without a renderer name, is the **Enable DLNA Out** setting in the WiiM Home app (Audio Output). While it is off, every renderer switch is unavailable. Turning it off ends casting, and the sound returns to the output the speaker had before.
- Turning **DLNA Out** on brings the renderer switches back within about half a minute. A renderer that was on before starts playing again by itself, so turning it on can start playback on a receiver or a TV. If nothing was on before, nothing starts.
- A change of this setting made in the WiiM Home app shows in Home Assistant within about a minute when it was turned off, and within about five minutes when it was turned on.
- The speaker decides which renderers it lists. A TV is typically listed only while it is on. A renderer that is not listed keeps its switch, which is unavailable until the renderer is back. A renderer listed for the first time gets its switch without a restart, about a minute after the speaker lists it.
- A switch belongs to the renderer's id on the speaker, not to its name. If you rename a renderer, the same switch shows the new name; its entity id stays as it was created. Two renderers with the same name are two switches.
- Known limitation: after a rename, the speaker's own list keeps the old name until the speaker rescans, and the WiiM Home app can show the old name too. The switch follows the speaker's list, so the new name shows up only after that. The switch keeps working meanwhile.
- Known limitation: if the speaker gives a renderer a new id (seen once on a WiiM Pro Plus, cause unknown), a new switch appears and the old one stays unavailable. Automations that used the old one need to be updated. To remove the old switch, reload the integration or restart Home Assistant, then delete it in its settings.
- Known limitation: if you turn **DLNA Out** off while a renderer is casting, then choose a Bluetooth output, and then turn **DLNA Out** on again, the speaker reports both DLNA Out and the Bluetooth output as active and plays no sound anywhere. Home Assistant shows what the speaker reports: the **DLNA Out** switch on, the renderer switch on, and the **Audio Output Mode** select on the Bluetooth device. To get sound back, choose a hardware output such as Line Out in the select. The WiiM Home app behaves the same way (seen on a WiiM Pro Plus).
- Switches are never removed automatically.
- While the speaker casts, the **Audio Output Mode** select shows **DLNA Out**. Choosing another output there, a Bluetooth device included, ends casting, and the renderer switches turn off. When casting ends because the last renderer switch is turned off, the select returns to the output the speaker had before, such as Optical Out. Turning a renderer switch on while a Bluetooth device is the output ends the Bluetooth output.
- A change made in the WiiM Home app can take about a minute to show.
- The speaker's diagnostics download has a `dlna_out` section. Renderer ids are masked; renderer names, which can be a PC's host name, are not.
- Scanning for renderers, the renderer's volume, and the transcoding and latency settings stay in the WiiM Home app.
- The Bluetooth Output sensor's `hardware_output_mode` attribute reads `DLNA Out` while the speaker casts.
- Tested on a WiiM Pro Plus (firmware `Linkplay.4.8.833841`). Other models are not tested.

**Numbers** (each is created only when the speaker supports it)

- `number.{device_name}_subwoofer_level` - Subwoofer level, -15 to +15 dB. Created when a subwoofer is plugged in. It stays, and is unavailable, while the subwoofer is unplugged. Turning the subwoofer output on or off does not remove it. A speaker that cannot have a subwoofer never gets this number.
- `number.{device_name}_bass` - Bass, -5 to +5, on an Audio Pro speaker that reports MCU tone controls. This is a step on the speaker, not decibels.
- `number.{device_name}_treble` - Treble, -5 to +5, on the same Audio Pro speakers.
- `number.{device_name}_channel_balance` - Left/right balance, -1.0 to 1.0

The Audio Pro bass and treble numbers, and the Night mode switch, exist only when the speaker reports those MCU controls. The Audio Pro subwoofer register is not a connected subwoofer, so it does not add a subwoofer level.

**Buttons** (optional - enable in device options)

- `button.{device_name}_reboot` - Restart device
- `button.{device_name}_sync_time` - Sync device clock

**Lights** (device dependent)

- `light.{device_name}_led` - Front panel LED (on/off only)
- `light.{device_name}_display` - LCD screen on WiiM Ultra and WiiM Sound (on/off and brightness). Sound Lite has no screen. Home Assistant brightness (0–255) is mapped to the device's **1–100** brightness scale. Turning the display on sends an explicit level so the screen does not stay at minimum brightness. The light reads the screen's power and configured brightness at startup and about once a minute, so it catches changes made in the WiiM app. Until that read succeeds the light is unknown. The brightness shown is the configured level, including while adaptive brightness is on in the app.

**Updates** (WiiM devices that support API firmware install)

- `update.{device_name}_firmware_update` - Shows the installed and latest firmware and installs the downloaded update. After you click **Update**, the dialog stays in installing until the speaker finishes flashing and reboots. Do not power off the speaker during this process. Non-WiiM LinkPlay devices still apply a downloaded update by rebooting (maintenance **Reboot** button).

### Configuration Options

Configure via the speaker's options (Settings → Devices & Services → WiiM → Configure):

| Option                  | Default | Range  | Description                       |
| ----------------------- | ------- | ------ | --------------------------------- |
| **Volume Step Size**    | 5%      | 1-50%  | Volume button increment           |
| **Maintenance Buttons** | Off     | On/Off | Show reboot and sync time buttons |

### Network Requirements

**Ports**

Home Assistant connects to the speaker on:

- **HTTPS 443**: WiiM devices and most others
- **HTTPS 4443**: Audio Pro MkII
- **HTTPS 8443, HTTP 80 and HTTP 8080**: tried in turn when the others don't answer
- **UDP 1900 (SSDP) and mDNS**: discovery

For UPnP events the speaker connects back to Home Assistant, on a port the operating system picks. A firewall between the two has to allow connections in that direction too.

**Network Setup**

- Home Assistant and speakers on same subnet
- Multicast traffic allowed between devices
- DHCP reservations recommended for stable IPs

### Supported Audio Formats

The speaker decides which formats, sample rates and bit depths it can play. Home Assistant only hands it the URL, so check the manufacturer's specifications for your model.

### Diagnostics

Download comprehensive diagnostic information:

1. **Device Diagnostics**: Settings → Devices & Services → WiiM → Device → Download Diagnostics
2. **Integration Diagnostics**: Settings → Devices & Services → WiiM → ⋮ → Download Diagnostics

Includes device info, group configuration, playback state, and whether UPnP events are arriving (`connection_info.upnp_events`). IP addresses, MAC addresses and Wi-Fi names are redacted.

### Debug Logging

```yaml
logger:
  logs:
    custom_components.wiim: debug
    pywiim: debug
```

### Best Practices

**Network Optimization**

- Use DHCP reservations for stable IP addresses
- Ensure strong WiFi signal for all devices
- Allow multicast traffic between speakers
- Keep HA and speakers on same subnet

**Automation Guidelines**

- Always check role sensor before group commands
- Use group master entities for group operations
- Add small delays between group operations
- Include error handling with `continue_on_error: true`

**Performance Tips**

- The integration subscribes to the speaker's UPnP events and also polls it (fast during playback, slow when idle). Polling carries on if events can't reach Home Assistant
- Test multiroom functionality regularly
- Keep speaker firmware updated

### Music Assistant Integration

**Compatible Entities:**

- Use individual speaker entities: `media_player.{device_name}`
- **Do not** use group master entities with Music Assistant

**Why?**

- Music Assistant provides its own group management
- Individual speakers work with Music Assistant as ordinary players

---

## Related Documentation

- **[Quick Start Guide](README.md)** - Installation and first steps
- **[Automation Cookbook](automation-cookbook.md)** - Ready-to-use automation examples
- **[FAQ & Troubleshooting](faq-and-troubleshooting.md)** - Common questions and solutions
- **[TTS Guide](TTS_GUIDE.md)** - Text-to-speech setup and usage

---

**Need Help?** Check the [FAQ & Troubleshooting](faq-and-troubleshooting.md) guide or open an issue on [GitHub](https://github.com/mjcumming/wiim/issues).
