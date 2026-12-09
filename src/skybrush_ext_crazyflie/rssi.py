"""Conversion of radio signal strength measurements to the RSSI values in the
status of a UAV.
"""

__all__ = ("rssi_dbm_to_percentage",)


RSSI_DBM_AT_0_PERCENT = -90
"""Signal strength in dBm that corresponds to 0% RSSI.

Provisional value, to be calibrated with lab measurements. A 2 Mbps link of a
Crazyradio typically starts losing packets somewhere in the high -80s.
"""

RSSI_DBM_AT_100_PERCENT = -40
"""Signal strength in dBm that corresponds to 100% RSSI.

Provisional value, to be calibrated with lab measurements.
"""


def rssi_dbm_to_percentage(value: float | None) -> int | None:
    """Converts a signal strength in dBm, as reported by a Crazyradio, to an
    RSSI percentage.

    Signal strengths at or below `RSSI_DBM_AT_0_PERCENT` are 0%, signal
    strengths at or above `RSSI_DBM_AT_100_PERCENT` are 100%, and values in
    between are interpolated linearly.

    Parameters:
        value: the signal strength in dBm, or ``None`` if it is unknown

    Returns:
        the RSSI percentage between 0 and 100, or ``None`` if the input was
        ``None``
    """
    if value is None:
        return None

    low, high = RSSI_DBM_AT_0_PERCENT, RSSI_DBM_AT_100_PERCENT
    percentage = round((value - low) * 100 / (high - low))
    return min(100, max(0, percentage))
