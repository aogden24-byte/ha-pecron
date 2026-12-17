"""Constants for the Pecron integration."""

from typing import Final

DOMAIN: Final = "pecron_plus"

# Configuration
CONF_EMAIL: Final = "email"
CONF_PASSWORD: Final = "password"
CONF_REGION: Final = "region"
CONF_REFRESH_INTERVAL: Final = "refresh_interval"

# Defaults
DEFAULT_REFRESH_INTERVAL: Final = 300  # cloud poll floor, seconds (account quota)
DEFAULT_REGION: Final = "US"

# Supported regions
REGIONS: Final = ["US", "EU", "CN"]

# Device attributes
ATTR_DEVICE_KEY: Final = "device_key"
ATTR_PRODUCT_KEY: Final = "product_key"
ATTR_PRODUCT_NAME: Final = "product_name"
ATTR_FIRMWARE_VERSION: Final = "firmware_version"

# Sensor types
SENSOR_BATTERY_PERCENTAGE: Final = "battery_percentage"
SENSOR_TOTAL_INPUT_POWER: Final = "total_input_power"
SENSOR_TOTAL_OUTPUT_POWER: Final = "total_output_power"
SENSOR_REMAINING_CHARGING_TIME: Final = "remaining_charging_time"
SENSOR_REMAINING_DISCHARGING_TIME: Final = "remaining_discharging_time"
SENSOR_AC_OUTPUT_VOLTAGE: Final = "ac_output_voltage"
SENSOR_AC_OUTPUT_POWER: Final = "ac_output_power"
SENSOR_AC_OUTPUT_FREQUENCY: Final = "ac_output_frequency"

# Switch types
SWITCH_AC: Final = "ac_switch"
SWITCH_DC: Final = "dc_switch"
SWITCH_UPS: Final = "ups_status"

# Services
SERVICE_SET_PROPERTY: Final = "set_property"
ATTR_PROPERTY_CODE: Final = "property_code"
ATTR_VALUE: Final = "value"

# Transports and priority selection
CONF_PRIORITY_1: Final = "priority_1"
CONF_PRIORITY_2: Final = "priority_2"
CONF_PRIORITY_3: Final = "priority_3"
PRIORITY_KEYS: Final = (CONF_PRIORITY_1, CONF_PRIORITY_2, CONF_PRIORITY_3)
DEFAULT_PRIORITIES: Final = ("ble", "tcp", "cloud")
CONF_SCAN_INTERVAL_LOCAL: Final = "scan_interval_local"
DEFAULT_SCAN_INTERVAL_LOCAL: Final = 15
CONF_HOST_PREFIX: Final = "host_"
CONF_KEY_PREFIX: Final = "key_"
CONF_DEVICE_CACHE: Final = "device_cache"

# Selector tuning: a link is demoted after FAIL_LIMIT consecutive failures,
# then only re-probed with exponential backoff until it answers again.
LINK_FAIL_LIMIT: Final = 3
LINK_PROBE_BACKOFF_START: Final = 60
LINK_PROBE_BACKOFF_MAX: Final = 900
STALE_POLL_LIMIT: Final = 3
# Keep the last good values available through transient link outages (e.g. a
# BLE reconnect, which can take a minute or two). Entities only go unavailable
# once the newest data is older than this, regardless of how many polls failed
# in between. Count-based blanking alone was too twitchy at a 5 s poll.
STALE_VALUES_TIMEOUT: Final = 600.0

# Cloud MQTT push stream (pecron-monitor's fast path)
CONF_PUSH_STREAM: Final = "push_stream"
DEFAULT_PUSH_STREAM: Final = True
# How often to ask the station (via cloud REST, 1 API request each) for
# high-frequency reporting. 0 disables. The Pecron app re-sends every 15-20 s;
# the account quota is about 1,280 requests a day.
CONF_FAST_REPORT_INTERVAL: Final = "fast_report_interval"
DEFAULT_FAST_REPORT_INTERVAL: Final = 120
FAST_REPORT_CODE: Final = "high_frequency_reporting"
FAST_REPORT_MODE: Final = 3  # LAN + Wi-Fi/cloud
