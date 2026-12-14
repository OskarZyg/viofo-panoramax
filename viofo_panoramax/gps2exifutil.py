import datetime
from typing import Tuple

from PIL.TiffImagePlugin import IFDRational


def decimal_to_ifd_dms(value: float) -> Tuple[IFDRational, IFDRational, IFDRational]:
    """
    Convert a decimal degree float into EXIF's (deg, min, sec) rational triple.

    :param value: raw decimal degree float
    :return: IFD rational tuple ready to assign to gps_ifd.
    """

    value = abs(value)

    d = int(value)
    m_float = (value - d) * 60
    m = int(m_float)
    s = (m_float - m) * 60

    return (
        IFDRational(d, 1),
        IFDRational(m, 1),
        IFDRational(int(round(s * 100)), 100),
    )

def datetime_to_ifd_timestamp(value: datetime.datetime) -> Tuple[IFDRational, IFDRational, IFDRational]:
    """
    Convert a datetime object to an ifd rational (hours, minutes, seconds) triple.

    :param value: datetime object
    :return: IFDRational triple ready to assign to gps_ifd.
    """
    return (
        IFDRational(value.hour, 1),
        IFDRational(value.minute, 1),
        IFDRational(value.second, 1),
    )
