# Changelog

## [Unreleased]

## [1.1.16] - 2026-12-25

### Fixed

- WiiM Ultra no longer offers Coaxial as an input. Coax Out remains available. Updated pywiim to 3.0.18 ([#353](https://github.com/mjcumming/wiim/issues/353)).

## [1.1.15] - 2026-12-21

### Added

- WiiM setup, settings, entity names, diagnostics, and actions are now available in Arabic ([#343](https://github.com/mjcumming/wiim/pull/343)), Basque ([#347](https://github.com/mjcumming/wiim/pull/347)), Spanish ([#348](https://github.com/mjcumming/wiim/pull/348)), and Turkish ([#350](https://github.com/mjcumming/wiim/pull/350)).

### Fixed

- Audio Pro C20 source selection now includes HDMI (TV/ARC) and Phono, sends the C20's required case-sensitive HDMI command, and reports Phono correctly. Spurious RCA, USB, and Coaxial choices are omitted. Requires pywiim 3.0.17 ([pywiim#71](https://github.com/mjcumming/pywiim/issues/71)).

### Changed

- **Dependency**: `pywiim` **3.0.17**.

## [1.1.14] - 2026-12-15

### Fixed

- Grouping a WiiM speaker uses `multiroom:JoinGroup` with the group leader's uuid. A Sound Lite on firmware 5.2.838341 that answered OK to the old join and stayed solo now joins the group. Arylic, Audio Pro, and other LinkPlay speakers keep the previous join command. Requires pywiim 3.0.16 ([#344](https://github.com/mjcumming/wiim/issues/344)).

### Changed

- **Dependency**: `pywiim` **3.0.16**.

## [1.1.13] - 2026-12-10

### Fixed

- The **Audio Output Mode** select keeps the speaker's own label and sends that output's mode. On a WiiM Amp running firmware 5.0, **Speaker Out** stays on the speakers. When the speaker does not report a list, Amp Ultra falls back to **Speaker Out**, and a WiiM Amp lists only the output it is using. Requires pywiim 3.0.15.

### Changed

- **Dependency**: `pywiim` **3.0.15**.

## [1.1.12] - 2026-12-10

### Fixed

- The **Audio Output Mode** select uses the outputs the speaker reports. A WiiM Amp and an Audio Pro A10 MkII W show **Speaker Out** instead of Unknown and the streamer jacks ([#270](https://github.com/mjcumming/wiim/issues/270)). When the speaker does not report a list, a WiiM Amp falls back to Speaker Out and a streamer keeps the jacks for that model. Requires pywiim 3.0.14.
- Setting the volume to 29%, 57%, or 58% no longer lands one percent low. Requires pywiim 3.0.14.

### Changed

- **Dependency**: `pywiim` **3.0.14**.

## [1.1.11] - 2026-12-06

### Added

- A **Night mode** switch and **Bass** and **Treble** numbers for an Audio Pro speaker that reports MCU tone controls. Bass and treble run from -5 to +5. The Audio Pro subwoofer register is not a connected subwoofer, so it does not add a subwoofer level. Requires pywiim 3.0.12.

### Changed

- The **Subwoofer** switch, **Main speaker bass** switch, and **Subwoofer Level** number are created when a subwoofer is plugged in. They stay when it is unplugged, and they are unavailable until the status says it is plugged again. Turning the subwoofer output on or off does not remove them. A speaker that cannot have a subwoofer never gets them.
- **Dependency**: `pywiim` **3.0.12**.

### Fixed

- The **Charging** sensor on a WiiM Remote 2 LE stays off when the battery is full and the remote is still on the charger, instead of unknown. Requires pywiim 3.0.12.

## [1.1.10] - 2026-12-05

### Added

- A switch for each DLNA renderer the speaker can cast to with DLNA Out, such as **DLNA Out Living Room** ([#333](https://github.com/mjcumming/wiim/issues/333)). On starts casting to that renderer, off stops it, and several can be on at once. The switches exist only when the speaker supports DLNA Out. A renderer that is listed later, such as a TV that is switched on, gets its switch without a restart, about a minute after the speaker lists it. A renderer the speaker no longer lists keeps its switch, which is unavailable until the renderer is back. Every renderer switch is unavailable while the **DLNA Out** switch is off. Choosing another output in the Audio Output Mode select ends casting, and the switches turn off. A renamed renderer keeps its switch, which shows the new name once the speaker's own list has it; the entity id stays as created. Known limitation: if the speaker gives a renderer a new id (seen once on a WiiM Pro Plus, cause unknown), a new switch appears, and the old one stays unavailable; after a reload of the integration or a restart it can be deleted in its settings. The speaker's diagnostics download has a `dlna_out` section with the renderer ids masked and the names kept. Scanning for renderers and the renderer's volume stay in the app. Requires pywiim 3.0.11. Tested on a WiiM Pro Plus (firmware `Linkplay.4.8.833841`) in Home Assistant 2026.11.3: on and off, several renderers on at once, the unavailable states, a rename showing on the same switch, a TV getting its switch when switched on, and the diagnostics download. Not tested on other models or firmware.
- A **DLNA Out** switch for the **Enable DLNA Out** setting in the WiiM Home app ([#333](https://github.com/mjcumming/wiim/issues/333)). Before, it could only be changed in the app, and while it was off nothing in Home Assistant could bring the renderer switches back. Off ends casting and makes every renderer switch unavailable. On brings them back within about half a minute, and a renderer that was on before starts playing again by itself. The switch exists only when the speaker supports DLNA Out. A change made in the app shows within about a minute (off) or five minutes (on). Known limitation: turning it on while a Bluetooth output is playing, with a renderer still selected from before, leaves the speaker with no sound until a hardware output such as Line Out is chosen in the Audio Output Mode select; the WiiM Home app behaves the same way. Tested on a WiiM Pro Plus (firmware `Linkplay.4.8.833841`) in Home Assistant 2026.11.3.
- Add a **Charging** sensor to the remote device when the remote is rechargeable ([#320](https://github.com/mjcumming/wiim/issues/320)). It is on while the remote charges. Today that is the WiiM Remote 2 LE; a WiiM Voice Remote on replaceable batteries does not get the sensor. It is unavailable while the remote is not connected. Requires pywiim 3.0.11.

### Changed

- The Audio Output Mode select shows **DLNA Out** while the speaker casts to a DLNA renderer, as the WiiM Home app does ([#333](https://github.com/mjcumming/wiim/issues/333)). Before, it kept showing the hardware output, which is silent while casting. DLNA Out is in the list only while casting and cannot be picked to start it; the renderer switches do that. When casting ends, the select returns to the output the speaker had before. The Bluetooth Output sensor's `hardware_output_mode` attribute reads `DLNA Out` in the same case. An output the speaker cannot select now gives a readable error instead of an unexpected one.
- The remote device's model is the name the remote reports, so a WiiM Remote 2 LE shows as "WiiM Remote 2 LE" and no longer as "WiiM Voice Remote". After a different remote is paired to the same speaker, reload the integration to see its name, model and Charging sensor.
- **Dependency**: `pywiim` **3.0.11**. A WiiM speaker that supports DLNA Out and has it enabled in the WiiM Home app is asked for its renderer list once a minute, whether or not it is casting.

## [1.1.9] - 2026-11-29

### Fixed

- The Bluetooth Output sensor's `audio_cast_active` attribute reads the DLNA cast flag ([#331](https://github.com/mjcumming/wiim/issues/331)). Requires pywiim 3.0.7.
- Selecting a switched-off Bluetooth output reports an error. The speaker can still be unavailable while that connect call runs ([#332](https://github.com/mjcumming/wiim/issues/332)). From pywiim 3.0.7.
- Album art can be shown when the server includes a charset on the image type. From pywiim 3.0.7.

### Changed

- **Dependency**: `pywiim` **3.0.7**.

## [1.1.8] - 2026-11-26

### Added

- Add the WiiM Voice Remote as its own device, linked to the speaker ([#320](https://github.com/mjcumming/wiim/issues/320)). It has a **Volume adjustment step** select with the five WiiM Home app choices (Fine Adjustment, Small Step, Medium Step, Large Step, Quick Adjustment), a **Battery** sensor, a **Connected** sensor and a **Signal strength** sensor that is disabled by default. The device exists only when the speaker supports a remote and one is paired, appears without a restart (within about five minutes) when a remote is paired later, and is kept when one poll fails to read it. While the remote is not connected, Battery, Signal strength and the volume adjustment step are unavailable and Connected shows off; while no remote is paired, every entity is unavailable. The remote's own diagnostics download holds a `ble_remote` section with the BLE address masked and the speaker's name; the speaker's download has the same section. Uses pywiim 3.0.6, already pinned. Tested on a WiiM Pro Plus (firmware `Linkplay.4.8.833841`) in Home Assistant 2026.11.2: all five steps set in both directions, Connected off with the batteries out or out of Bluetooth range and on again, every entity unavailable after the remote was forgotten in the app and back on its own after re-pairing. Not tested on other models or firmware.

## [1.1.7] - 2026-11-26

### Fixed

- Subscribe to the speaker's UPnP events again. The subscription was lost when the device layer moved into pywiim in November 2025, so every change waited for the next poll. Play state, volume and track changes now reach Home Assistant when the speaker reports them. Polling is unchanged and remains the fallback: a speaker that rejects the subscription, or a Home Assistant address the speaker cannot reach, behaves as before. The device diagnostics download shows whether the subscription is active and how many events have arrived, under `connection_info.upnp_events`. Requires pywiim 3.0.6. On Home Assistant OS 18.1 (2026.11.3) on a Raspberry Pi, Main Floor Speakers, Master Bedroom, and Outdoor (WiiM Pro, firmware `Linkplay.4.8.833748`, each solo) subscribed. Main Floor Speakers, while playing, had received 22 events, the latest under a minute old. Master Bedroom and Outdoor had received their opening events. Not run with a group or on other models.
- The 15 `wiim.*` actions and the system information page show their names and descriptions. The text existed in `strings.json` but was missing from the English translation file that Home Assistant loads.

### Changed

- The options dialog labels no longer carry emoji. Three labels for options that no longer exist (playing update rate, idle update rate and diagnostic sensors) were removed from the English, French, Norwegian and Serbian translations.
- The **Play Notification** action description no longer says the speaker lowers the music and restores it afterwards. Most firmware doesn't.
- **Dependency**: `pywiim` **3.0.6**.

## [1.1.7-beta.1] - 2026-11-25

Beta. In HACS, open WiiM Audio and turn on **Show beta** to install it. After changing the volume or the track in the WiiM app, the device diagnostics download should show `connection_info.upnp_events.event_count` above zero.

### Fixed

- Subscribe to the speaker's UPnP events again. The subscription was lost when the device layer moved into pywiim in November 2025, so every change waited for the next poll. Play state, volume and track changes now reach Home Assistant when the speaker reports them. Polling is unchanged and remains the fallback: a speaker that rejects the subscription, or a Home Assistant address the speaker cannot reach, behaves as before. The device diagnostics download shows whether the subscription is active and how many events have arrived, under `connection_info.upnp_events`. Requires pywiim 3.0.6, which fixes two faults in its event handling: an event cancelled the task that last refreshed the player, which could interrupt a group join, and a Spotify track change left the title and artist empty. On a WiiM Pro (firmware `Linkplay.4.8.833748`) playing Spotify, the integration's coordinator ran in a Home Assistant core on the same network: it received the events, showed a track change before the next poll, and kept the title. Not yet run in a full Home Assistant install, with a group, or on other models.

### Changed

- **Dependency**: `pywiim` **3.0.6**.

## [1.1.6] - 2026-11-25

### Added

- Add a Standby Timeout select for how long a speaker stays idle before standby. The nine choices match the WiiM Home app, including Never. Requires pywiim 3.0.5 ([#321](https://github.com/mjcumming/wiim/issues/321)). On Home Assistant, Main Floor Speakers, Outdoor, and Master Bedroom (WiiM Pro, firmware `Linkplay.4.8.833748`) and Cabin Speakers showed 2 mins. Main Floor Speakers was set to 30 seconds and restored. Dock Speakers (firmware `4.6.415145`) does not report the setting, so it has no select.

### Changed

- **Dependency**: `pywiim` **3.0.5**.

## [1.1.5] - 2026-11-25

### Fixed

- Keep the playing position sample across polls that match the clock, so a player that stays on `playing` no longer emits `state_changed` once a second ([#324](https://github.com/mjcumming/wiim/issues/324)).

## [1.1.4] - 2026-11-24

### Changed

- Record that new features should prefer daily listening and live readings over set-and-forget app settings. This is guidance, not a ban ([ADR 0010](docs/adr/0010-daily-use-surface.md)).

## [1.1.3] - 2026-11-23

### Added

- Add Serbian translations in Cyrillic and Latin.
- Offer Mono on the Channel select when the player is solo and supports standalone channel mode. Requires pywiim 3.0.3.
- Keep Custom in the EQ preset list while an unsaved graphic EQ is stored and EQ is off.

### Changed

- **Dependency**: `pywiim` **3.0.3**.

## [1.1.2] - 2026-11-04

### Changed

- Report unsupported WiiM YAML configuration through Home Assistant's repair system.
- **Dependency**: `pywiim` **3.0.2**, which cleans up a failed play-state task when its event loop is already closed.

## [1.1.1] - 2026-11-03

### Fixed

- Refresh saved graphic and parametric EQ preset options about every 15 minutes, and retry initially unavailable lists without requiring an integration reload.
- Preserve integer-keyed custom EQ band values and reject incomplete or ambiguous maps instead of silently replacing gains with zero. Invalid gains are reported as Home Assistant errors.

### Changed

- **Dependency**: `pywiim` **3.0.1**.

## [1.1.0] - 2026-11-03

### Fixed

- Correct per-input EQ preset state and discovery, including Audio Pro A10 MkII preset lists ([#187](https://github.com/mjcumming/wiim/issues/187)).
- Show unsaved graphic EQ bands as `Custom`, preserve unknown state, and add `Off` to the parametric preset select, including when no presets are saved. Both EQ controls reconcile after a change ([#301](https://github.com/mjcumming/wiim/issues/301), [#302](https://github.com/mjcumming/wiim/issues/302)).

### Changed

- **Dependency**: `pywiim` **3.0.0**.

## [1.0.117] - 2026-11-03

### Fixed

- **EQ preset stays selected** ([Issue #165](https://github.com/mjcumming/wiim/issues/165)): a chosen graphic EQ preset no longer snaps back to Flat after one minute. Home Assistant keeps the name reported by the device. Off still means EQ is bypassed.

### Changed

- **Dependency**: `pywiim` **2.3.22**.

## [1.0.116] - 2026-10-31

### Added

- **Parametric EQ presets** ([Issue #204](https://github.com/mjcumming/wiim/issues/204)): select saved PEQ presets for the current input in Home Assistant. Reload the device integration after changing saved preset names in WiiM Home.

### Changed

- **Dependency**: `pywiim` **2.3.21**.

## [1.0.115] - 2026-10-30

### Fixed

- **Audio Pro A10 MkII AUX selection** ([Issue #187](https://github.com/mjcumming/wiim/issues/187#issuecomment-6270088302)): consume pywiim's capability-based `auxIn` correction and reported source list. Existing source labels and mode-60 identity are retained. Devices without supporting capability evidence retain their previous behavior. Per-input EQ is tracked separately.

### Changed

- **Dependency**: `pywiim` **2.3.20**.

## [1.0.114] - 2026-10-29

### Fixed

- **Standalone channel selection** ([Issue #291](https://github.com/mjcumming/wiim/issues/291)): on devices with a separate solo channel mode, the Channel select now changes that setting instead of the group channel. Group leaders and members keep their own channel settings. Command and status behavior was verified on WiiM Pros at zero volume; audible verification on the reporter's Pro Plus is still needed.

### Changed

- **Dependency**: `pywiim` **2.3.19**.

## [1.0.113] - 2026-10-26

### Changed

- **Dependency**: `pywiim` **2.3.17**.
- **Device diagnostics** ([pywiim #29](https://github.com/mjcumming/pywiim/issues/29)): `raw_device_info` now comes from pywiim's `DeviceInfo.diagnostics_dict()`. It leaves out the device's IDs, MACs, IPs and Wi-Fi name, and lists any other device keys by name only, without their values. New firmware fields no longer need adding to the redaction list.

### Fixed

- **Network addresses and IDs in diagnostics** ([Issue #289](https://github.com/mjcumming/wiim/issues/289)) — The device diagnostics download no longer shows the Bluetooth and access-point MACs (`BTMAC`, `AP_MAC`), the interface IPs (`eth0`, `eth2`, `apcli0`, `ra0`), the Wi-Fi network name (`essid`), the device IDs `upnp_uuid` and `temp_uuid`, the device IP (`ip`), or a group master's IP and ID (`master_ip`, `master_uuid`). The config entry diagnostics no longer show the device IP inside the saved connection address (`endpoint`) or the SSDP discovery address (`ssdp_info.location`), or the device's UPnP UDN (`capabilities.upnp_udn`). All of these are now redacted, like the MAC and `uuid` already were.

## [1.0.112] - 2026-10-23

### Changed

- **Dependency**: `pywiim` **2.3.16**, including output-channel controls and the Ethernet MAC.
- **Wired device matching** ([Issue #285](https://github.com/mjcumming/wiim/issues/285)): register both Wi-Fi and Ethernet MAC connections so router device trackers can share the speaker's HA device. Device and entity identifiers stay the same.
- **Device page fields** ([Issue #285](https://github.com/mjcumming/wiim/issues/285)) — Model is the friendly name from pywiim (for example WiiM Pro Plus). Model ID is the project code (for example `WiiM_Pro_Plus`), shown only when it differs from the model. Firmware is the device firmware (for example `Linkplay.4.8.827634`), not the pywiim version. Hardware is the device hardware (for example `AmlogicA113`) and is empty when the device does not report it. **Visit device** opens the address pywiim connected with, including HTTP and non-default ports. The IP address is no longer shown as the serial number and is cleared on existing installs. The pywiim version is still in diagnostics and system health.

### Added

- **Channel select** ([Issue #284](https://github.com/mjcumming/wiim/issues/284)): `select.*_channel` with options Stereo, Left and Right, created when pywiim reports `supports_output_channel`. Standalone players and group members reflect channel changes on the next status poll. Device errors become Home Assistant errors. The library calls were tested on four WiiM Pros (`Linkplay.4.8.827634`) and an Arylic Up2Stream AMP V4 (`4.6.415145`), including a two-WiiM group and restoration of the original settings.

### Fixed

- Redact Ethernet MAC addresses from downloaded diagnostics, alongside the Wi-Fi MAC.

## [1.0.111] - 2026-10-18

### Added

- **RoomFit select** ([Issue #283](https://github.com/mjcumming/wiim/issues/283)) — `select.*_room_fit` is created when the device has at least one saved RoomFit profile. Options are Off plus those names. Off turns RoomFit off. Choosing a name loads that profile. The current value is Off while RoomFit is disabled, even if the app still shows the last profile as selected. A device with no saved profiles does not get the entity until the integration is reloaded after the first profile is saved.

### Changed

- **Dependency**: `pywiim` **2.3.15** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.3.13.

## [1.0.110] - 2026-10-17

### Added

- **DAC filter select** ([Issue #282](https://github.com/mjcumming/wiim/issues/282)) — `select.*_dac_filter` is created when the device returns a DAC filter list. The options are the device's names. Choosing one calls `set_digital_filter`. It applies to analog Line Out. Confirmed on a WiiM Pro Plus (`Linkplay.4.8.827634`): six filters, current value Sharp Roll-Off Filter. WiiM Pro and Arylic Up2Stream AMP V4 do not return a list, so they do not get the entity. Thanks to @dariusz-rudzinski.

### Changed

- **Dependency**: `pywiim` **2.3.13** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.3.12.

## [1.0.109] - 2026-10-16

### Fixed

- **Display light state** ([Issue #281](https://github.com/mjcumming/wiim/issues/281)) — `light.*_display` follows the WiiM Sound and WiiM Ultra screen after Home Assistant starts and after the screen is changed in the WiiM app. pywiim reads `getLightOperationBrightConfig` on startup and about every 60 seconds. Until that read succeeds, the light stays unknown. Brightness is the configured level (1–100), including while adaptive brightness is on.

### Changed

- **Dependency**: `pywiim` **2.3.12** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.3.11.

## [1.0.108] - 2026-10-15

### Added

- **WiiM Sound display** ([Issue #281](https://github.com/mjcumming/wiim/issues/281)) — `light.*_display` is created for WiiM Sound as well as the Ultra family. On/off and brightness use the same control as Ultra. Sound Lite has no screen.

### Changed

- **Dependency**: `pywiim` **2.3.11** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.3.10. `supports_display_config` is now true for WiiM Sound.

## [1.0.107] - 2026-10-13

### Changed

- **Dependency**: `pywiim` **2.3.10** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.3.9. `Player.media_codec` now includes the fixed-input codec from UPnP `song:coding_f` when HTTP status has no codec.

### Documentation

- **Audio Quality `codec` attribute** ([PR #280](https://github.com/mjcumming/wiim/pull/280)) — the user guide describes the existing `codec` attribute on `sensor.*_audio_quality`. On HDMI, optical, and line inputs it can show the device codec, for example `ac3`. The last value remains until the source changes or a new codec arrives. Thanks to @Frosbe.

## [1.0.106] - 2026-10-04

### Fixed

- **LED light switches back after turning it on or off** ([Issue #277](https://github.com/mjcumming/wiim/issues/277), [PR #278](https://github.com/mjcumming/wiim/pull/278)) — The LED light read its state with `LED_SWITCH_GET` but wrote with the legacy `setLED:` command, which WiiM firmware ignores. The toggle went back to the device state on the next poll. It now writes with `LED_SWITCH_SET` through pywiim's `set_led_indicator()`, so read and write use the same command. Tested on a WiiM Pro Plus. If the LED command cannot reach the speaker (timeout, no connection, HTTP error), Home Assistant now shows an error instead of reporting success. Thanks to @dariusz-rudzinski.

## [1.0.105] - 2026-10-03

### Breaking

- **Group coordinator is hidden when it is not a group master, instead of `unavailable`.** `media_player.*_group_coordinator` stays available while the speaker is solo or a slave, and Home Assistant hides it. It is shown again when that speaker is the master. `unavailable` now means the speaker cannot be reached. Automations that treated `unavailable` on the coordinator as "not in a group" should use `sensor.*_multiroom_role` or the coordinator attribute `group_status` (`active` / `inactive`). Forming a group while idle does not change the coordinator state. A service call to the coordinator while it is not master fails with an error. A hide you set yourself is left in place.

## [1.0.104] - 2026-10-02

### Fixed

- **Edifier MS50A stuck on Initializing** ([Issue #275](https://github.com/mjcumming/wiim/issues/275)) — Generic LinkPlay speakers whose profile prefers HTTP can still only answer on HTTPS. Setup was deleting that working `https://…:443` endpoint, pywiim probed back to the same address, and saving it reloaded the entry. That loop never left Initializing. A probe that keeps HTTPS is now remembered for the current pywiim version, and setup no longer reloads itself when it saves the endpoint.

### Documentation

- **Edifier MS50A** is listed with the other supported LinkPlay devices.

## [1.0.103] - 2026-09-27

### Fixed

- **Audio Pro MkII group stays idle while playing** ([Issue #274](https://github.com/mjcumming/wiim/issues/274)) — delivered via pywiim **2.3.9**. MkII masters such as the Audio Pro Drumfire D-2 do not report transport state over HTTP. The library now reads it with the same UPnP poll already used for volume. Group members follow the master, so they leave `idle` once the master is playing.

### Changed

- **Dependency**: `pywiim` **2.3.9** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.3.7.

## [1.0.102] - 2026-09-16

### Fixed

- **Offline speaker stalls all coordinator polling** ([Issue #273](https://github.com/mjcumming/wiim/issues/273)) — delivered via pywiim **2.3.7**. One unreachable device no longer makes every other speaker's poll take 10–15s (WiFi Direct role inference no longer live-queries other hosts). Hard connect failures fail fast instead of a 16s retry loop.

### Changed

- **Dependency**: `pywiim` **2.3.7** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.3.6.

## [1.0.101] - 2026-09-12

### Added

- **EQ Preset select entity** ([Issue #272](https://github.com/mjcumming/wiim/issues/272)) — when `player.supports_eq` is true, create `select.{device}_eq_preset` from `player.eq_presets` / `player.set_eq_preset()`. Same control as media player sound mode (including **Off**).

### Documentation

- README: document the EQ Preset select and remove the phantom **Sound Mode** select (EQ is media player sound mode, not a second select).

## [1.0.100] - 2026-08-20

### Fixed

- **Firmware Update button looked like a no-op** — Clicking **Update** starts the speaker OTA immediately, but Home Assistant clears `in_progress` when the start command returns, and regular coordinator polls skip device info (so they never see the new firmware). The dialog could show **Update available** with the old version while the speaker was still flashing or after a successful reboot. Install tracking now continues in a background task after that service returns, pauses coordinator polling during OTA, and only finishes when `player.refresh(full=True)` shows a new firmware string. Idle `progress: 0` is no longer shown as 0%.

### Documentation

- GitHub/HACS landing docs: list Sound / Sound Lite (and Amp Ultra), document Speaker Out and `BT: …` output selection, and document PlayQueue enqueue (`play_media` `enqueue`) plus `queue_position` / `queue_count`. Source names now described as following the WiiM app.

### Changed

- **Dependency**: `pywiim` **2.3.6** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.3.5. Documentation-only library release (Sound / Sound Lite Speaker Out and PlayQueue API notes).

## [1.0.99] - 2026-08-17

### Fixed

- **WiiM Sound Lite audio output modes** ([Issue #270](https://github.com/mjcumming/wiim/issues/270)) — delivered via pywiim **2.3.5**. Sound / Sound Lite show **Speaker Out** instead of Line/Optical/Coax. Speaker Out is hardware mode 7 (`source=0`); Bluetooth Out is the same hardware with `source=1`. Amp Ultra HDMI (also mode 7) is unchanged.

### Changed

- **Dependency**: `pywiim` **2.3.5** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.3.4.

## [1.0.98] - 2026-08-16

### Fixed

- **Queue position/count missing on media player** ([Issue #268](https://github.com/mjcumming/wiim/issues/268)) — expose `queue_position` and `queue_count` from pywiim on the media player entity attributes (documented in the user guide but previously never wired). Values come from pywiim (`plicurr`/`plicount`, or the PlayQueue overlay).
- **Stale title after source change** ([Issue #263](https://github.com/mjcumming/wiim/issues/263)) — delivered via pywiim **2.3.4**. Stream → Spotify shows the new title on the first poll; leftover Spotify → radio titles stay cleared; `play_url()` filename fallback works for `custompushurl`.
- **Slave volume/mute from buttons and the app** ([Issue #269](https://github.com/mjcumming/wiim/issues/269)) — delivered via pywiim **2.3.4**. Slave polls write volume/mute into the synchronizer so HA sees hardware/app changes.

### Changed

- **Dependency**: `pywiim` **2.3.4** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.3.2. Delivers PlayQueue auto-advance and queue overlay ([Issue #268](https://github.com/mjcumming/wiim/issues/268)), the remaining #263 leftover-guard fix, and slave volume/mute from buttons ([Issue #269](https://github.com/mjcumming/wiim/issues/269)).

## [1.0.97] - 2026-08-15

### Fixed

- **Powered-off devices still stay `idle`** ([Issue #259](https://github.com/mjcumming/wiim/issues/259)) — connect failures after retries (`Cannot connect to host` / `Connect call failed`) now raise `UpdateFailed` so the entity goes `unavailable` instead of returning cached `idle`. pywiim **2.3.2** also raises `WiiMConnectionError` after exhausted connect retries.
- **Stale title / art after source change** ([Issue #263](https://github.com/mjcumming/wiim/issues/263)) — delivered via pywiim **2.3.2**. The synchronizer no longer falls back to leftover firmware fields on the raw status model after it has already cleared title/artist/album/art.

### Changed

- **Dependency**: `pywiim` **2.3.2** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.3.1.

## [1.0.96] - 2026-08-15

### Fixed

- **Powered-off / stopped devices report the wrong state** ([Issue #259](https://github.com/mjcumming/wiim/issues/259)) — coordinator poll failures that mean the device is unreachable (`WiiMConnectionError`, `WiiMTimeoutError`, or “device unreachable”) now raise `UpdateFailed` so entities go `unavailable` instead of keeping the last `paused` state. pywiim **2.3.1** also maps HTTP/UPnP `stop` / `stopped` / `none` to `idle` instead of `pause`.
- **Stale title / artist / duration after source change** ([Issue #263](https://github.com/mjcumming/wiim/issues/263)) — the media player no longer keeps the previous track’s duration when pywiim reports `None` or `0`. pywiim **2.3.1** clears leftover firmware metadata on source change.
- **Queue enqueue on WiiM Pro / Pro Plus** ([Issue #264](https://github.com/mjcumming/wiim/issues/264)) — `enqueue: add` requires `supports_queue_add`. pywiim **2.3.1** reports that for AVTransport `AddURIToQueue` **or** WiiM PlayQueue enqueue actions. `get_queue` is no longer described as Amp/Ultra + USB only. Verified on a WiiM Pro through Home Assistant.
- **WiiM Amp reboot no-op** ([Issue #260](https://github.com/mjcumming/wiim/issues/260)) — delivered via pywiim **2.3.1**. If `reboot` returns `unknown command`, the library tries `StartRebootTime:1` then `StartRebootTime:0` and caches the working command.
- **Audio Pro C5 MkII stuck initializing** ([Issue #266](https://github.com/mjcumming/wiim/issues/266)) — delivered via pywiim **2.3.1**. Vendor detection now matches `c5` and compact `AudioPro` names so C5 MkII gets the Audio Pro MkII profile.

### Added

- **Main speaker bass switch** ([Issue #265](https://github.com/mjcumming/wiim/issues/265)) — when `player.supports_subwoofer` is true, expose a “Main speaker bass” switch so automations can send bass to the mains when the subwoofer is off. Delivered via pywiim **2.3.1** `Player.set_main_speaker_bass()`.

### Changed

- **Dependency**: `pywiim` **2.3.1** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.3.0.

## [1.0.95] - 2026-07-06

### Added

- **Input selection with custom names** ([Issue #257](https://github.com/mjcumming/wiim/issues/257)) — delivered via pywiim
  **2.3.0**. On WiiM devices the source dropdown now reflects the WiiM app configuration:
  - Inputs you **renamed** in the WiiM app (e.g. Optical → "Optical Mike") show that custom label in the source list and as the
    current source. Selecting the renamed source still works, and existing automations that use the old name (e.g. "Optical In")
    or canonical name keep working.
  - Inputs you **disabled** in the WiiM app are hidden from the source list (the currently active source is always shown).
  - The device's **authoritative input list** replaces model-based guessing, so physical inputs that were previously missing now
    appear.

  These enhancements use read-only WiiM APIs and are WiiM-only; other LinkPlay/OEM devices keep their existing source behavior.

### Changed

- Bumped the pinned pywiim requirement to **2.3.0**.

## [1.0.94] - 2026-06-30

### Fixed

- **ARYLIC H50 HTTPS endpoint recovery** — If an HTTPS-only H50 entry already had its cached endpoint removed by the
  HTTP-first self-heal path, setup now restores `https://host:443` from cached HTTPS-only capabilities and passes that endpoint
  to pywiim. This covers entries stuck retrying dead HTTP:80 after the working HTTPS endpoint was wiped.
- **Long local / USB media durations** ([Issue #251](https://github.com/mjcumming/wiim/issues/251)) — delivered via pywiim
  **2.2.17**. Source-aware `curpos` / `totlen` parsing keeps local URL playback and USB tracks in millisecond units even when
  the raw duration exceeds the old heuristic threshold, so very long tracks no longer collapse to tiny durations or produce false
  position-greater-than-duration warnings. WiiM Ultra `UDisk*` playback now reports canonical source `usb`.
- **HA Core 2026.6 dependency install retry path** ([Issue #253](https://github.com/mjcumming/wiim/issues/253)) — bumped the
  pinned pywiim requirement to **2.2.19** so Home Assistant retries dependency installation with a fresh requirement string on
  Python 3.14 installs that cached a failed `pywiim==2.2.16` attempt.

### Changed

- **Dependency**: `pywiim` **2.2.19** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.2.16.

## [1.0.93] - 2026-06-27

### Fixed

- **Status LED log noise** — The LED light entity now initializes from pywiim's cached `led_indicator_on` state instead of
  issuing its own `get_led_indicator()` read when Home Assistant adds the entity. This removes the `custom_components/wiim/light.py`
  warning path for devices where pywiim falls back to assuming the LED is on.
- **Coordinator LED fallback warning spam** — The coordinator installs a narrow log filter for pywiim's known
  `LED indicator read not available ... assuming on` fallback message so Home Assistant no longer surfaces routine LED read
  fallback polling as a custom-integration warning. Other pywiim warnings remain visible.
- **ARYLIC H50 HTTPS-only setup loop** — The Issue #248 stale-endpoint self-heal now preserves a cached HTTPS endpoint when
  cached capabilities identify an HTTPS-only device (`securemode: 1`, `security: https/...`, or `ARYLIC_H50`). This prevents
  working `https://host:443` entries from being wiped and re-probed as dead HTTP:80 endpoints.

## [1.0.92] - 2026-06-20

### Fixed

- **WiiM Ultra / Amp Ultra display reported "on" but panel stayed dark** ([Issue #250](https://github.com/mjcumming/wiim/issues/250)) — delivered via pywiim **2.2.16**. Turning the LCD back on could register as enabled while the panel stayed dark and adaptive brightness was silently disabled until toggled in the WiiM app. pywiim now sends the full `setLightOperationBrightConfig` payload and defaults `auto_sense_enable=1` when turning the display on so the screen actually relights.

### Changed

- **Dependency**: `pywiim` **2.2.16** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.2.15.

## [1.0.91] - 2026-06-18

### Fixed

- **Arylic HTTP-first devices still pinned to HTTPS:443** ([Issue #248](https://github.com/mjcumming/wiim/issues/248)) — Follow-up to 1.0.90. pywiim **2.2.15** fixes the remaining persistence gap: the poll/coordinator client now orders its probe list by the device's `protocol_priority` (so an Arylic device probes and persists HTTP directly without re-detection), and `_probe_and_cache_endpoint()` syncs the client port to the cached endpoint so discovery no longer mis-persists HTTPS. Integration side: a previously mis-persisted `https://…:443` endpoint is treated by pywiim as explicit user intent and would never be re-probed, so setup now **drops a stored HTTPS endpoint when the device's capabilities prefer HTTP** and lets pywiim re-probe and re-persist HTTP once. Already-affected devices self-heal on the next restart — no delete/re-add required.

### Changed

- **Dependency**: `pywiim` **2.2.15** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.2.14.

## [1.0.90] - 2026-06-17

### Fixed

- **Arylic polling performance and device detection** ([Issue #248](https://github.com/mjcumming/wiim/issues/248)) — delivered via pywiim **2.2.14**.
  Arylic devices that answered on slow HTTPS:443 had that endpoint cached permanently even when plain HTTP was ~10× faster; the client now re-points to HTTP when the device profile prefers it and HTTP responds. S10+ (`S10P_WIFI`) is correctly identified as Arylic instead of `linkplay_generic`. Devices that return a non-JSON `unknown command` body for `getMetaInfo` no longer retry it every poll cycle.

### Changed

- **Dependency**: `pywiim` **2.2.14** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.2.13.

## [1.0.89] - 2026-06-13

### Fixed

- **Cover art one track behind** ([Issue #245](https://github.com/mjcumming/wiim/issues/245)) — delivered via pywiim **2.2.13**.
  On the HTTP polling path (used when UPnP eventing is degraded), the track-change signal was consumed by the EQ/source trigger
  logic before the artwork enrichment could read it, so a valid-but-stale previous-track artwork URL was never refreshed and the
  media image stayed one track behind. pywiim now computes the track-change edge once per refresh and threads it to every
  consumer, so `getMetaInfo`/`GetInfoEx` enrichment runs on each track change.

### Changed

- **Dependency**: `pywiim` **2.2.13** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`), up from 2.2.11.

- **Internal cleanup**: removed dead cover-art fallback code now that pywiim's `Player.media_image_url` always returns a value
  (a real URL or the WiiM-logo sentinel, never `None`). The `wiim://cover-art/<hash>` / `wiim://group-cover-art/<hash>`
  placeholder branches and the `_generate_cover_art_hash` helper in `media_player_base.py` / `group_media_player.py` were
  unreachable and were dropped. Behaviour is unchanged: `media_image_remotely_accessible` is `False`, so Home Assistant still
  fetches bytes via `async_get_media_image()` → `fetch_cover_art()`, and `media_image_hash` (now `sha256(url)`) still changes per
  track because pywiim keys the URL by track identity. Verified via live + DLNA-controller probing for
  [Issue #245](https://github.com/mjcumming/wiim/issues/245) that pywiim surfaces fresh artwork on every track change.

## [1.0.88] - 2026-06-11

### Fixed

- **Arylic artwork stuck on first track** ([Issue #244](https://github.com/mjcumming/wiim/issues/244)) — pywiim now forces
  `GetInfoEx` on track changes even when HTTP `getMetaInfo` returns a valid-looking but stale artwork URL. This targets the
  remaining case where Home Assistant saw titles advance from track to track while the media image stayed on the first loaded cover.

### Changed

- **Dependency**: `pywiim` **2.2.11** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`). The integration remains
  a thin consumer of pywiim media image state; no Home Assistant-side artwork workaround was added.

## [1.0.87] - 2026-06-08

### Fixed

- **Arylic grouped playback artwork** ([Issue #244](https://github.com/mjcumming/wiim/issues/244)) — pywiim now refreshes
  `GetInfoEx` enrichment on track changes even when the previous track left behind a valid-looking artwork URL. Master players
  propagate metadata to slaves after enrichment, and propagated metadata is applied even when a slave reports idle/paused state.

### Changed

- **Dependency**: `pywiim` **2.2.10** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`). This is an upstream
  library fix; the Home Assistant integration remains a thin wrapper around pywiim media image state.

## [1.0.86] - 2026-06-08

### Fixed

- **Arylic paused album art** ([Issue #244](https://github.com/mjcumming/wiim/issues/244)) — pywiim now keeps
  `GetInfoEx` artwork in the UPnP metadata lane and allows explicit enrichment metadata to apply while playback is paused,
  preventing Arylic/LinkPlay devices from falling back to the embedded WiiM logo when paused tracks still expose album art.

### Changed

- **Dependency**: `pywiim` **2.2.9** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`). Verified against
  a real Arylic UP2STREAM AMP V4 on `192.168.6.95` while paused: `GetInfoEx` returned Spotify album art and
  `Player.media_image_url` retained the artwork URL.

## [1.0.85] - 2026-06-05

### Fixed

- **Discovery false positives** ([Issue #241](https://github.com/mjcumming/wiim/issues/241)) — Config flows now treat pywiim
  `validate_device()` results with `validated=False` as validation failures. SSDP/Zeroconf/internal discovery abort quietly for
  non-WiiM hosts, while manual IP, missing-device, and reconfigure flows stay on the form with a connection error instead of creating
  IP-named entries.

### Changed

- **Dependency**: `pywiim` **2.2.8** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`). Upstream adds
  `validate_device_strict()` for exception-style validation in manual setup flows while preserving soft validation for discovery scans.

## [1.0.84] - 2026-06-05

### Fixed

- **Arylic album art follow-up** ([Issue #244](https://github.com/mjcumming/wiim/issues/244)) — pywiim 2.2.7 fixes the `GetInfoEx` fallback introduced in 2.2.6 so parsed artwork is exposed through `Player.media_image_url`. It also tries raw SOAP when the advertised UPnP action returns no usable artwork and tolerates bare `&` characters in DIDL metadata.

### Changed

- **Dependency**: `pywiim` **2.2.7** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`). No integration protocol workaround was added; the HA media image path remains the existing pywiim-backed `media_image_url` / `fetch_cover_art()` flow.

## [1.0.83] - 2026-06-05

### Fixed

- **Arylic album art** ([Issue #244](https://github.com/mjcumming/wiim/issues/244)) — Cover art on Arylic and other generic LinkPlay devices that omit artwork from HTTP status now comes from pywiim’s UPnP `GetInfoEx` fallback. No HA integration workaround; existing `media_image_url` / `fetch_cover_art()` path unchanged.

### Changed

- **Dependency**: `pywiim` **2.2.6** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`). Upstream adds guarded `GetInfoEx` metadata enrichment, UPnP description probing on port `59152`, and fixes WiiM Amp Chromecast sessions reporting `source=bluetooth` when `vendor=CAST` ([pywiim#19](https://github.com/mjcumming/pywiim/issues/19)); see [pywiim CHANGELOG](https://github.com/mjcumming/pywiim/blob/main/CHANGELOG.md).

## [1.0.82] - 2026-05-19

### Fixed

- **12V trigger sync** ([Issue #240](https://github.com/mjcumming/wiim/issues/240)) — pywiim now polls and caches `player.trigger_out_on` on a configuration-tier interval, so the HA switch stays aligned when the trigger changes in WiiM Home or from playback automation.
- **Status LED state** — The LED light entity reads cached `player.led_indicator_on` on coordinator updates (and fetches once at startup), matching pywiim’s corrected `LED_SWITCH_GET` read path instead of staying stuck “on”.

### Changed

- **Dependency**: `pywiim` **2.2.5** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`). Upstream adds slow polling for 12V trigger and status LED caches; fixes status LED read always reporting on; see [pywiim release v2.2.5](https://github.com/mjcumming/pywiim/releases/tag/v2.2.5).

## [1.0.81] - 2026-05-14

### Fixed

- **WiiM Ultra subwoofer / 12V trigger polling** ([Issue #239](https://github.com/mjcumming/wiim/issues/239)) — Subwoofer switch, subwoofer level, 12V trigger, and channel balance entities now read cached pywiim state during coordinator listener updates instead of issuing slow HTTP status reads on every update wave. Initial setup and explicit user actions can still refresh/confirm state, while routine configuration-style polling remains owned by pywiim or a throttled owner. Coordinator refresh callbacks are also suppressed during timed refreshes so one poll produces one Home Assistant entity update pass.

## [1.0.80] - 2026-05-14

### Changed

- **Logging** — Routine setup, platform registration, coordinator polling for unreachable devices, discovery flow, group volume/mute connection blips, cover art misses, and similar paths now use **DEBUG** (or a single concise **INFO** per successful device setup). **INFO** remains for outcomes operators care about (for example **WiiM ready**, host rebind, firmware install started, reboot sent, pywiim version mismatch). Use **`logger: custom_components.wiim: debug`** when troubleshooting.

## [1.0.79] - 2026-05-11

### Changed

- **Dependency**: `pywiim` **2.2.4** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`). Upstream adds `loop_mode_scheme` in capabilities, fixes status LED and WiiM Ultra shuffle/repeat mapping, and tightens 12V trigger capability detection; see [pywiim CHANGELOG](https://github.com/mjcumming/pywiim/blob/main/CHANGELOG.md).

## [1.0.78] - 2026-04-24

### Changed

- Release version 1.0.78
- **Dependency**: `pywiim` **2.2.3** (`manifest.json`, `pywiim-version.txt`, `requirements_dev.txt`).

### Fixed

- **Qobuz Connect playback state and timeline** ([Issue #222](https://github.com/mjcumming/wiim/issues/222)) — Home Assistant now reflects playing state, position, and duration when using Qobuz Connect, via upstream pywiim 2.2.3 (HTTP `status` / mode handling and HTTP vs UPnP merge for this source).

## [1.0.77] - 2026-04-20

### Changed

- Release version 1.0.77
- **Dependency**: `pywiim` **2.2.2** (manifest and `pywiim-version.txt`).
- **ADR 0007** — [Strict capability gating](docs/adr/0007-capability-gating-strict-contract.md): firmware install gating and related diagnostics/sensor fields read **`player.client.capabilities`** via **`capability_flags`** (no `getattr(player, "supports_firmware_install", …)` in the update platform).
- **Subwoofer entities** — Switch and level number are created whenever **`player.supports_subwoofer`** (pywiim capability / `client.capabilities`) is true. The integration no longer uses **`plugged`** or cached status to decide whether to register those entities (physical connection remains visible in diagnostics and state).
- **Media player extra attributes** — `capabilities.subwoofer` mirrors **`player.supports_subwoofer`** for debugging/automations.
- **Group slaves and `supported_features`** ([Issue #223](https://github.com/mjcumming/wiim/issues/223)) — Slave `media_player` entities again advertise `PLAY_MEDIA`, `BROWSE_MEDIA`, `MEDIA_ANNOUNCE`, `SELECT_SOURCE`, `CLEAR_PLAYLIST`, and `MEDIA_ENQUEUE` (when the device supports queue add), so third-party consumers that gate on these bits (for example Music Assistant) can register slaves. **Trade-off:** notification or URL playback targeted at a **slave** may still **remove it from the multiroom group** on LinkPlay/WiiM firmware; prefer **master** or **`media_player.*_group_coordinator`** for group-wide TTS. Documented in [ADR 0005](docs/adr/0005-slave-supported-features.md); user docs updated accordingly.
- **Architecture Decision Records** — Added [docs/adr/](docs/adr/README.md) (template + ADRs **0001–0003** migrated from the architecture decision table, **0005** for slaves). [ARCHITECTURE.md](docs/ARCHITECTURE.md) decision log now links here; git shows `ARCHITECTURE.md` was first added **2025-11-30** while the table used **2025-11-28**.

### Fixed

- **Capability refresh after firmware OTA** ([Issue #224](https://github.com/mjcumming/wiim/issues/224)) — Setup compared live firmware to cached metadata but the coordinator lacked `update_capabilities`, and pywiim skipped re-probing for pre-seeded clients. The coordinator now implements `update_capabilities` (runtime dict, client sync, `PollingStrategy` rebuild). When firmware differs from cache, setup calls `WiiMClient._detect_capabilities(force=True)` when the installed pywiim supports it; older pywiim falls back to `_detect_capabilities()` without `force` until upgraded.
- **System health blocked the event loop** ([Issue #226](https://github.com/mjcumming/wiim/issues/226)) — Resolving the installed `pywiim` version for the System Health panel now uses the same executor-backed path as diagnostics, so Home Assistant no longer warns about blocking `open()` calls on the main thread.

## [1.0.76] - 2026-03-30

### Changed

- Release version 1.0.76
- **Dependency update**: `pywiim` **2.1.98** — WiiM Ultra LCD `set_display_enabled(True)` now defaults to full brightness on the device; optional `default_bright` (1–100) is supported. See upstream [API_REFERENCE](https://github.com/mjcumming/pywiim/blob/main/docs/integration/API_REFERENCE.md) Display section.

### Fixed

- **WiiM Ultra display turns on at minimum brightness** ([Issue #213](https://github.com/mjcumming/wiim/issues/213)) — The Display light now always calls `set_display_enabled(True, default_bright=…)` with HA brightness mapped to **1–100**, so a simple "on" uses 100% on the device instead of only `disable=0` with implicit minimum brightness.

### Documentation

- **TTS / notifications and multiroom** — Documented that announcements targeted at the **master** (or group coordinator) play on **all slaves** in the group; **`play_media` / `announce` / `tts.speak` are not offered on slave `media_player` entities** because playing a notification **directly on a slave** would **unjoin** it from the group on LinkPlay/WiiM firmware. Updated [TTS Guide](docs/TTS_GUIDE.md), [User Guide](docs/user-guide.md), and [FAQ](docs/faq-and-troubleshooting.md). Removed outdated `tts_behavior` / “delegate to slave” examples that did not match the integration.
- **Developer guide** — `development/HA_INTEGRATION_GUIDE.md` review date and pywiim 2.1.98 display API note.

## [1.0.74] - 2026-03-20

### Changed

- Release version 1.0.74

### Fixed

- **12V trigger & Subwoofer switches unavailable** (Issue [#205](https://github.com/mjcumming/wiim/issues/205)) – pywiim returns `SubwooferStatus` (dataclass) from `get_subwoofer_status()`; the integration now reads both legacy dict and `SubwooferStatus` via `subwoofer_helpers`. Subwoofer level number and diagnostics use the same helpers. 12V trigger uses `Player.get_trigger_out_status()` / `set_trigger_out()` so state stays in sync with the player cache.
- Thanks to [@jannylund](https://github.com/jannylund) for [PR #210](https://github.com/mjcumming/wiim/pull/210), which independently diagnosed the `SubwooferStatus` vs dict mismatch for subwoofer level.


## [1.0.73] - 2026-03-17

### Changed

- Release version 1.0.73


## [1.0.72] - 2026-03-10

### Added

- **Display entity (WiiM Ultra)** – New light entity `light.{device}_display` for WiiM Ultra LCD screen (on/off and brightness). Only created when the device supports display config (pywiim 2.1.95+).

### Changed

- Release version 1.0.72
- **Dependency Update**: Updated `pywiim` library to 2.1.95
- **LED entity (legacy)** – Front-panel LED is now **on/off only**; brightness control removed to match actual device behavior. Entity ID unchanged (`light.{device}_led`).

### Fixed

- **Coordinator / “does not report a color mode” (Issue [#200](https://github.com/mjcumming/wiim/issues/200))** – LED light entity now reports `color_mode` so Home Assistant no longer raises and coordinator updates complete without errors.

## [1.0.71] - 2026-03-04

### Changed

- Release version 1.0.71
- **Dependency Update**: Updated `pywiim` library to 2.1.93

### pywiim 2.1.91–2.1.93 (library updates)

- **2.1.93**: Base API now returns consistent `ApiResponse(parsed, raw)` from requests; `Player.get_subwoofer_status()` returns `SubwooferStatus` (attribute access) instead of raw dict.
- **2.1.92**: `play_notification(url, force_interrupt=True)` — optional `force_interrupt` uses `play_url` so TTS is guaranteed audible when prompt path is unreliable; `linkplay_radio` in source capabilities with notification fallback; TTS troubleshooting and integration work list in library docs; notification docs no longer overclaim duck/resume for `playPromptUrl`.
- **2.1.91**: New `get_debug_info()` on client (DiagnosticsAPI) for device debug info (e.g. system_ready, slave_status, play_status) for diagnostics and troubleshooting; optional endpoint, unsupported devices reported as warnings.

## [1.0.70] - 2026-03-03

### Changed

- Release version 1.0.70
- **Real-world multiroom test tooling**: `test-multiroom-comprehensive.py` now supports dynamic device discovery, `--mode external`, subnet-aware external join sweeps, and direct device API probing across common HTTP/HTTPS ports.
- **Pre-release messaging**: `scripts/pre-release-check.py --realworld-full` help text now explicitly documents external/API group-sync validation.
- **Testing docs**: Updated `scripts/README.TESTING.md` to reflect expanded multiroom coverage and new test modes.

### Fixed

- **Pytest async fixture compatibility**: Removed legacy `event_loop` fixture override from `tests/conftest.py` to rely on current pytest/HA plugin behavior.

## [1.0.69] - 2026-03-03

### Changed

- Release version 1.0.69

### Fixed

- **Media browser robustness**: Fixed failures when Home Assistant media source browse responses are missing optional attributes (for example `domain`) and when preset metadata contains non-numeric preset numbers. Unexpected browse exceptions are now surfaced as `BrowseError` instead of leaking raw exceptions.

## [1.0.68] - 2026-03-03

### Changed

- Release version 1.0.68


## [1.0.67] - 2026-03-02

### Changed

- Release version 1.0.67


## [1.0.66] - 2026-03-02

### Added

- **12V trigger switch** (pywiim 2.1.89+): New switch entity "12V trigger" for WiiM Ultra / Pro / Pro Plus to turn the 12V trigger output on or off (e.g. to power amplifiers). Requires pywiim 2.1.90.
- **Optional track index for Play Preset** (Issue [#191](https://github.com/mjcumming/wiim/issues/191)): Service `wiim.play_preset` now accepts an optional `index` parameter (1-based) to start playback at a specific track in the preset's playlist. Omit `index` to resume from the last position (unchanged behavior).

### Changed

- Release version 1.0.66
- **Dependency Update**: Updated `pywiim` library to 2.1.90 (includes play_preset index and 12V trigger API from pywiim 2.1.89/2.1.90).

## [1.0.65] - 2026-02-23

### Changed

- Release version 1.0.65
- **Dependency Update**: Updated `pywiim` library to 2.1.86

### Fixed

- **Scene restore source fallback for non-selectable sources** (Issue #189): Restoring a scene captured while playing service-managed sources (for example Spotify Connect) no longer fails with `Source 'Spotify' is not available for this device`. The integration now treats non-selectable source restore requests as a no-op and continues scene restoration. Service-managed streaming sessions are not directly restartable via source selection and may require manual/app-level resume.
- **Tests**: Service/action tests now pass by ensuring the `http` component is set up before the WiiM config entry and by aligning the storage mock with the current Home Assistant `Store._async_write_data(self, data)` signature.

## [1.0.64] - 2026-02-15

### Changed

- Release version 1.0.64
- **Dependency Update**: Updated `pywiim` library to 2.1.84

## [1.0.63] - 2026-02-14

### Changed

- Release version 1.0.63
- **Dependency Update**: Updated `pywiim` library to 2.1.83
- **Source Display Compatibility**: Updated source handling for pywiim 2.1.82+ where `player.source` is now a stable id and `player.source_name` is the UI-ready display name (Home Assistant continues to show Title Case source names)

### Fixed

- **USB Out / Audio Output Selection**: Pulled in pywiim 2.1.83 fixes correcting USB Out hardware mode (WiiM Ultra) and removing invalid HDMI Out option on Ultra

## [1.0.62] - 2026-02-13

### Changed

- **Dependency Update**: Updated `pywiim` library to 2.1.81
- **Announcement Routing**: TTS announcements now use pywiim's source-aware `play_notification()` which automatically selects the best playback method based on the current audio source

### Fixed

- **TTS Announcements on Spotify/AirPlay/Bluetooth/Physical Inputs**: Announcements (e.g. TTS via `media_player.play_media` with `announce: true`) previously used firmware `playPromptUrl` which silently fails for Spotify Connect, AirPlay, Bluetooth, and physical inputs (Line-In, Optical). pywiim 2.1.81 now detects unsupported sources and falls back to direct URL playback so the user always hears the announcement. Original media will be interrupted for these sources (firmware limitation).
- **TTS Announcements on Network/USB Sources**: For native sources (WiFi streams, USB, TuneIn, etc.), announcements continue to use firmware `playPromptUrl` which ducks current audio, plays the notification, and auto-resumes — no interruption.

## [1.0.61] - 2026-02-12

### Changed

- Release version 1.0.61

### Fixed

- **Reconfigure UUID Handling**: Fixed reconfigure flow for legacy entries that used IP address as `unique_id`. Reconfigure now migrates those entries to canonical device UUID after validation, then updates host/IP successfully.
- **Reconfigure Success Message**: Added missing `reconfigure_successful` translation keys so Home Assistant shows a proper localized success message instead of raw key text.

## [1.0.60] - 2026-02-12

### Changed

- Release version 1.0.60
- **Dependency Update**: Updated `pywiim` library to 2.1.80

### Fixed

- Pulled in upstream `pywiim` fixes from 2.1.80 addressing:
  - package `__version__` mismatch (module reported `2.1.58` while distribution metadata was newer)
  - `timeSync` non-JSON response handling that could surface as a sync-time error in Home Assistant service calls
- **Host Rebind on DHCP IP Change**: When setup fails due to connectivity and the configured host is stale, the integration now attempts UUID-based rediscovery and automatically updates `CONF_HOST` (clearing stale cached endpoint) before retrying setup.
- **Reconfigure Legacy UUID Migration**: Reconfigure now accepts entries that historically used IP address as `unique_id`, migrates them to canonical device UUID after validation, and then updates host.

### Testing

- Ran real-world validation with `python scripts/test-automated.py --config scripts/test.config --mode full`.
- Result: 13/16 tests passed.
  - `sync_time` now passes end-to-end (no `Invalid JSON response ... timeSync` errors observed).
  - Remaining failures are unchanged service-capability/source-availability issues on `media_player.dock` (`media_pause`, `volume_set`, and no selectable sources).

## [1.0.59] - 2026-02-12

### Changed

- Release version 1.0.59
- **Dependency Update**: Updated `pywiim` library to 2.1.79

### Testing

- Ran real-world device validation with `python scripts/test-automated.py --config scripts/test.config --mode full` against Home Assistant + physical WiiM devices.
- Result: 13/16 tests passed.
  - Failures were environment/service-capability specific on `media_player.dock` (`media_pause`, `volume_set`, and source selection not supported/no sources available at test time), not dependency install failures.

## [1.0.58] - 2026-02-11

### Changed

- Release version 1.0.58

### Fixed

- **Issue #160 Hardening**: Integration setup now validates runtime `pywiim` version and blocks startup when an older library is loaded.
  - Requires exact runtime version `pywiim 2.1.79` (prevents stale environments from silently missing USB Out behavior fixes).
  - Added explicit setup error guidance to restart Home Assistant so dependency updates are applied.

### Changed

- **Dependency Update**: Updated `pywiim` library to 2.1.78

  **pywiim 2.1.77:**

  - **User-friendly WiiMConnectionError when device unreachable** - When protocol probe fails because the device is unreachable (connection refused, timeout, WSL2/firewall), pywiim now raises a clear "Device unreachable" message instead of "No working protocol/port found". Helps users distinguish connectivity issues from protocol configuration problems.

  **pywiim 2.1.76:**

  - **Discovery protocol reporting** - Results now show `https` when validation confirms API connectivity on HTTPS ports (443/4443/8443)
  - **Chromecast source classification** - Chromecast/Google Cast sessions no longer present as Bluetooth when devices report `mode=5`; now map to network (`wifi`) source
  - **HTTP/UPnP volume conflict resolution** - WiiM profile now prefers UPnP for `volume` and `mute`, so real-time UPnP events are not overridden by older-but-fresh HTTP poll values
  - **UPnP volume unit consistency** - RenderingControl volume events now use the same internal 0-100 scale as HTTP parsing, fixing incorrect values from double normalization

## [1.0.57] - 2026-01-31

### Added

- **Turn Off Media Player** (Issue #180): `media_player.turn_off` now stops playback and clears displayed media state so the entity shows as "off" with no track info (similar to Google Cast).
  - Use case: Universal Media Player (WiiM + AVR). When switching the AVR to TV, the WiiM entity no longer shows the last song.
  - Applies to both individual speaker and group coordinator entities.

### Fixed

- **Restart / Reboot No-Response Treated as Success** (Issue #179): The Restart button and `wiim.reboot_device` service no longer surface "Didn't receive expected OK" (or similar) as a user error.
  - After sending the reboot command, the device often drops the connection before responding; that is now treated as success (command sent, device may have already rebooted).
  - Applies to both the maintenance Reboot button and the `wiim.reboot_device` service call.

### Documentation

- **TTS Guide**: Documented that WiiM does not support `playPromptUrl` (announcement endpoint). The integration uses `setPlayerCmd:play` instead; TTS replaces current content rather than ducking.

### Changed

- Release version 1.0.57

## [1.0.56] - 2026-01-29

### Fixed

- **WiFi Direct Multiroom Group Members** (Issue #178): Fixed group members not showing correctly for WiFi Direct multiroom groups (e.g., Xoro XVS 100).
  - WiFi Direct slaves move to the master's internal network (10.10.10.x IPs) and are no longer reachable at their original LAN IPs
  - pywiim 2.1.69 now uses UUID-based matching when IP lookup fails
  - `group_members` attribute now correctly shows all slaves in WiFi Direct groups

### Changed

- **Dependency Update**: Updated `pywiim` library to 2.1.69

## [1.0.55] - 2026-01-28

### Fixed

- **USB Out Audio Output Mode** (Issue #160): Fixed USB Out not appearing in audio output options for WiiM Ultra devices.
  - USB Out allows routing audio to an external USB DAC
  - pywiim 2.1.68 fixes detection of USB Out capability on Ultra devices

### Changed

- **Dependency Update**: Updated `pywiim` library to 2.1.68

## [1.0.54] - 2026-01-28

### Fixed

- **WiFi Direct Multiroom Slave Role Detection** (Issue #164): Fixed slave devices showing "Solo" instead of "Slave" role on WiFi Direct multiroom groups (e.g., Xoro HCN_BWD03).
  - WiFi Direct slaves report themselves as "solo" when queried directly because they don't know they're in a group
  - Only the master knows the group membership via `getSlaveList`
  - Now provides `all_players_finder` callback to pywiim enabling cross-coordinator role inference
  - When a device reports "solo" but is found in a master's slave list (by UUID), pywiim correctly infers "slave" role
  - This completes the WiFi Direct multiroom fix started in v1.0.51 (UUID-based slave matching)

### Changed

- **Dependency Update**: Updated `pywiim` library to 2.1.67
  - **Cross-coordinator role inference**: New `all_players_finder` callback for WiFi Direct slave detection

## [1.0.53] - 2026-01-28

### Fixed

- **Multiroom Grouping Behavior** (Issue #176): Fixed `media_player.join` to use standard Home Assistant additive semantics.
  - Previously, calling join with a partial list would **remove** existing group members not in the list
  - Now, join only **adds** speakers to the group (matching Sonos and other integrations)
  - To remove speakers from a group, use `media_player.unjoin` on those speakers
  - This fixes compatibility with Lovelace cards that expect standard HA grouping behavior

## [1.0.52] - 2026-01-28

### Added

- **Subwoofer Control Entities** (WiiM Ultra with firmware 5.2+ only):
  - **Subwoofer Switch**: Enable/disable subwoofer output
  - **Subwoofer Level Number**: Adjust subwoofer level (-15 to +15 dB)
  - Entities only appear when a subwoofer is physically connected
  - Subwoofer status now included in device diagnostics

### Changed

- **Dependency Update**: Updated `pywiim` library to 2.1.63

  **pywiim 2.1.63:**

  - **Subwoofer Control API**: Full support for WiiM Ultra subwoofer configuration
    - `supports_subwoofer` property to check device capability
    - `subwoofer_status` property for cached status (plugged, enabled, level, crossover, phase, delay)
    - `get_subwoofer_status()` async method for fresh status
    - `set_subwoofer_enabled()`, `set_subwoofer_level()`, `set_subwoofer_crossover()`, `set_subwoofer_phase()`, `set_subwoofer_delay()` control methods

  **pywiim 2.1.62:**

  - **Audio Pro Reboot Support**: Fixed reboot command for Audio Pro devices (uses MCU reboot endpoint)

  **pywiim 2.1.61:**

  - **RCA Input Fix**: Fixed "RCA In" source selection for devices with RCA inputs

## [1.0.51] - 2025-12-28

### Changed

- **Dependency Update**: Updated `pywiim` library to 2.1.60 (includes 2.1.59 changes)

  **pywiim 2.1.60:**

  - **EQ "Off" Sound Mode Option** (Issue #165): Added ability to disable EQ entirely via sound mode selection.
    - `sound_mode` now shows `"Off"` when EQ is disabled (bypassed)
    - `sound_mode_list` includes `"Off"` as the first option
    - Selecting `"Off"` disables EQ entirely; selecting any preset re-enables EQ
  - **UUID-Based Slave Matching for WiFi Direct Multiroom** (Issue #164): Added support for older LinkPlay devices (e.g., Xoro HCN_BWD03) that use WiFi Direct multiroom.
    - Added `slave_uuids` field to `DeviceGroupInfo` for UUID-based slave identification
    - Group operations now use UUID fallback when IP-based player matching fails
    - Enables linking slaves that use internal 10.10.10.x IPs (WiFi Direct)

  **pywiim 2.1.59:**

  - **Source Selection Resilience** (Issue #161): Fixed physical source selection failure caused by "In" suffix mismatch.
    - Smart normalization: `set_source()` uses alphanumeric matching against device's reported `InputList`
    - Explicit mappings for common variations: "Optical In" → `optical`, "Coaxial In" → `coaxial`, etc.
    - Reverted "In" suffix for Coaxial, HDMI, Phono, and USB display names for UI stability

- **WiFi Direct Multiroom Fix** (Issue #164): Updated player finder to support UUID-based lookup as fallback for WiFi Direct multiroom groups where slaves may be identified by UUID instead of IP address.

## [1.0.50] - 2025-12-23

### Changed

- **Quality Scale**: Upgraded integration quality scale to **Gold** based on comprehensive test coverage, diagnostics support, and adherence to Home Assistant development patterns.
- **Version Bump**: Released version 1.0.50.

## [1.0.49] - 2025-12-23

### Changed

- **Dependency Update**: Updated `pywiim` library to 2.1.58
  - **USB Output support for WiiM Ultra**: Added support for external DAC (mode 6) and "USB Out" selection.
  - **"Thin Integration" Source Overhaul**: Centralized hardware filtering, unified "Network" source, and UI-ready Title Case formatting for all sources.
  - **WiFi Direct Multiroom Unjoin**: Fixed unjoin for legacy Linkplay devices by routing through master's `SlaveKickout`.
  - **UPnP Robustness**: Improved handling of transient metadata changes and mode transitions to prevent device overload.
  - **Artwork Fallback**: Fixed inconsistent artwork fallback logic in player properties.

## [1.0.48] - 2025-12-18

### Changed

- **Diagnostics Overhaul**: Completely restructured device diagnostics for better debugging

  - **Added available options** - Now shows all sources, EQ presets, audio outputs, and user presets
  - **Added audio quality metadata** - Sample rate, bit depth, bit rate now visible
  - **Added firmware update status** - Shows if update available, latest version
  - **Added all capability flags** - Now includes all 13 capability flags (was missing 4)
  - **Removed redundant sections** - Cleaned up duplicate/useless data (command_statistics, http_polling_statistics, duplicate model_data)
  - **Cleaner structure** - Organized into focused sections: device_info, capabilities, available_options, group_info, playback_state, media_info, audio_quality, firmware_update, connection_info

- **Dependency Update**: Updated `pywiim` library requirement to 2.1.57 (was incorrectly left at 2.1.56 in 1.0.47)

## [1.0.47] - 2025-12-17

### Changed

- **Dependency Update**: Updated `pywiim` library to 2.1.57

  **Source selection not working for Line In (2.1.57)**:

  - Fixed GitHub issue #153 where selecting "Line In" via Home Assistant silently did nothing
  - API normalization now correctly uses hyphens (`line-in`) instead of underscores (`line_in`) for the WiiM `switchmode` command
  - Fixed all physical input sources: "Line In" → `line-in`, "Line In 2" → `line-in-2`, "Wi-Fi" → `wifi`, etc.
  - Fixed "CoaxIal" capitalization - now displays as "Coaxial" in source list
  - All source name variants (spaces, underscores, hyphens) now correctly normalize to the API-expected format

## [1.0.46] - 2025-12-16

### Changed

- **Dependency Update**: Updated `pywiim` library to 2.1.56

  **Source list capitalization and selection issues (2.1.56)**:

  - `available_sources` now returns Title Case format (e.g., "Line In", "Bluetooth") to match `source` property, fixing Home Assistant validation failures
  - Added source name normalization in `set_source()` to handle variations ("Line In", "Line-in", "line_in", "linein" → "line_in")
  - Fixed USB filtering for WiiM Pro Plus - added `ignore_plm_bits=[2]` to prevent incorrect USB input from appearing
  - Included WiFi/Ethernet as selectable source (user can switch to network mode)
  - Fixed capitalization for streaming services: "TuneIn" and "iHeartRadio" now display correctly
  - All source names now consistently normalized for both display (Title Case) and API calls (lowercase with underscores)

  **Playlist clearing reliability (2.1.56)**:

  - `clear_playlist()` now uses UPnP PlayQueue `DeleteQueue` action when available (more reliable than HTTP API on some devices)
  - Falls back to HTTP API `setPlayerCmd:clear_playlist` if UPnP PlayQueue service is not available or fails
  - PlayQueue service is automatically discovered during UPnP initialization (optional, LinkPlay-specific service)
  - Addresses GitHub issue #154 where HTTP API `clear_playlist` command doesn't work on some devices

  **HCN_BWD03 slave device status timeout (2.1.56)**:

  - Added timeout fallback for HCN_BWD03 slave devices that timeout on `getPlayerStatus` in multiroom mode
  - Automatically falls back to `getStatusEx` for HCN_BWD03 devices when `getPlayerStatus` times out
  - Other devices continue to use `getPlayerStatus` and will raise timeout errors normally
  - Ensures slave devices can refresh status even when master device is controlling playback

## [1.0.45] - 2025-12-15

### Fixed

- **Firmware Update Entity**: Fixed the firmware `update` entity becoming "no longer provided" due to stale cached capability data missing `supports_firmware_install`
  - Treat missing `supports_firmware_install` in cached capabilities as stale and re-detect capabilities
  - Persist `supports_firmware_install` back into the cached capabilities after first refresh so UPDATE platform stays enabled on restart
  - Restored stable firmware update `unique_id` suffix (`*_fw_update`) to avoid orphaned/duplicated entities
  - Added install progress tracking (`INSTALL | PROGRESS`) so Home Assistant shows an in-progress update during the multi-minute install/reboot window

### Changed

- Release version 1.0.45

## [1.0.44] - 2025-12-14

### Changed

- Release version 1.0.44

All notable changes to unified WiiM Audio integration will be documented in this file.

## [1.0.43] - 2025-12-13

### Fixed

- **Group Join Service**: Fixed `media_player.join` service failing with "Coordinator not available" warnings (GitHub Issue #149)

  - Root cause: Entity unique_id changed to UUID in v1.0.40, but coordinator lookup still used unique_id which didn't match config entry unique_id (IP address)
  - Fix: Use entity's `config_entry_id` for coordinator lookup instead of `unique_id` - this is more reliable and handles UUID/IP mismatches
  - The `media_player.join` service now works correctly when adding slaves to a multiroom group

- **CI/CD**: Fixed GitHub Actions test suite failing with pycares import error
  - Added version constraints file (`.github/workflows/constraints.txt`) with pycares (4.4.0) and aiodns (3.2.0) for Python 3.13 compatibility
  - Updated workflow to use constraint file: `pip install -c .github/workflows/constraints.txt`
  - Resolves `AttributeError: module 'pycares' has no attribute 'ares_query_a_result'`

### Changed

- **Dependency Update**: Updated `pywiim` library to 2.1.52

  **Slave Device Status Endpoint (2.1.52)**:

  - Fixed slave devices to use capability-configured status endpoint (`get_player_status()`) instead of hardcoded `get_status()`
  - Ensures slaves use same capability-driven endpoint selection as masters
  - Improves consistency and device compatibility
  - Fixes issue where HCN_BWD03 devices failed to get status in multiroom mode because `getStatusEx` returns system info instead of player status
  - Slaves now correctly use `getPlayerStatus` via capability detection

- **Group Master Entity Naming**: Fixed entity naming to prevent `_2` suffix
  - **Root cause**: Group master entity returned same name as main player when unavailable (during initial registration), causing HA to auto-generate `_2` suffix
  - **Fix**: Group master entity now always returns distinct name "Device Name Group Master" even when unavailable
  - **Combined with unique_id change**: Entity unique_id changed from `{uuid}_group_coordinator` to `{uuid}_group_master`
  - **New installs**: Group master entity will be named `media_player.<device>_group_master` (e.g., `media_player.office_wiim_group_master`) instead of confusing `_2` suffix
  - **Existing installs**: Entity IDs are not automatically changed (to avoid breaking automations)
  - Users can manually rename entities in the UI if desired
  - This entity only appears when the device is a multiroom group master with slaves

## [1.0.42] - 2025-12-09

### Fixed

- **Clear Playlist for UPnP Sources**: Fixed `media_player.clear_playlist` service not working when playing from UPnP sources
  - Now clears both HTTP playlist and UPnP queue (when device supports UPnP)
  - Fixes issue where clearing playlist had no effect when playing from "Local UPnP Server" or other DLNA sources
  - Uses pywiim's `clear_queue()` method in addition to `clear_playlist()` for comprehensive clearing
  - Safe implementation: only calls `clear_queue()` on devices that support UPnP (via `supports_upnp` check)

## [1.0.41] - 2025-12-09

### Changed

- **Dependency Update**: Updated `pywiim` library to 2.1.51

### Fixed

- **Pydantic Model Attribute Access**: Fixed incorrect dictionary-style access (`.get()`) on Pydantic models returned by pywiim

  - `config_flow.py`: Fixed `DeviceGroupInfo` attribute access in `_discover_slaves()` - was using `.get("role")` instead of `.role`
  - `sensor.py`: Fixed `DeviceInfo` attribute access in firmware sensor - using direct attribute access instead of `getattr()`
  - `media_player.py`: Fixed `Alarm` model attribute access in alarm update handler
  - These fixes prevent potential `AttributeError` exceptions when pywiim returns proper Pydantic models

- **Unit Tests**: Fixed test fixtures and assertions
  - Updated `bypass_get_data` fixture with complete mock player attributes (uuid, device_info, media properties, etc.)
  - Fixed `test_sync_time_service` to mock `player.sync_time()` instead of `player.client.sync_time()`
  - All 436 unit tests now pass with 77% coverage

## [1.0.40] - 2025-12-07

### Fixed

- **Join Dialog Shows Incorrect State for Slave Devices**: Fixed issue where slave devices showed their master as OFF (unselected) in the join dialog, even though they were already joined
  - Root cause: Entity unique_id mismatch - manually added devices used IP address as unique_id instead of UUID, causing entity lookup to fail
  - Fix: Entity now uses player's UUID (authoritative source) for unique_id, with fallback to config entry unique_id or host
  - Added fallback lookup in `_entity_id_from_player` to handle both UUID and IP-based unique_ids for backward compatibility
  - Now correctly shows master as selected (ON) in join dialog for slave devices

### Changed

- **Dependency Update**: Updated `pywiim` library to 2.1.48

  **Capability Detection Fixes (2.1.47)**:

  - Capability detection no longer changes device settings during initialization
  - Audio output mode and EQ preset are no longer modified during HA restart or integration reload
  - Uses read-only probing: if a setting can be read, we assume it can be set

## [1.0.39] - 2025-12-07

### Changed

- **Dependency Update**: Updated `pywiim` library to 2.1.46

  **Group Media Properties (2.1.45)**:

  - Group object exposes master's media state: `media_title`, `media_artist`, `media_album`, `media_position`, `media_duration`
  - Immediate role detection - `is_solo`, `is_master`, `is_slave` update instantly on join/unjoin (no API poll required)

  **Idempotent Group Operations (2.1.44)**:

  - `join_group()` handles "already in group" gracefully (returns success if already in target group)
  - Automatically leaves current group before joining new one (no more race condition errors)

### Fixed

- **Unit Test**: Fixed `test_media_image_url` mock fixture (missing explicit `media_image_url` initialization)

## [1.0.38] - 2025-12-04

### Fixed

- **Bluetooth Output State Reporting** (GitHub Issue #123): Fixed issue where Bluetooth output mode would show "unknown" in Home Assistant even when correctly active on the device
  - Root cause: pywiim's `audio_output_mode` returns "Bluetooth Out" but `available_outputs` contains "BT: DeviceName" format
  - Now correctly maps "Bluetooth Out" mode to the corresponding "BT: DeviceName" option
  - **Tip**: The **Audio Output Mode** select entity (`select.<device>_audio_output_mode`) is the recommended way to check Bluetooth output status - it shows "BT: [Device Name]" when Bluetooth is active and can be used in automations

### Changed

- **Dependency Update**: Updated minimum `pywiim` library version to 2.1.43

  - Major improvements from pywiim 2.1.37 → 2.1.43:

  **UI Stability (2.1.43)**:

  - EQ preset state preserved during refresh (no more flickering back to old values)
  - Shuffle/repeat state preserved during refresh (optimistic updates held for 60 seconds)

  **Display Improvements (2.1.42)**:

  - EQ presets normalized to Title Case ("Flat", "Acoustic" instead of "flat", "acoustic")
  - Source names normalized to Title Case ("AirPlay", "Spotify", "Line In", "Bluetooth")

  **Playback Improvements (2.1.39)**:

  - Track change debouncing - no more false "stopped" states between tracks
  - Stream metadata enrichment - raw URLs now show proper artist/title from Icecast/M3U streams
  - Group metadata propagation - slaves always receive latest metadata from master

  **Device Support (2.1.38)**:

  - Device profiles system for better Audio Pro, Arylic, and LinkPlay device support
  - Profile-driven state management (UPnP vs HTTP source selection per device type)

  **Cleaner State Properties (2.1.37)**:

  - New `is_playing`, `is_paused`, `is_idle`, `is_buffering` properties
  - Normalized `state` property for consistent state mapping

### Improved

- **Test Suite**: Comprehensive testing overhaul
  - Fixed 15+ failing unit tests with proper mock setups
  - Added new tests for Bluetooth output, sync time, presets, announcements, queue management
  - Added multiroom automated tests (10 scenarios)
  - Cleaned up deprecated test scripts
  - Updated test fixtures to match pywiim 2.1.43 behaviors

## [1.0.36] - 2025-12-03

### Fixed

- **Next/Previous Track Buttons Missing** (GitHub Issue #142)

  - Fixed next/previous track buttons not appearing for Spotify and other streaming services
  - Now uses pywiim's `supports_next_track` property which correctly detects source capabilities
  - Streaming services like Spotify now show track controls even with `queue_count=0`
  - This fix applies to both individual player and group coordinator entities

- **Seek Feature Detection**: Updated seek support detection to use pywiim's source-aware `supports_seek` property

  - Previously used duration-based check which could miss some cases
  - Now correctly identifies sources that support seeking (e.g., not live radio or physical inputs)

- **Slave Player Controls**: Fixed controls being hidden on slave players in multiroom groups
  - Slaves now show next/prev, seek, shuffle, repeat controls (commands route to master via pywiim)
  - Slaves now show EQ controls (EQ is device-specific, not group-wide)
  - Still blocked for slaves: source selection, browse media, play media, announcements, queue management

### Changed

- **Dependency Update**: Updated minimum `pywiim` library version to 2.1.36

  - New source capability detection: `supports_next_track`, `supports_previous_track`, `supports_seek`
  - These properties are source-aware and correctly handle streaming services

- **Code Cleanup**: Simplified player access to use pywiim's documented API directly
  - `_get_player()` now returns `coordinator.player` directly (always available after setup)
  - Removed redundant null checks since pywiim's Player is guaranteed to exist
  - Replaced defensive `getattr(player, "supports_*", False)` with direct `player.supports_*`
  - Applies to all capability properties: `supports_eq`, `supports_upnp`, `supports_queue_add`, `supports_queue_browse`, `supports_presets`, `supports_audio_output`, `supports_alarms`, `supports_sleep_timer`, `shuffle_supported`, `repeat_supported`
  - Cleaner, more readable code that uses pywiim's property-based API as intended

## [1.0.35] - 2025-12-03

### Changed

- **Dependency Update**: Updated minimum `pywiim` library version to 2.1.34
  - **Bluetooth metadata now displays correctly** (enhanced fix for Issue #138)
  - When `getPlayerStatusEx` returns "Unknown" for title/artist/album (common with Bluetooth AVRCP), the library now fetches metadata from `getMetaInfo` endpoint
  - This ensures Bluetooth track information (title, artist, album) is displayed correctly
  - The WiiM device receives AVRCP metadata from the Bluetooth source, but only exposes it via `getMetaInfo`, not `getPlayerStatusEx`
  - Fix applies to both HTTP polling and UPnP event handling

## [1.0.34] - 2025-12-03

### Changed

- **Dependency Update**: Updated minimum `pywiim` library version to 2.1.32
  - **Enhanced device discovery validation** - Three-tier validation to prevent non-LinkPlay devices (Samsung TV, Sonos, Chromecast) from being incorrectly discovered
  - **Gen1 WiFi Direct multiroom grouping fix** - Gen1 devices (Audio Pro Gen1, legacy LinkPlay) can now join groups correctly via WiFi Direct mode

## [1.0.33] - 2025-12-02

### Changed

- **Dependency Update**: Updated minimum `pywiim` library version to 2.1.29
  - pywiim now extracts filename from URL as fallback `media_title` when device doesn't provide one
  - pywiim now exposes `media_content_id` property with the URL passed to `play_url()`
  - Simplifies HA integration by using pywiim as single source of truth for media content ID

### Improved

- **Media Content Tracking**: Simplified `media_content_id` handling
  - Now reads URL directly from pywiim instead of manually tracking in integration
  - Removed redundant URL tracking code from media player entities
  - Scene restoration still works via pywiim's tracked URL

## [1.0.32] - 2025-12-01

### Changed

- **Dependency Update**: Updated minimum `pywiim` library version to 2.1.27
  - Ensures compatibility with latest library features and fixes

## [1.0.31] - 2025-12-01

### Fixed

- **Translation Error**: Fixed translation error in onboarding message for Zeroconf discovery

  - Removed unused `{audio_pro_note}` placeholder from `discovery_confirm` step translations
  - Resolves GitHub issue #130

- **Onboarding Flow**: Improved onboarding experience for discovered devices
  - Devices discovered via Zeroconf/SSDP during initial Home Assistant setup now auto-add without confirmation dialog
  - After onboarding, users still see confirmation dialog before adding devices
  - Follows Home Assistant best practices and matches behavior of other integrations

## [1.0.30] - 2025-11-30

### Added

- **Announcement Support**: Added support for Home Assistant's `announce` parameter in `play_media`
  - Uses device's built-in `playPromptUrl` endpoint via `player.play_notification()`
  - Works with NETWORK, USB, and AirPlay sources

### Fixed

- **Group Coordinator Next/Previous Track**: Fixed inconsistency in next/previous track controls between master player and group coordinator
  - Group coordinator now checks `next_track_supported` before showing next/previous track controls
  - Ensures both master player and group coordinator show/hide controls consistently based on source support
  - Both entities now stay synchronized when controlling group playback

### Changed

- **Dependency Update**: Updated minimum `pywiim` library version to 2.1.26

  - Adds support for Audio Pro Gen1 device grouping operations (Wi-Fi Direct mode)
  - pywiim now automatically detects firmware version and selects appropriate grouping mode
  - Gen1 devices (A26, C10, C5a) with firmware < v4.2.8020 now supported via legacy `ConnectMasterAp` command
  - **Note**: Gen1 Audio Pro support implemented following legacy code patterns but not tested due to lack of hardware

- **Code Simplification**: Removed unused platform entities and configuration options

- **Documentation**: Updated FAQ with real-time monitoring instructions
  - Added instructions for using `pywiim.cli.monitor_cli` for device monitoring
  - Updated diagnostic download instructions with correct UI paths

### Fixed

- **Preset Names**: Fixed preset name listing in media browser to display actual preset names from device
  - Presets now show their configured names (e.g., "BBC Radio 1") instead of generic "Preset 1", "Preset 2", etc.
  - Falls back to generic names if preset names are not available from pywiim
  - Supports both `presets` attribute and `get_preset()` method from pywiim
  - Resolves GitHub issue #122

### Testing

- **Comprehensive Test Coverage**: Significantly expanded test suite to improve code quality and prevent regressions
  - Increased overall test coverage from 74% to 78% (target: 80%)
  - Added 30+ new tests covering critical features and edge cases
  - **Diagnostics**: Added tests for config entry diagnostics, device diagnostics, and error handling (88% coverage)
  - **Data Helpers**: Added tests for `find_speaker_by_uuid`, `find_speaker_by_ip`, and `get_all_speakers` (89% coverage)
  - **Config Flow**: Added tests for missing device step and discovery confirm step (62% coverage)
  - **Init Integration**: Added tests for capability detection, cached endpoint handling, and service registration
  - **Sensors**: Added tests for audio quality sensor and Bluetooth output sensor (79% coverage)
  - **System Health**: Enhanced tests for health checks and multiroom counting (98% coverage)
  - All 371 tests passing with comprehensive coverage of core functionality

## [1.0.28] - 2025-01-27

### Changed

- **Dependency Update**: Updated minimum `pywiim` library version to 2.1.18
  - Ensures compatibility with latest library features and fixes

## [1.0.27] - 2025-11-26

### Fixed

- **Documentation**: Fixed diagnostic script instructions in `scripts/DIAGNOSTIC-GUIDE.md` and `scripts/README.md`
  - Corrected instructions that incorrectly assumed Python was available in Home Assistant Terminal add-on
  - Updated to use SSH access with `docker exec` to run scripts in the Home Assistant container
  - Fixed script URL to correct path: `pywiim/cli/monitor_cli.py`
  - Added clear warnings about Terminal add-on limitations
  - Provided working alternatives for running diagnostic tools

## [1.0.26] - 2025-11-25

### Changed

- **Dependency Update**: Updated minimum `pywiim` library version to 2.1.17
  - pywiim 2.1.17 includes critical fixes for EQ, shuffle, and repeat settings
  - Improved shuffle and repeat mode detection and control across different streaming services
  - Enhanced EQ preset handling and state synchronization
  - Ensures compatibility with latest library features and fixes

### Fixed

- **Shuffle and Repeat Controls**: Fixed shuffle and repeat mode functionality across streaming services

  - **Spotify**: Shuffle and repeat modes now work correctly
  - **Amazon Music**: Shuffle and repeat modes now work correctly
  - **AirPlay**: Shuffle and repeat modes are not available from the WiiM device (expected behavior - AirPlay protocol limitation)
  - Improved service-specific capability detection for better UI control availability
  - Enhanced state synchronization when shuffle/repeat modes change

- **EQ Settings**: Fixed equalizer preset selection and state management
  - Improved EQ preset detection and application
  - Enhanced state updates when EQ settings change
  - Better error handling for devices without EQ support

### Testing

- Verified shuffle and repeat functionality with:
  - **Spotify**: ✅ Shuffle and repeat modes work correctly
  - **Amazon Music**: ✅ Shuffle and repeat modes work correctly
  - **AirPlay**: ⚠️ Shuffle and repeat modes not available (protocol limitation)

## [1.0.25] - 2025-11-23

### Changed

- **Dependency Update**: Updated minimum `pywiim` library version to 2.1.15
  - pywiim 2.1.15 now handles audio output state refresh internally after failed Bluetooth connections
  - Ensures compatibility with latest library features and fixes

### Added

- **Device Info Enhancements**: Improved device information display
  - IP address now shown in Serial Number field
  - MAC address added as device connection for better device identification
  - Device name no longer includes IP address (cleaner display)

## [1.0.24] - 2025-11-23

### Changed

- **Dependency Update**: Updated minimum `pywiim` library version to 2.1.11
  - These fixes were implemented in pywiim 2.1.11:
    - Headphone output now appears in available_output_modes for WiiM Ultra (GitHub issues #86, #117)
    - Preset names now populate automatically with periodic refresh every 60 seconds (GitHub issue #118)
    - EQ preset change detection automatically fetches full EQ info when preset changes
    - Monitor CLI improvements: debug info for all roles, preset stations display
    - Simplified role detection logic using `group` field exclusively
    - Improved audio output selection behavior
    - Clear multiroom source when device is not a slave
  - Ensures compatibility with latest library features and fixes

## [1.0.23] - 2025-11-22

### Fixed

- **Scene Restoration**: Fixed issue where scenes could not restore URLs that were playing when the scene was saved
  - Added `media_content_id` property to track currently playing URLs
  - URLs are now properly stored in entity state for scene restoration
  - Works for both individual and group media player entities
  - URLs are cleared appropriately when source changes, playback stops, or state becomes IDLE
  - Resolves GitHub issue #116

## [1.0.22] - 2025-11-22

### Changed

- **Dependency Update**: Updated minimum `pywiim` library version to 2.1.10
  - Fixes issue where `audio_output_mode` was returning None
  - `player.audio_output_mode` now correctly displays current output mode in Home Assistant select entities
  - pywiim 2.1.10 automatically fetches audio output status every 60 seconds when supported
  - Ensures compatibility with latest library features and fixes

## [1.0.21] - 2025-01-27

### Changed

- **Dependency Update**: Updated minimum `pywiim` library version to 2.1.5
  - Ensures compatibility with latest library features and fixes

### Fixed

- **Media Source Playback**: Fixed IndexError when playing media sources that resolve to empty URLs
  - Added validation to check for empty URLs before processing
  - Improved error handling with clearer error messages
  - Added debug logging to help diagnose media source resolution issues
  - Prevents crashes when selecting non-playable items or improperly configured media sources

## [1.0.20] - 2025-11-22

### Changed

- **Dependency Update**: Updated minimum `pywiim` library version to 2.1.3
  - Ensures compatibility with latest library features and fixes

### Fixed

- **Logging**: Removed unnecessary warning logs when playing streams without duration
  - Streams (radio, live audio) don't have durations, which is expected behavior
  - Removed warnings from both `media_player.py` and `group_media_player.py`
  - Debug logging still captures this information for troubleshooting

## [1.0.19] - 2025-11-22

### Changed

- **Dependency Update**: Enforced minimum `pywiim` library version 2.1.1
  - Ensures compatibility with latest library features and fixes

### Technical

- **Code Simplification**: Major code cleanup and refactoring
  - Removed ~880 lines of redundant code from button and select entities
  - Simplified button entity naming using `_attr_has_entity_name` pattern
  - Removed Bluetooth scan button (functionality integrated into Audio Output Mode select)
  - Streamlined select entity logic for better maintainability

## [1.0.18] - 2025-11-22

### Changed

- **Position and Duration Updates**: Ongoing work on position and duration tracking.
  - Position and volume updates may or may not work correctly in the web UI.
  - Further testing and refinement needed.

## [1.0.9] - 2024-11-21

### 🎉 First Stable Release

This is the first stable release of the WiiM Audio integration for Home Assistant, built on the powerful `pywiim` library for reliable device communication.

**What's Included:**

- ✅ Complete media player control (play, pause, stop, volume, seek)
- ✅ Full multiroom/grouping support via pywiim
- ✅ Automatic device discovery (SSDP, Zeroconf, UPnP)
- ✅ Media position tracking with smooth progress updates
- ✅ Audio quality sensors (sample rate, bit depth, bit rate)
- ✅ 10-band EQ control and audio output mode selection
- ✅ Bluetooth device management
- ✅ Sleep timer and alarm support
- ✅ TTS (Text-to-Speech) support
- ✅ Scene restoration with EQ presets
- ✅ Comprehensive diagnostics and health monitoring
- ✅ 39% test coverage (66/73 tests passing)

**Device Info Display:**

- Hardware: Device firmware version
- Software: PyWiiM library version
- Serial Number: Device MAC address

**Supported Devices:**

- WiiM Mini, Pro, Pro Plus, Amp, Ultra
- LinkPlay-compatible devices (Arylic, Audio Pro, Dayton Audio, DOSS, etc.)

**Requirements:**

- Home Assistant 2024.12.0+
- PyWiiM library 2.0.14+

## [1.0.0-beta.8] - 2024-11-21

### Changed

- **Device Info Organization**: Reorganized version display for better clarity
  - **Hardware**: Now shows device firmware (e.g., "Linkplay 4.8.731953")
  - **Software**: Now shows pywiim library version (e.g., "pywiim 2.0.17")
  - **Serial Number**: Now shows device MAC address
  - More logical separation: hardware firmware vs software library
  - Better for support and troubleshooting

## [1.0.0-beta.7] - 2024-11-21

### Changed

- **PyWiiM Version Display**: Show pywiim version as separate line in Device Info
  - Now displays as "Hardware: pywiim 2.0.17" on its own line
  - More clear and readable than combining with firmware version
  - Easy to see at a glance for support and troubleshooting

## [1.0.0-beta.6] - 2024-11-21

### Changed

- **PyWiiM Version Display**: Moved pywiim library version to Device Info box
  - Now displays in firmware field as "Linkplay 4.8.731953 (pywiim 2.0.16)"
  - More visible and accessible than sensor attribute
  - Appears alongside device model and manufacturer information
  - Useful for quick verification of library version during support

## [1.0.0-beta.5] - 2024-11-21

### Removed

- **Update Platform**: Removed deprecated firmware update platform
  - Firmware updates should be managed through WiiM app or device web interface
  - Update platform was not reliable for tracking firmware update status
  - Reboot button documentation updated to note it applies downloaded firmware updates

### Changed

- **Bluetooth Device Update**: Refactored to synchronous operation for better reliability

  - "BT Update Paired Devices" now blocks until device list is refreshed
  - Improved error handling and state updates
  - More predictable behavior when updating paired device list

- **Reboot Button**: Enhanced documentation to clarify firmware update behavior
  - Rebooting device will apply any downloaded firmware updates
  - Clarified use cases for reboot button

### Technical

- **Code Cleanup**: Removed 1,600+ lines of unused test files and old test infrastructure
- **Platform List**: Cleaned up platform registration to remove deprecated update platform

## [1.0.0-beta.4] - 2024-11-21

### Added

- **PyWiim Library Version Sensor**: Added `pywiim_version` attribute to Device Status diagnostic sensor
  - Shows the currently loaded pywiim library version (e.g., "2.0.16")
  - Useful for support and troubleshooting
  - Helps identify version-specific issues
  - Located in diagnostic sensor attributes alongside firmware versions

### Technical

- **Version Tracking**: Gracefully handles missing `__version__` attribute with fallback to "unknown"
- **Diagnostic Enhancement**: Better visibility into integration and library versions for debugging

## [1.0.0-beta.3] - 2024-11-21

### Fixed

- **Media Position and Seek**: Fixed media position tracking and seek functionality
  - Added missing `media_position_updated_at` property to both media player entities
  - Home Assistant now correctly tracks playback position with smooth progress bar updates
  - Seek controls now work properly with pywiim's position estimation system
  - Position updates every second during playback using pywiim's hybrid approach (HTTP polling + UPnP events + position estimation)
  - Fixed issue where progress bar would appear frozen during playback

### Technical

- **Position Tracking**: Properly converts pywiim's Unix timestamp to datetime objects for Home Assistant
- **Error Handling**: Added validation for malformed timestamps from pywiim
- **Integration Compliance**: Follows Home Assistant patterns used by Sonos, Cast, and other media player integrations

## [1.0.0-beta.2] - 2024-11-21

### Fixed

- **Discovery Filtering**: Fixed already-configured devices appearing in the discovered devices list
  - SSDP, Zeroconf, and integration discovery now check if devices are already configured BEFORE validation
  - Prevents duplicate discovery notifications for devices that are already set up
  - Improves user experience by showing only truly new devices

### Added

- **Automatic Slave Discovery**: When adding a master device with slaves, the integration now automatically discovers and prompts to add the slave devices
  - Queries master device for its slave list after adding
  - Triggers discovery flows for any unconfigured slaves
  - Works even when slaves don't broadcast SSDP/Zeroconf (because they're in slave mode)
  - Non-invasive: slaves can be added without unjoining the group
  - Ensures all devices in a multiroom setup are easily discovered and configured

## [0.3.0] - 2025-11-17

### Changed

- **Major Refactor**: Migrated all device communication logic to standalone `pywiim` package
  - Integration now acts as a thin wrapper between Home Assistant and `pywiim` library
  - All HTTP API communication, UPnP handling, and device logic moved to `pywiim>=1.0.57`
  - Improved maintainability and separation of concerns
  - No functional changes for users - all features remain the same
  - Better code organization: HA-specific code in integration, device logic in `pywiim`

### Removed

- Internal API module (replaced by `pywiim` package)
- Temporary testing documentation files

### Developer Notes

- Integration now requires `pywiim>=1.0.57` package (automatically installed)
- See `development/HA_INTEGRATION_GUIDE.md` for integration patterns with `pywiim`
- All device communication now goes through `pywiim.WiiMClient` and `pywiim.Player` classes

## [0.2.28] - 2025-11-13

### Fixed

- **Scene Restoration with EQ Presets**: Fixed scene restoration failing when restoring media player state with EQ presets on devices that don't support EQ or return invalid JSON responses
  - `async_select_sound_mode` now checks if EQ is supported before attempting to set it
  - Gracefully handles empty/invalid JSON responses for EQ commands (similar to reboot commands)
  - Scene restoration continues even if EQ preset setting fails, allowing other attributes to be restored
  - Resolves GitHub issue #108 where scene restoration failed with "Invalid JSON response" error on UP2STREAM_PRO_V3 devices

## [0.2.27] - 2025-11-12

### Added

- **Enhanced Debug Logging**: Added debug logging for HTTP API responses, mode-to-source mapping, and UPnP state merge decisions

### Fixed

- **UPnP State Merging**: Fixed stale UPnP state overwriting valid HTTP state when subscriptions fail
  - Only merges critical fields (play_state, source) when UPnP is healthy
  - Validates artwork URLs before merging
- **Audio Pro HTTP Play State**: Fixed incorrect assumption - original Audio Pro devices DO provide HTTP play_state (only MkII requires UPnP)

## [0.2.26] - 2025-11-12

### Fixed

- **Legacy Audio Pro Playback State**: Fixed original Audio Pro devices incorrectly preserving UPnP play_state when HTTP API provides it
- **Arylic Source Selection**: Fixed source selection for Arylic devices by properly handling hyphen format variants (e.g., "line-in")

## [0.2.25] - 2025-11-07

### Fixed

- **Audio Pro Metadata and Playback State**: Fixed Audio Pro devices showing "Idle" state and no metadata when playing via WiiM app
  - HTTP polling now preserves UPnP metadata (title, artist, album, artwork) when HTTP API doesn't provide it
  - HTTP polling now preserves UPnP playback state when HTTP API doesn't provide it
  - Critical for Audio Pro devices playing via WiiM app - HTTP API doesn't return metadata or play_state, but UPnP events do contain it
  - Follows same pattern as volume preservation for Audio Pro devices
  - Resolves GitHub issue #101 where Audio Pro speakers showed "Idle" state and no metadata when playing via WiiM app

## [0.2.24] - 2025-11-10

### Changed

- **Join/Unjoin Flow**: Simplified group join and unjoin operations for better stability

  - Virtual group master now enables/disables immediately (optimistic update)
  - Slaves wait for device to confirm role before updating (prevents conflicts with polling)
  - Removed retry logic and manual state manipulation - let device state flow naturally
  - Metadata clears immediately on unjoin for instant UI feedback
  - Eliminates flickering and state conflicts between optimistic updates and polling

- **UPnP Health Checking**: Removed unreliable UPnP health detection
  - Events only occur on state changes, making health detection unreliable
  - Polling interval now always uses fast polling (1s) when playing, regardless of UPnP status
  - UPnP events supplement HTTP polling but don't replace it (following DLNA DMR pattern)

### Added

- **Diagnostics Enhancements**: Added comprehensive statistics tracking
  - HTTP polling statistics: total polls, success rate, response times, failure tracking
  - Command statistics: total commands, success rate, failure tracking
  - All statistics available in device diagnostics for troubleshooting

## [0.2.23] - 2025-11-09

### Changed

- **UPnP Subscription Handling**: Refactored to follow DLNA DMR pattern from Home Assistant core

  - Replaced pessimistic `_subscriptions_failed` flag with optimistic `check_available` flag
  - Trusts `auto_resubscribe=True` to recover from temporary failures
  - HTTP polling and UPnP now work cooperatively rather than one being authoritative
  - Enhanced diagnostic logging and improved diagnostics to show `check_available` and `upnp_working` status

- **UPnP Health Tracking**: Added health monitoring based on event arrival

  - New `is_upnp_working()` method tracks recent events (within 5 minutes)
  - Adaptive polling: 5 seconds when UPnP working, 1 second when playing without UPnP, 5 seconds when idle

- **State Merging**: Simplified UPnP state merging logic
  - Always merges UPnP state when available
  - Audio Pro devices rely on UPnP for player state (HTTP doesn't provide it)
  - Other devices use HTTP for state, UPnP for real-time optimization

### Fixed

- **Adaptive Polling**: Fixed test failure by properly mocking UPnP health check

## [0.2.22] - 2025-11-09

### Fixed

- **Audio Pro Metadata Display**: Fixed metadata not showing when playing music via WiiM app on Audio Pro speakers
  - Prevents empty metadata events from clearing existing metadata during track transitions
  - Metadata is now preserved when device is playing/transitioning, only cleared when truly stopped/idle
  - Fixes issue where metadata would disappear during track changes when playing from WiiM app
  - Resolves issue #101 where Audio Pro speakers showed "Idle" state and no metadata when playing via WiiM app
  - UPnP metadata events are now properly filtered to prevent premature clearing during playback

## [0.2.21] - 2025-11-09

### Fixed

- **UPnP Resubscription Failure Handling**: Fixed playback state remaining idle and metadata not updating when UPnP subscriptions fail
  - Detects UPnP resubscription failures (empty state_variables) and marks subscriptions as failed
  - HTTP polling now becomes authoritative when UPnP subscriptions fail, ensuring state updates correctly
  - Prevents stale UPnP state from overwriting correct HTTP polling state
  - Auto-recovers when UPnP subscriptions resume working
  - Following DLNA DMR pattern from Home Assistant core for proper fallback behavior
  - Resolves issue #103 where DLNA and Spotify sources showed idle state even when playing
  - Fixes metadata (title/artist/album) not updating for DLNA and Spotify sources when UPnP fails

## [0.2.20] - 2025-11-09

### Fixed

- **DLNA Source Detection**: Fixed missing source attribute during DLNA playback

  - Improved mode-to-source mapping logic to handle cases where API returns mode but not source field
  - Source is now correctly derived from mode value when source field is missing, None, or invalid
  - Resolves issue #104 where DLNA playback (mode="2") was not showing correct source
  - Added debug logging to trace mode-to-source mapping for troubleshooting

- **Audio Pro Volume State**: Improved volume handling for Audio Pro devices
  - Audio Pro devices now exclude volume from HTTP polling immediately when UPnP is subscribed
  - Prevents HTTP polling from setting volume to None on Audio Pro devices (which don't provide volume via HTTP API)
  - Volume state now properly preserved from UPnP for Audio Pro devices

### Added

- **Ultra Headphone Out Support**: Added support for Headphone Out mode on WiiM Ultra devices
  - Ultra devices can now select "Headphone Out" as an audio output mode (hardware=4, source=0)
  - Automatically disconnects Bluetooth when switching to Headphone Out mode
  - Headphone Out option only appears for Ultra devices (only device with headphone jack)
  - Resolves issue #86 for proper Ultra device audio output mode handling

## [0.2.19] - 2025-11-08

### Fixed

- **Resume Playback**: Fixed play command restarting tracks when paused by using resume() API endpoint
  - Play button now properly resumes from current position when device is paused
  - Added play/pause toggle support with proper resume functionality
- **Audio Pro Volume State**: Fixed volume showing as unavailable on Audio Pro devices after UPnP subscription
  - Requests initial UPnP state immediately after subscription for immediate volume availability
  - Prevents volume appearing as "Unavailable" during startup
- **Audio Pro URL Playback**: Fixed relative URL playback failures on Audio Pro devices
  - Media source URLs now properly converted to absolute URLs for Audio Pro compatibility
  - Applies to TTS, media sources, and direct URL playback

## [0.2.18] - 2025-11-07

### Fixed

- **EQ Endpoint Migration**: Fixed EQ information retrieval by migrating from non-existent `getEQ` endpoint to `EQGetBand`
  - Updated endpoint constant to use correct `EQGetBand` command
  - Enhanced response parsing to handle `Name` and `EQStat` fields from EQGetBand response
  - Updated error messages and documentation to reflect correct endpoint usage

## [0.2.17] - 2025-11-07

### Fixed

- **State & Status Reporting for Older Audio Pro Devices**: Fixed issue where older Audio Pro LinkPlay-based speakers showed incorrect playback state and volume information
  - Audio output API (`getNewAudioOutputHardwareMode`) is now only called on devices that support it
  - Capability detection properly identifies devices that don't support this endpoint
  - Prevents repeated API failures that were causing state updates to fail
  - Resolves issues #97 and #98 where devices appeared as `idle` when playing and volume showed as `Unavailable`
  - Improved exception handling to catch all error types including `WiiMConnectionError` with JSON parsing errors

## [0.2.16] - 2025-11-06

### Fixed

- **Media Source Integration**: Fixed Home Assistant warning about missing `entity_id` parameter in `media_source.async_resolve_media()` call
  - Now properly passes `entity_id` parameter when resolving media sources
  - Resolves Home Assistant frame helper warning about deprecated API usage
  - Ensures compatibility with current Home Assistant media source requirements

## [0.2.15] - 2025-11-06

### Fixed

- **Source Selection Bug**: Fixed issue where source selection from the media player entity UI was not working
  - Source selection now correctly uses the exact API source name from the device's `input_list` when available
  - Ensures proper mapping between friendly display names and device API source IDs
  - Falls back to reverse mapping from SOURCE_MAP if input_list is not available
  - Resolves issue #95 where users could select sources but the device wouldn't change

## [0.2.14] - 2025-11-06

### Added

- **Phono Input Support**: Added Phono input source support for WiiM Ultra devices

  - Phono input now appears in source selection dropdown
  - Proper source mapping for phono/phono_in API values

- **Headphone Out Support**: Added Headphone Out audio output mode (mode 0) for WiiM Ultra

  - Headphone Out option available in audio output mode select entity
  - Mode value verification pending (see Issue #86)

- **Input List Tracking**: Enhanced device info tracking with input_list field
  - Devices now track available input sources from API
  - Enables future dynamic source list generation based on device capabilities

### Changed

- **Code Cleanup**: Reduced excessive debug logging throughout codebase
  - Removed verbose debug logs from volume control, playback commands, and media controller
  - Cleaned up formatting and improved code readability
  - Reduced log noise while maintaining essential error logging

### Technical

- **Media Controller**: Enhanced `_fetch_media_image()` to handle local static files
- **Device Info Model**: Added `input_list` field to DeviceInfo Pydantic model
- **Constants**: Added Phono source mapping and Headphone Out mode to constants
- **Test Cleanup**: Removed redundant test code and improved test structure

## [0.2.13] - 2025-11-05

### Added

- **Bluetooth Device Selection in Audio Output Mode**: Integrated Bluetooth device selection directly into the Audio Output Mode select entity
  - Shows all previously paired Bluetooth devices as selectable options (e.g., "BT Device 1 - TOZO-T6")
  - Automatically fetches Bluetooth device history at startup for immediate availability
  - Includes "BT Update Paired Devices" option to manually refresh the list after pairing new devices via WiiM app
  - No constant polling - only fetches when needed or when Bluetooth output is active

### Changed

- **Bluetooth Polling Optimization**: Reduced unnecessary Bluetooth history polling
  - History fetched once at startup (for dropdown population)
  - Only polls when Bluetooth output is active (to track connected device)
  - Manual refresh available via "BT Update Paired Devices" option

## [0.2.12] - 2025-11-04

### Changed

- **Media Browser Filtering**: Enhanced media browser to automatically filter out non-audio content
  - Added content filter to show only audio-compatible media types in the browser
  - Video and other non-audio media types are now automatically excluded
  - Uses Home Assistant's native content_filter API for proper media source filtering
  - Improved media library browsing with direct source access for DLNA and other media sources
  - Better handling of media-source:// URLs using proper Home Assistant API

## [0.2.11] - 2025-10-31

### Changed

- **Enhanced Diagnostic Logging**: Added comprehensive INFO/WARNING level logging for volume control and media browsing
  - Volume commands now log at INFO level with speaker name, volume percentage, and step changes
  - API volume requests log endpoint URLs and device hosts
  - Media browser operations log content types and IDs for troubleshooting
  - All errors include full exception details and stack traces for better debugging
  - Helps diagnose issues when volume control or media browsing has no effect

## [0.2.10] - 2025-10-31

### Fixed

- **Media Browser**: Fixed issue where media library showed no items when selecting WiiM speaker

  - Improved media source detection to properly show Media Library entry even when children are initially empty
  - Lookup now checks `can_expand` property to determine if media sources are browsable

- **Playback Control**: Fixed play button restarting song when already playing
  - Added state check before sending play command - if device is already playing, command is skipped
  - Triggers refresh to get latest metadata/position when already playing (helps with external app playback)
  - Prevents song restart when user presses play while music is already playing

### Changed

- **State Detection**: Simplified playback state detection logic

  - Removed metadata-based assumptions about playing state
  - Now uses only documented API states: "play", "pause", "stop", "load", "idle"
  - Handles common variations: "playing", "paused", "stopped"
  - More reliable and consistent with actual API responses

- **Multiroom UI Responsiveness**: Improved multiroom group UI updates with immediate refresh triggers
  - When creating or dissolving multiroom groups via Home Assistant, all affected devices now trigger immediate coordinator refreshes
  - Role changes (master/slave/solo) now appear in UI almost instantly instead of waiting up to 30 seconds for next poll cycle
  - Added debug logging to track refresh triggers with graceful error handling

### Technical

- **Code Quality**: Fixed linting issues (removed unused imports, sorted imports)

## [0.2.1] - 2025-10-30

### Fixed

- **Audio Output Mode Select Entity**: Fixed capability detection for audio output mode control
  - Added `capabilities` property to `WiiMClient` to properly expose device capabilities
  - Resolves issue where audio output select entity was greyed out/unavailable
  - Ensures WiiM devices are properly detected and audio output control is enabled
  - Affected GitHub issue: #79

## [0.2.0] - 2025-10-30

### Added

- **UPnP Event System**: Real-time device state updates via UPnP DLNA DMR eventing

  - Automatic subscription to AVTransport and RenderingControl UPnP services
  - Instant state updates when device state changes (play/pause/volume/mute)
  - Follows Home Assistant patterns (Samsung TV, DLNA DMR) using `async_upnp_client`
  - Automatic resubscription with health monitoring and diagnostics
  - Reduces polling frequency while improving responsiveness
  - Works with WiiM Pro, Mini, Amp, and compatible LinkPlay devices

- **UPnP Health Monitoring**: New diagnostic sensor for UPnP event health

  - Shows UPnP push health status (healthy/degraded/unavailable)
  - Tracks event counts and last notification timestamps
  - Helps diagnose UPnP connectivity issues
  - Available in device diagnostics

- **UPnP Testing Tools**: Comprehensive diagnostic script for UPnP support verification
  - Test UPnP description.xml accessibility
  - Verify AVTransport and RenderingControl service availability
  - Validate UPnP eventing capability before enabling feature
  - Located at `scripts/test_upnp_description.py`

### Changed

- **Polling Strategy**: Optimized polling intervals with UPnP event system

  - Basic device status: 30 seconds (down from 15) when UPnP is healthy
  - Device info: 120 seconds (unchanged)
  - Multiroom status: 30 seconds (unchanged)
  - Falls back to aggressive polling if UPnP becomes unhealthy
  - Reduces network traffic while maintaining responsiveness

- **Sensor Platform**: Enhanced sensor filtering and capability detection
  - Role sensor always created (essential for multiroom understanding)
  - Input sensor always created (commonly used)
  - Bluetooth output sensor only created when device supports it
  - Audio quality sensors only created when metadata endpoint is available
  - Diagnostic sensor always available for troubleshooting
  - Firmware sensor always created for support purposes

### Technical

- **UPnP Architecture**: Modular implementation following HA core patterns

  - `upnp_client.py` - UPnP client wrapper for `async_upnp_client`
  - `upnp_eventer.py` - Event subscription manager with health tracking
  - `state.py` - State management with UPnP event integration
  - Clean separation of concerns with proper error handling

- **Event Processing**: Efficient LastChange XML parsing

  - Parses AVTransport and RenderingControl XML notifications
  - Extracts play state, volume, mute, track info from events
  - Dispatcher-based state updates to media player entities
  - Handles subscription renewals and resubscription failures gracefully

- **Capability Detection**: Smart sensor creation based on device capabilities
  - Checks coordinator capabilities for audio output support
  - Validates metadata endpoint availability before creating quality sensors
  - Graceful fallback when capability detection fails
  - Reduces entity clutter for devices without features

### Documentation

- **UPnP Testing Guide**: Added comprehensive UPnP testing documentation

  - Step-by-step verification process
  - Diagnostic script usage examples
  - Troubleshooting common UPnP issues
  - Located at `development/UPNP_TESTING.md`

- **Polling Strategy**: Updated polling documentation with UPnP integration
  - Documented adaptive polling based on UPnP health
  - Explained fallback behavior when UPnP unavailable
  - Located at `development/POLLING_STRATEGY.md`

## [0.1.46] - 2025-01-27

### Fixed

- **Audio Pro Client Certificate Loading**: Fixed critical bug preventing Audio Pro devices (A15 MkII, etc.) from connecting
  - Client certificate was never being loaded due to incorrect API usage (`load_cert_chain()` doesn't accept `cadata` parameter)
  - Certificate now properly loaded from temporary file for mutual TLS authentication
  - Audio Pro devices requiring client certificate on port 4443 now connect successfully
  - Improved logging to INFO/WARNING level so certificate loading issues are visible

### Changed

- **Enhanced SSL Certificate Logging**: Certificate loading now logs at INFO level with clear success/failure indicators

## [0.1.45] - 2025-10-28

### Fixed

- **Audio Pro Discovery Bug**: Fixed critical bug preventing Audio Pro devices from being discovered
  - Fixed conditional logic where Audio Pro devices with failed validation were rejected instead of offering manual setup
  - Corrected recognition of a real UUID versus host IP address fallback
  - Devices that fail validation now properly detected and handled per device type
  - Resolves GitHub issue #80

### Testing

- **Discovery Flow Coverage**: Added comprehensive test suite for zeroconf/SSDP discovery (15 new tests)
  - Tests cover successful discovery, failed validation, Audio Pro handling, and edge cases
  - Config flow coverage improved from 10% to 31%
  - Tests prevent regression of Audio Pro discovery issues

### Fixed

- **Setup Retry Log Noise**: Reduced excessive error logging for persistent connection failures during initial setup
  - Added smart logging escalation that reduces log levels for repeated setup retries
  - First 2 attempts log at WARNING level (normal to see)
  - Next 2 attempts (3-4) log at DEBUG level (reduce noise)
  - After 4+ attempts log at ERROR level (device likely offline)
  - Tracks retry count across Home Assistant's automatic retry mechanism
  - Successfully resolves GitHub issue: "most stubborn speaker in the world"
  - Addresses repeated "Failed to communicate with [IP]" error messages during setup

### Testing

- **Setup Retry Testing**: Added test to verify logging escalation works correctly

  - Ensures logging levels adjust properly for multiple consecutive retry attempts
  - Prevents regression of log spam issue in the future

- **Capability Detection Retry**: Reduced logging noise during capability detection failures
  - Same smart escalation applies to device capability detection phase
  - Prevents repeated WARNING messages for devices that fail to connect during discovery

## [0.1.44] - 2025-10-27

### Fixed

- **Audio Output Entity Access**: Fixed capability detection for audio output entities
  - Corrected access to device capabilities (coordinator vs client)
  - WiiM devices now properly maintain audio output support even when API probes fail
  - Prevents greyed-out audio output entities on unsupported devices
  - Ensures proper audio output control on supported devices

## [0.1.43] - 2025-10-27

### Fixed

- **Audio Pro Connectivity Regression**: Fixed protocol/port mismatch in fallback logic
  - Corrected HTTPS/HTTP port assignments (HTTPS on 443/4443/8443, HTTP on 80/8080)
  - Resolves "Cannot connect to host" errors after primary connection attempts fail
  - Addresses GitHub issue #80

## [0.1.42] - 2025-10-26

### Fixed

- **Audio Pro MkII Initial Connection**: Fixed discovery failing to connect to Audio Pro MkII devices
  - Speculative port 4443 discovery with client certificate during initial setup
  - Resolves "Failed to communicate" errors on first connection

## [0.1.41] - 2025-01-27

### Added

- Unofficial API services (Bluetooth scan, channel balance, SPDIF delay, LMS, touch buttons)
- Channel balance number entity (`number.*_channel_balance`)

### Fixed

- Audio Pro connectivity: add HTTPS 8443 fallback, attempt client cert mTLS on 4443, and auto-fallback from `getPlayerStatusEx` to `getStatusEx`

### Technical

- Improved validation/logging and concise service schemas

## [0.1.40] - 2025-10-26

### Fixed

- **Group Media Player Image Fetching**: Fixed ImportError when fetching media images for group coordinator entities
  - Changed import from non-existent `MediaControllerMedia` to correct `MediaPlayerController` class
  - Group media player now properly delegates to MediaPlayerController for image fetching

## [0.1.39] - 2025.10.26

### Added

- **Unofficial API Endpoints Support**: Added support for reverse-engineered WiiM HTTP API endpoints

  - Bluetooth device scanning and discovery
  - Audio settings (SPDIF sample rate, channel balance)
  - Squeezelite/Lyrion Music Server (LMS) integration
  - Touch button controls and alternative LED methods
  - All endpoints clearly marked as unofficial and may not work on all firmware versions

- **New Home Assistant Services**:
  - `wiim.scan_bluetooth` - Scan for nearby Bluetooth devices
  - `wiim.set_channel_balance` - Adjust left/right channel balance
  - `wiim.set_spdif_delay` - Set SPDIF sample rate switch delay
  - `wiim.discover_lms_servers` - Search for LMS servers on network
  - `wiim.connect_lms_server` - Connect to Lyrion Music Server
  - `wiim.set_auto_connect_lms` - Enable/disable LMS auto-connect
  - `wiim.set_touch_buttons` - Enable/disable device touch buttons

### Fixed

- **Audio Pro MkII Support**: Added full support for Audio Pro MkII devices (A10 MkII, A15 MkII, A28, C10 MkII)
  - Client certificate authentication (mTLS) on port 4443
  - Automatic protocol/port detection (4443 → 8443 → 443)
  - API endpoint fallbacks for limited command set
  - Generation-specific capability profiles

### Documentation

- **Unofficial API Documentation**: Added comprehensive documentation for reverse-engineered endpoints
- **Service Examples**: Added automation examples for new services in user guide
- **Safety Warnings**: Clear warnings about firmware compatibility and testing requirements

### Technical

- **Modular API Architecture**: Extended the mixin-based API architecture with new modules (BluetoothAPI, AudioSettingsAPI, LMSAPI, MiscAPI)
- **Audio Pro Response Handling**: Added generation-aware response validation and normalization
- **Device Capability Detection**: Enhanced firmware capability detection for Audio Pro devices
- **Error Handling**: Improved error handling with proper WiiM-specific exceptions
- **Code Quality**: Enhanced linting compliance and consistent code style

## [0.1.38] - 2025.10.25

### Fixed

- **Audio Pro Device Discovery**: Enhanced discovery and validation for Audio Pro devices

  - Added graceful fallback for Audio Pro devices that fail auto-discovery validation
  - Improved protocol prioritization (HTTPS first for MkII/W-Series devices)
  - Enhanced error messages and user guidance for Audio Pro device setup

- **Player Status Sync**: Fixed player status updates when controlled by external apps
  - Improved detection of playback state changes from WiiM/Audio Pro mobile apps
  - Enhanced polling to capture status changes from external control sources

## [0.1.37] - 2025.01.27

### Fixed

- **Code Quality**: Improved linting compliance and code organization
  - Fixed assert statements in test files
  - Removed unused imports and variables
  - Organized import statements across test files
  - Reduced linting errors from 79 to 53 (ruff) and 31 to 17 (flake8)

## [0.1.35] - 2025.10.24

### Added

- **Enhanced Audio Pro Support**: Comprehensive compatibility for Audio Pro MkII and W-Generation devices
  - Automatic protocol detection (HTTP/HTTPS) based on device generation
  - Enhanced response validation for Audio Pro specific API variations
  - Generation-aware optimizations (MkII, W-Generation, Original)
  - Improved device naming and validation feedback

### Fixed

- **Discovery Improvements**: Enhanced device discovery and validation
  - Better handling of Audio Pro devices during initial setup
  - Improved error messages for connection validation failures
  - Enhanced device capability detection for newer Audio Pro models

### Technical

- **Protocol Priority System**: Smart HTTPS/HTTP ordering based on device capabilities
- **Audio Pro Response Handling**: Enhanced parsing for Audio Pro API variations
- **Generation Detection**: Automatic Audio Pro generation detection for optimized settings
- **Enhanced Logging**: Clear Audio Pro specific validation and error messages

## [0.1.34] - 2025.10.23

### Fixed

- **Discovery and Validation**: Enhanced device discovery and connection validation
  - Improved error handling for Audio Pro devices during setup
  - Better validation feedback for connection issues
  - Enhanced device capability detection

### Technical

- **Protocol Detection**: Improved HTTP/HTTPS protocol detection for Audio Pro devices
- **Error Handling**: Enhanced error messages and validation feedback

## [0.1.33] - 2025-10-23

### Fixed

- **IPv6 Port Parsing**: Fixed IPv6 address parsing with ports in brackets format `[2001:db8::1]:8080`
- **Discovery Improvements**: Enhanced device discovery and validation for Audio Pro devices

### Technical

- **IPv6 Support**: Improved IPv6 address handling in WiiMClient constructor
- **Protocol Detection**: Enhanced HTTP/HTTPS protocol detection for Audio Pro devices

## [0.1.32] - 2025-10-23

### Added

- **Enhanced Device Validation**: Multi-protocol fallback system (HTTPS:443 → HTTPS:4443 → HTTP:80 → HTTP:8080)
- **Audio Pro MkII Support**: Added compatibility for A10 MkII, A15 MkII, A28, and C10 MkII models
- **Improved Discovery**: Enhanced zeroconf, SSDP, and integration discovery with better error handling

### Fixed

- **Validation Failures**: Devices that fail auto-validation are now offered for manual setup instead of being rejected
- **Protocol Compatibility**: Better handling of devices with non-standard HTTP/HTTPS configurations
- **Error Logging**: More detailed logging to help troubleshoot connection issues

### Technical

- **Graceful Degradation**: Enhanced error handling matches python-linkplay library's robust approach
- **Legacy Device Detection**: Improved firmware capability detection for newer Audio Pro models

## [0.1.31] - 2025-01-22

### Fixed

- **Auto Release Workflow**: Fixed version detection issue that was preventing releases from being created

## [0.1.30] - 2025-01-22

### Added

- **GitHub Star Request**: Added prominent call-to-action in README for users to star the repository

## [0.1.29] - 2025-01-22

### Added

- **Audio Output Mode Control**: Added comprehensive audio output mode selection and monitoring
  - **Audio Output Mode Select**: New select entity for controlling hardware output modes
  - **Output Modes**: Line Out, Optical Out, Coax Out, Bluetooth Out
  - **Bluetooth Output Status**: Sensor showing when Bluetooth output is active
  - **Audio Cast Status**: Sensor showing when audio cast mode is active
  - **Real-time Monitoring**: 15-second polling for output status updates
  - **Automation Support**: Full automation and script integration for output switching
  - **Device Compatibility**: Works with WiiM Amp and other devices with multiple output options

### Fixed

- **Source Field Display**: Fixed blank "Source" field in Home Assistant media player UI

  - **Apple Music Support**: Added proper mapping for Apple Music streaming service
  - **Source Mapping**: Streaming services (AirPlay, Spotify, Apple Music, etc.) now show their actual service names in the UI instead of generic "Ethernet"
  - **UI Consistency**: Source dropdown now shows only physical input sources (Bluetooth, Line In, Optical, etc.) - network streaming services are handled automatically
  - **Media Content Source**: Implemented `media_content_source` property for streaming service identification

- **Audio Output Mode Stability**: Fixed audio output mode constantly changing from "Line Out" to blank

  - **Polling Optimization**: Improved 15-second polling interval for audio output status
  - **Data Flow**: Fixed audio output data propagation from API to status model
  - **Error Handling**: Added robust error handling for test environments and production

- **Source List Restoration**: Restored all previously supported input sources
  - **Complete Source List**: Re-added Coaxial, HDMI, ARC, USB, and Line In 2 to selectable sources
  - **User Experience**: Maintains compatibility with existing automations and configurations
  - **Device Support**: Full support for all WiiM device input types

### Technical

- **API Integration**: Added `getNewAudioOutputHardwareMode` and `setAudioOutputHardwareMode` API endpoints
- **Output Mode Mapping**: Proper mapping between API values and user-friendly mode names
- **Status Propagation**: Audio output data integrated into device status model
- **Entity Architecture**: New select platform entity for output mode control
- **Sensor Enhancement**: Additional sensors for Bluetooth and audio cast status monitoring
- **Polling Optimization**: Efficient 15-second polling interval for output status updates
- **Source System**: Enhanced two-layer source system (Input/Connection + Service/Content)
- **Code Quality**: Removed temporary debugging code, improved error handling, and enhanced test compatibility

## [0.1.27] - 2025-01-15

### Fixed

- **Critical NAS Duration Display Issue**: Fixed incorrect song length display when playing from NAS sources
  - Root cause was `media_position_updated_at` returning `float` (Unix timestamp) instead of `datetime.datetime` object
  - Home Assistant's optimistic playback time calculations require proper datetime objects to function correctly
  - Duration now displays correctly during both playback and pause states for NAS sources
  - Fixed by converting Unix timestamps to datetime objects using `utc_from_timestamp()`
  - Addresses GitHub issue #77: Song Length Wrong from NAS

### Technical

- **Data Type Compliance**: `media_position_updated_at` now returns proper `datetime.datetime | None` type
- **Timestamp Conversion**: Added proper Unix timestamp to datetime conversion for Music Assistant compatibility
- **Code Cleanup**: Removed unnecessary duration tracking workaround code that was added to try to fix the wrong problem
- **Architecture Compliance**: Follows established Home Assistant patterns used by other integrations (Sonos, Cast, Bang & Olufsen)

## [0.1.24] - 2025-10-15

### Added

- **Audio Quality Sensors**: Added comprehensive audio quality monitoring sensors
  - **Audio Quality Sensor**: Consolidated sensor showing sample rate, bit depth, and bit rate
  - **Sample Rate Sensor**: Individual sensor for current track's sample rate (Hz)
  - **Bit Depth Sensor**: Individual sensor for current track's bit depth (bits)
  - **Bit Rate Sensor**: Individual sensor for current track's bit rate (kbps)
  - Sensors automatically detect and display audio quality information from getMetaInfo API
  - Only created for devices that support metadata (getMetaInfo endpoint)
  - Provides detailed audio specifications for audiophiles and technical users
  - Addresses GitHub issue #78: Metadata Info sensors request

### Technical

- **Metadata Processing**: Enhanced TrackMetadata model with audio quality fields
- **Field Extraction**: Added robust audio quality field extraction from getMetaInfo responses
- **Sensor Architecture**: Integrated audio quality sensors into existing sensor platform
- **Device Compatibility**: Graceful handling of devices without metadata support

## [0.1.21] - 2025-09-25

### Fixed

- **Group Coordinator UI Issues**: Fixed multiple group coordinator display and behavior issues
  - Group coordinators no longer appear in join/unjoin menus (excluded GROUPING feature)
  - Dynamic naming now always shows "Group Master" suffix for consistency
  - Fixed Master Bedroom group coordinator visibility issues
  - Improved role detection and immediate UI updates when group roles change
  - Fixed slave speaker input showing "unknown" instead of "Follower" after ungrouping
  - Enhanced role change detection with explicit state updates for immediate UI refresh

### Changed

- **Group Coordinator Naming**: Group coordinator entities now consistently display "Speaker Name Group Master" regardless of availability state
- **Role Change Detection**: Added immediate UI state updates when speaker roles change (master/slave/solo transitions)

## [0.1.20] - 2025-01-27

### Added

- **TTS Support**: Full Text-to-Speech integration support for all TTS engines
  - Google Cloud TTS, Google Translate TTS, Amazon Polly, eSpeak, Microsoft Azure, and more
  - Automatic detection of TTS media sources (`media-source://tts/`)
  - Enhanced media source resolution with TTS-specific error handling
  - Comprehensive logging for TTS content playback
  - Optimistic UI updates for immediate TTS feedback

### Fixed

- **Group Join Controls**: Fixed missing group join functionality in Home Assistant media player UI
  - Improved availability logic to ensure group join controls are visible
  - Added debug logging to help diagnose grouping feature issues
  - Enhanced entity state handling for better UI compatibility
  - Fixed `media_position_updated_at` property to respect entity availability (regression from v0.1.19)

### Technical

- **Media Source Handling**: Enhanced `_is_tts_media_source()` method for reliable TTS detection
- **Audio Validation**: Improved `_is_audio_media_source()` to always allow TTS content
- **Error Handling**: TTS-specific error messages and fallback handling
- **Test Coverage**: Comprehensive test suite for TTS functionality
- **Availability Logic**: Refined entity availability checks for better UI feature exposure

## [0.1.19] - 2025-01-27

### Fixed

- **Test Suite**: Fixed failing test `test_media_properties_unavailable` in group media player

  - Updated test expectation for `media_position_updated_at` to expect timestamp instead of `None` when unavailable
  - Maintains Media Assistant compatibility by always returning valid timestamps
  - Test now correctly validates the intended behavior rather than expecting incorrect behavior

- **Coordinator Polling**: Fixed critical `TypeError` in backoff logic
  - Resolved "unsupported type for timedelta seconds component: datetime.timedelta" error
  - Fixed issue where `backoff_interval` was already a `timedelta` but was being wrapped in another `timedelta`
  - Coordinator polling now properly handles connection failures without crashing

### Technical

- **Code Quality**: Updated to modern Python syntax (`isinstance` with union types)
- **Error Handling**: Improved coordinator error recovery and backoff logic
- **Test Accuracy**: Enhanced test coverage to reflect actual component behavior

## [0.1.18] - 2025-01-27

### Fixed

- **Reboot Device Service**: Fixed critical issue preventing WiiM device restart from Home Assistant
  - Resolved "Failed to perform the action wiim.reboot_device. Unknown error" error
  - Fixed JSON parsing error "Expecting value: line 1 column 1 (char 0)" when device doesn't respond after reboot command
  - Added global service support for `wiim.reboot_device` and `wiim.sync_time`
  - Service now works both as global service (`wiim.reboot_device`) and entity service (`media_player.reboot_device`)

### Technical

- **Service Registration**: Added global service registration using `async_register_admin_service`
- **Response Handling**: Enhanced API client to gracefully handle empty responses and parsing errors from reboot commands
- **Error Recovery**: Improved error handling for commands that don't return proper responses (like reboot)
- **Service Documentation**: Updated services.yaml to include required entity_id field for global services

## [0.1.17] - 2024-08-22

### Fixed

- **Music Assistant Integration**: Fixed critical issue preventing multiple WiiM devices from registering with Music Assistant
  - Resolved `TypeError: fromisoformat: argument must be str` error in Music Assistant
  - All WiiM devices now properly register with Music Assistant instead of just the first one
  - Improved timestamp handling to ensure `media_position_updated_at` always returns valid values

### Technical

- **Timestamp Validation**: Enhanced `get_media_position_updated_at()` method to always return valid timestamps
- **Position Validation**: Added robust validation for media position values to prevent edge case errors
- **Code Quality**: Updated to modern Python syntax (`isinstance` with union types)
- **Error Prevention**: Added safeguards to prevent `None` values from causing

## [0.1.16]

### Fixed

- **Service Registration**: Fixed missing WiiM custom services not appearing in Home Assistant automations
  - `wiim.play_preset` - Play hardware presets (1-20)
  - `wiim.play_url` - Play from URL (radio streams, files)
  - `wiim.play_playlist` - Play M3U playlists
  - `wiim.set_eq` - Configure equalizer (presets or custom 10-band)
  - `wiim.play_notification` - Play notification sounds
  - `wiim.reboot_device` - Restart the WiiM device
  - `wiim.sync_time` - Synchronize device time

### Technical

- **Service Implementation**: Added proper service registration in media player platform setup
- **Test Environment**: Fixed test import issues and improved test coverage

## [1.0.15]

### Fixed

- **Group State UI Updates**: Added optimistic UI updates for group join/ungroup operations
- **Ungroup Responsiveness**: Immediate UI feedback when ungrouping speakers
- **Group State Synchronization**: Faster group state changes in mixed device setups

### Added

- **Optimistic Group State**: Immediate UI updates for group operations
- **Group State Properties**: Enhanced group state tracking and display

## [1.0.14]

### Fixed

- **Speaker Grouping State Change Latency**: Fixed firmware compatibility issues causing delays in group state changes
- **Legacy Device Support**: Improved support for older LinkPlay-based devices (Audio Pro, etc.)
- **Adaptive Polling**: Enhanced polling intervals based on device type and activity state
- **Error Recovery**: Better handling of malformed API responses from legacy devices
- **Test Suite**: Fixed test environment issues and improved test coverage

### Added

- **Firmware Capability Detection**: Automatic detection of device capabilities and API support
- **Enhanced Role Detection**: Improved master/slave role detection for multiroom groups
- **Optimistic UI Updates**: Immediate UI feedback for better user experience
- **Debounced Volume Control**: Reduced network traffic for volume slider operations

### Technical

- **API Client Improvements**: Firmware-specific request handling and retry logic
- **Coordinator Enhancements**: Better error recovery and state synchronization
- **Code Organization**: Refactored into focused, maintainable modules

## [0.1.12]

### Fixed

- **Volume Control Reliability**: Fixed volume up/down buttons and slider not working correctly
  - Volume up/down buttons now properly change device volume with configurable step (default 5%)
  - Volume slider now uses debouncing to prevent command flooding during rapid drags
  - Fixed volume step calculation to handle both percentage and decimal values correctly
  - Removed premature clearing of pending volume state that prevented debounced commands from being sent
  - Volume commands now properly reach the device and change actual volume levels

### Improved

- **Volume Control Performance**: Enhanced volume control responsiveness and efficiency
  - Implemented 0.5-second debouncing for all volume changes (buttons and slider)
  - Optimistic UI updates provide immediate feedback while commands are queued
  - Reduced network traffic by consolidating rapid volume changes into single commands
  - Improved volume step handling with fallback to 5% when configuration is invalid

## [0.1.11]

### Fixed

- **Group Coordinator Entity Naming**: Fixed inconsistent entity naming for group coordinator entities
  - Group coordinator entities now correctly use `_group_coordinator` suffix instead of `_group`
  - Entity IDs now match documentation examples (e.g., `media_player.living_room_group_coordinator`)
  - Fixes device identifier inconsistency that caused entity IDs to differ from documented behavior

## [0.1.10]

### Fixed

- **Group Media Player State Logic**: Fixed test failure in group media player state handling
  - Device offline now correctly shows 'unavailable' (returns `None`)
  - Group inactive (solo/no members) now correctly shows 'idle' (returns `MediaPlayerState.IDLE`)
  - Improved state logic to distinguish between device availability and group activity

## [0.1.9]

### Fixed

- **Offline Device State**: Fixed media player entities showing 'idle' state when device goes offline
  - Devices now correctly show as 'unavailable' in Home Assistant when power is disconnected or network connection is lost
  - Both regular media player and group media player entities now return `None` state when unavailable
  - Follows proper Home Assistant availability conventions for immediate user feedback

## [0.1.8]

### Improved

- **Optimistic State Handling**: Enhanced media player responsiveness with immediate UI feedback
  - Playback state changes (play/pause/stop) now show instantly in the UI without waiting for device confirmation
  - Volume and mute changes provide immediate visual feedback while the device processes the command
  - Source switching shows the new source immediately for better user experience
  - Shuffle and repeat mode changes reflect instantly in the UI
  - Smart timeout handling prevents optimistic state from persisting if device doesn't respond (3s for playback, 10s for other states)

### Fixed

- Fixed potential UI flickering during state transitions by properly managing optimistic state lifecycle
- Improved state synchronization between UI and device by only clearing optimistic state when device confirms the change
- Enhanced volume slider behavior with proper debouncing to prevent command flooding
