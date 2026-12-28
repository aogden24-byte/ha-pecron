"""The AC Charge Speed select must hold its commanded value.

The F5000 honours the AC charge-speed command but keeps reporting that field
back as 0, so clearing the optimistic value on a timer snapped the control to a
wrong "0%". An optimistic select holds the commanded value across coordinator
updates; a normal select still reverts to the device readback once settled.
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

from custom_components.pecron_plus.select import (
    PecronSelect,
    PecronSelectDescription,
)


def _make_select(*, optimistic: bool, device_value: int) -> PecronSelect:
    coordinator = MagicMock()
    coordinator.data = {
        "DK": {"properties": SimpleNamespace(ac_charge_speed=device_value)}
    }
    device = MagicMock()
    device.device_name = "Pecki"
    device.product_name = "F5000LFP"
    device.device_key = "DK"
    desc = PecronSelectDescription(
        key="ac_charge_speed",
        name="AC Charge Speed",
        api_method="set_ac_charge_speed",
        property_code="ac_charging_power_ios",
        options=["0%", "10%", "20%"],
        option_map={"0%": "0", "10%": "1", "20%": "2"},
        optimistic=optimistic,
    )
    value_to_label = {"0": "0%", "1": "10%", "2": "20%"}
    select = PecronSelect(coordinator, "DK", device, desc, value_to_label)
    select.async_write_ha_state = MagicMock()
    return select


def test_optimistic_select_holds_commanded_value_when_device_reports_zero() -> None:
    select = _make_select(optimistic=True, device_value=0)
    select._attr_current_option = "20%"

    select._handle_coordinator_update()

    assert select.current_option == "20%"


def test_non_optimistic_select_reverts_to_device_readback_once_settled() -> None:
    select = _make_select(optimistic=False, device_value=1)
    select._attr_current_option = "20%"
    select._last_change_time = None

    select._handle_coordinator_update()

    assert select.current_option == "10%"
