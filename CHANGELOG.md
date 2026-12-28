# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.12.1] - 2026-12-28

### Fixed
- AC Charge Speed no longer snaps back to "0%" a few seconds after you set it. The station honours the command but keeps reporting that setting back as `0`, so the control now holds the commanded value (and restores it across restarts) instead of reverting to the device's stale readback.

## [0.12.0] - 2026-12-28

### Fixed
- Battery SOC now comes from the per-pack BMS value (`host_packet_electric_percentage`) rather than the station's system-aggregate field, which intermittently flickers to `0` — and is echoed by lone keepalive frames — while voltage holds steady. The SOC sensor no longer jumps to 0% on a full pack.
- The direct Wi-Fi (TCP) path enables high-frequency reporting (property 100) on its session, so a station reached over Wi-Fi without the ESP gateway returns data instead of sitting in `setup_retry`.

### Added
- Stub-only resilience: the Wi-Fi link holds the last complete reading through brief demotes and cycles its session to re-enter full reporting, but if no complete frame arrives from any transport for a few minutes the device is marked unavailable instead of serving a frozen snapshot.
- Last-good values are held through a transient outage instead of blanking on a short reconnect.

## [0.11.2] - 2026-12-08

### Fixed
- Read status data from `0x7036` frames. WiFi-module firmware 2.1.0 (`WIFI01R13A04_OCPU_QTH_MCU_2.1.0`) moved the status payload out of `0x0014`/`0x0012` and into `0x7036` frames, which the decoder was discarding — leaving the device stuck in "no data fields in the reply". The body is the same AES-CBC-wrapped TTLV, so it now decodes through the normal report path.

## [0.11.1] - 2026-12-04

### Changed
- Updated the brand icon to a detailed F5000 render, without manufacturer wordmarks.

## [0.11.0] - 2026-12-04

### Changed
- **Breaking — integration domain renamed from `pecron` to `pecron_plus`.** The display name is now "Pecron Plus", to avoid a collision with the existing `jsight/ha-pecron` integration, which already owns the `pecron` domain and brand. Entities are keyed by domain, so this is a breaking change: remove the old Pecron integration and add "Pecron Plus" fresh. Entity IDs and the `pecron.set_property` service become `pecron_plus.*`; automations and dashboards that reference the old IDs must be repointed.

## 0.8.0

- Cloud push stream (as pecron-monitor): MQTT over WebSocket to the Quectel broker, subscribed to each station's `bus_` topic. Live values with no API quota; REST is only used when the stream goes quiet.
- High-frequency reporting: requests `high_frequency_reporting = 3` via cloud every 120 s by default (configurable, 0 = off; 1 API call each).
- Local links send the same request (value 3) every 15 s, as the Pecron app does.

## [0.7.0] - 2026-11-25

### Added
- **Local connections**: Bluetooth (local adapter or ESPHome proxy) and Wi-Fi TCP (port 6607) alongside the cloud, with automatic LAN discovery of the station.
- **Priority selector**: choose the order of Bluetooth, Wi-Fi and cloud, or disable any of them. Per-connection health tracking with demotion after 3 failures, exponential re-probe back-off and automatic promotion.
- **Diagnostic entities**: a Connection sensor (active link) and one connectivity sensor per link with failure counts and the last error.
- Separate local and cloud poll intervals; optional fixed IP per station.
- Offline start: device data model and local key are cached, so local connections work when the cloud is unreachable.
- HACS and hassfest validation workflow; brand icons.

### Changed
- Writes (switches, selects, `pecron.set_property`) go through the active connection and fall back to the next healthy one.
- Device data stays available for 3 failed polls before entities go unavailable.
- The TSL is fetched once and cached instead of on every poll.
- Default cloud poll interval is now 300 s.

### Fixed
- `pecron.set_property` reported failures using a non-existent `result.message` attribute.

## [0.6.1] - 2026-07-30

### Fixed
- **Misleading `cannot_connect` error on login (#6)**: wrong-region login failures were being classified as a generic connection error instead of an authentication error. Each Pecron region signs login requests with a different secret, so selecting the wrong region rejects the login identically to a wrong password — but the message told users to check their internet connection instead of suggesting they try another region. The config flow now uses the API library's typed `AuthenticationError` instead of fragile string matching, and the `invalid_auth` message now mentions region as a possible cause.

## [0.6.0] - 2026-07-30

### Added
- **Battery pack sensors**: Exposes battery voltage in volts, signed battery current in amperes, calculated battery power in watts, and battery temperature in degrees Celsius when supported by the device TSL. Battery power is positive while charging and negative while discharging.

### Changed
- Battery voltage defaults to two decimal places and battery power defaults to one decimal place in Home Assistant displays.
- Upgraded to unofficial-pecron-api v0.4.1 (adds `eco_onoff_us` as an alternate property code for Eco Silent Mode on some device models)
- Tested and developed against Home Assistant 2026.7.4 (up from 2024.1.0); raised the declared minimum supported version to 2024.11.0
- `DataUpdateCoordinator` now passes `config_entry` explicitly instead of relying on the deprecated ContextVar lookup, which Home Assistant 2026.8 turns into a hard failure

### Fixed
- Read battery voltage, current, and temperature from the nested battery packet exposed by the Pecron API and discover all three sensors through its `host_packet_data_jdb` TSL property.
- **Crash on setup when no devices are usable or initial fetch fails**: replaced all uses of the removed `hass.components.persistent_notification` accessor with the current `homeassistant.components.persistent_notification.async_create(hass, ...)` API. Previously, any code path that tried to show a persistent notification (no devices found, initial connection failure, invalid/read-only property, failed switch/select control) raised `AttributeError: 'HomeAssistant' object has no attribute 'components'` on modern Home Assistant, aborting integration setup entirely instead of surfacing the intended message (#8)

## [0.5.0] - 2026-04-10

### Changed
- **Dynamic AC Charge Speed options from TSL specs**: Options are now derived from each device model's TSL metadata instead of being hardcoded. E300LFP shows 0%/25%/50%/75%/100% (values 0-4), E3600LFP shows 10%/20%/.../100% (values 1-10), and other models will automatically get their correct options.
- Upgraded to unofficial-pecron-api v0.4.0 (adds `TslProperty.enum_values` and `enum_map` for ENUM properties)
- Graceful fallback to E300LFP defaults if TSL specs are unavailable

### Fixed
- AC Charge Speed select showing wrong options for E3600LFP and other non-E300LFP models (#5)

## [0.4.1] - 2026-03-31

### Added
- **AC Input Power sensor** - Grid/AC charging power (W), extracted from `ac_data_input_hm` struct
- **DC Input Power sensor** - Solar/DC input power (W), extracted from `dc_data_input_hm` struct
- Both sensors use TSL-based discovery and only appear for devices that report these properties

### Changed
- Sensor descriptor supports struct field extraction for STRUCT-type TSL properties
- TSL filtering now handles `_data_input_hm` code variants for struct sensors

## [0.4.0] - 2026-03-28

### Added
- **AC Charge Speed Control**: New select entity to control AC charging power level
  - Options: 0%, 25%, 50%, 75%, 100%
  - Optimistic UI updates with 20-second settling period
  - Delayed refreshes at 5s and 15s for state reconciliation
  - TSL-based discovery: only created for devices that support `ac_charging_power_ios`
- **New select platform**: Framework for future dropdown-style controls

### Changed
- Upgraded to unofficial-pecron-api v0.3.0 (adds `set_ac_charge_speed()` and expanded device properties)

## [0.3.5] - 2026-02-15

### Fixed
- **Eliminated UI flicker during switch toggles**
  - Problem: Switches showed ON → OFF → ON pattern when toggling
  - Root cause: Immediate coordinator refresh returned stale state, clearing optimistic update
  - Solution: 20-second settling period keeps optimistic state while device processes change
  - Stale coordinator updates ignored during settling period
  - UI now shows smooth ON/OFF transitions without flickering back to old state
- Switch state synchronization now rock-solid with optimistic updates + settling period + delayed refreshes

## [0.3.4] - 2026-02-15

### Fixed
- **Enhanced switch state synchronization** with delayed refreshes
  - Added automatic refreshes at 5 seconds and 15 seconds after toggle
  - Accounts for device processing delay
  - Ensures UI eventually syncs even if optimistic update doesn't trigger
  - Multiple refresh attempts catch slow device responses
- Combines optimistic updates (instant feedback) with scheduled polling (guaranteed sync)

## [0.3.3] - 2026-02-15

### Fixed
- **Critical**: Switch state not updating in UI after toggle
  - Implemented optimistic UI updates for instant feedback
  - UI now updates immediately when toggling AC/DC switches
  - State reverts automatically if API call fails
  - Background coordinator refresh confirms actual device state
- Previous behavior: UI showed stale state until next scheduled refresh (up to 10 minutes)
- New behavior: UI updates instantly, confirmed by API within seconds

## [0.3.2] - 2026-02-15

### Added
- **Smart Time Sensor Logic**: Time to Full and Time to Empty sensors now intelligently show N/A based on device state
  - **IDLE** (no power flow): Both sensors show N/A
  - **CHARGING** (input > 0, no output): Show Time to Full, N/A for Time to Empty
  - **DISCHARGING** (output > 0, no input): N/A for Time to Full, show Time to Empty
  - **UPS MODE** (both input and output): Show both values (charging time + runtime if input lost)
- **Always Show Both Sensors**: Both time sensors always appear regardless of TSL availability
- **Robust Edge Case Handling**:
  - Missing properties: Pass through N/A
  - Zero values: Show 0 (indicates battery full/empty, not N/A)
  - Negative power values: Treated as 0 (measurement errors)
  - None/missing power values: Treated as 0

### Changed
- Time sensors bypass TSL filtering (always created)
- Time sensor values are now context-aware instead of raw API values

### Developer
- Added 18 comprehensive unit tests for time sensor logic
- All device states tested (idle, charging, discharging, UPS mode)
- Edge cases: missing properties, zero values, negative/None power values
- Total test count: 43 (all passing)

## [0.3.1] - 2026-02-15

### Fixed
- **Critical**: TSL filtering was too strict, causing switches and some sensors to not appear after integration reload
- TSL property codes use `_hm` suffix (e.g., `ac_switch_hm`) but API maps them to properties without suffix (e.g., `ac_switch`)
- Filtering logic now checks both `property_name` and `property_name_hm` variants
- Switches (AC Output, DC Output) now appear correctly
- UPS Mode binary sensor now appears correctly
- All supported entities are now created properly

### Impact
If you upgraded to v0.3.0 and don't see your switches:
1. Update to v0.3.1
2. Reload the integration (Settings → Devices & Services → Pecron → three dots → Reload)
3. Switches and missing sensors will now appear

## [0.3.0] - 2026-02-14

### Added
- **Controllable Switch Entities**: AC and DC outputs are now controllable switches (previously read-only binary sensors)
  - Turn AC/DC outputs on/off directly from Home Assistant
  - Create automations to control power outputs based on conditions
  - Enhanced error handling with persistent notifications on control failure
- **Advanced Control Service**: New `pecron.set_property` service for power users
  - Control any writable device property via automations or scripts
  - TSL validation ensures only valid properties are modified
  - Auto-converts value types (boolean strings, numbers)
  - Detailed error feedback for troubleshooting
- **TSL-Based Dynamic Discovery**: Integration now queries device capabilities
  - Only creates entities for properties the device actually supports
  - No more 'unavailable' entities for unsupported features
  - Automatically supports new device models without code changes
  - Logs discovered readable and writable properties for diagnostics

### Changed
- Upgraded to unofficial-pecron-api v0.2.0 (adds control capabilities)
- AC and DC outputs moved from binary_sensor platform to switch platform
- Binary sensors now only include UPS Mode and Online status (read-only properties)

### Fixed
- Token refresh now triggers correctly during property fetch failures (not just initial device fetch)
- Authentication errors during `get_device_properties()` now properly reset API and retry
- Case-insensitive detection of authentication errors (5032, token, 401, unauthorized, authentication)

### Developer
- Added comprehensive test suite for token refresh scenarios (16 tests, all passing)
- Improved test coverage for coordinator retry logic
- Enhanced logging for token refresh operations

## [0.2.4] - 2026-02-10

### Fixed
- Automatic token refresh when Pecron API authentication expires
- Integration now handles expired tokens gracefully without requiring manual reload or restart
- Added retry logic (up to 2 attempts) to recover from transient authentication failures
- Improved logging to distinguish between initial login and token refresh operations

## [0.2.3] - 2026-02-10

### Added
- Official Pecron integration icon (256x256px and 512x512px for retina displays)
- Integration now has a professional, branded appearance in Home Assistant UI

## [0.2.2] - 2026-02-10

### Fixed
- Fixed TypeError when instantiating options flow - don't pass config_entry argument as base class handles it automatically

## [0.2.1] - 2026-02-10

### Fixed
- Fixed AttributeError in options flow when accessing integration options
- Removed unnecessary `__init__` override in `PecronOptionsFlow` that was trying to set read-only `config_entry` property

## [0.2.0] - 2026-02-10

### Added
- Dynamic device discovery - new devices automatically detected without HA restart
- Configurable refresh interval (1-60 minutes, default: 10 minutes)
- Options flow to change refresh interval after initial setup
- Comprehensive logging for device discovery and data fetching
- Property name validation and debugging
- Retry logic with exponential backoff for initial data fetch
- Persistent notifications for connection issues and missing devices
- Better error differentiation (auth vs connection vs data errors)

### Fixed
- Critical bug where empty dict check prevented entity creation
- Entity descriptions now properly inherit from Home Assistant base classes
- Property validation warnings for missing attributes

### Changed
- Default refresh interval increased from 5 to 10 minutes (reduces API load)
- Integration automatically reloads when refresh interval is changed

## [0.1.0] - 2026-02-09

### Added
- Initial release of Pecron Home Assistant integration
- Real-time monitoring of battery percentage, input/output power, and switch states
- Multi-device support for accounts with multiple Pecron stations
- Configurable refresh rate for polling device properties
- Switch entities for AC, DC, and UPS mode status (read-only)
- Sensor entities for all key metrics (battery %, power, time estimates)
- Support for multiple regions (US, EU, CN)
- Config flow UI for easy setup
- Manual installation support

### Notes
- Uses unofficial Pecron API (reverse-engineered from Android app)
- Requires Home Assistant 2024.1 or later
- Requires Python 3.11+
