from PIL.TiffImagePlugin import IFDRational


def decimal_to_dms(value: float):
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
