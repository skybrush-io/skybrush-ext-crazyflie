"""Tests for the RSSI reporting of the `crazyflie` extension."""

from types import SimpleNamespace

from pytest import mark

from skybrush_ext_crazyflie.driver import CrazyflieDriver, CrazyflieUAV
from skybrush_ext_crazyflie.rssi import rssi_dbm_to_percentage


@mark.parametrize(
    "dbm,expected",
    [
        (None, None),
        (-120, 0),
        (-90, 0),
        (-89, 2),
        (-65, 50),
        (-64, 52),
        (-40, 100),
        (-18, 100),
    ],
)
def test_rssi_dbm_to_percentage(dbm: float | None, expected: int | None):
    assert rssi_dbm_to_percentage(dbm) == expected


def fake_crazyflie(rssi: int | None):
    return SimpleNamespace(rssi=SimpleNamespace(value=rssi))


def test_rssi_is_not_reported_by_radios_that_cannot_measure_it():
    uav = CrazyflieUAV("01", driver=CrazyflieDriver())
    for _ in range(3):
        assert uav._get_rssi_for_status(fake_crazyflie(None)) == []  # type: ignore


def test_rssi_reports_unknown_after_measurements_stop():
    uav = CrazyflieUAV("01", driver=CrazyflieDriver())
    assert uav._get_rssi_for_status(fake_crazyflie(None)) == []  # type: ignore
    assert uav._get_rssi_for_status(fake_crazyflie(-60)) == [60]  # type: ignore
    assert uav._get_rssi_for_status(fake_crazyflie(None)) == [-1]  # type: ignore


def test_rssi_state_is_reset_on_reconnection():
    uav = CrazyflieUAV("01", driver=CrazyflieDriver())
    assert uav._get_rssi_for_status(fake_crazyflie(-60)) == [60]  # type: ignore
    uav._reset_status_variables()
    assert uav._get_rssi_for_status(fake_crazyflie(None)) == []  # type: ignore
