import datetime
from dataclasses import dataclass
from functools import cached_property
from typing import Tuple, Literal, Dict, Any

import dateutil
from PIL import ExifTags
from PIL.TiffImagePlugin import IFDRational

"""
The nvtk_mp42gpx code is great, however as a result of it being developed around the time we were migrating from
python 2 to python 3, it had to do a lot of compatibility hacks and used things like dicts where we'd normally use
dataclasses today. So, instead of rewriting all the old well-tested code, we use a small compatibility layer-esque
approach. 
"""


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


@dataclass(frozen=True)
class GPSAxis:
    _raw: str  # eventually we will compute the other two properties from this
    hemisphere: Literal['N', 'S', 'E', 'W']
    value: float

    @classmethod
    def from_gps_dict(cls, loc_attr: Dict):
        return cls(
            loc_attr['Raw'],
            loc_attr['Hemi'],
            loc_attr['Float']
        )

    def __float__(self):
        return float(self.value)


@dataclass(frozen=True)
class GPSSnapshot:
    """
    Dataclass to replace:

    gps = {
        'Epoch': None,
        'DT': {
            'Year': None,
            'Month': None,
            'Day': None,
            'Hour': None,
            'Minute': None,
            'Second': None,
            'DT': None
        },
        'Loc': {
            'Lat': {
                'Raw': None,
                'Hemi': None,
                'Float': None,
            },
            'Lon': {
                'Raw': None,
                'Hemi': None,
                'Float': None,
            },
            'Speed': None,
            'Bearing': None,
        },
    }

    Only some of the fields end up being used though, so we will be selective.
    """
    datetime: datetime.datetime
    latitude: GPSAxis
    longitude: GPSAxis
    speed_kts: float  # m/s (1 knot = 0.514444 m/s)
    bearing: int

    @classmethod
    def from_gps_dict(cls, gps: Dict):
        return cls(
            dateutil.parser.parse(gps['DT']['DT']),
            GPSAxis.from_gps_dict(gps['Loc']['Lat']),
            GPSAxis.from_gps_dict(gps['Loc']['Lon']),
            gps['Loc']['Speed'],
            gps['Loc']['Bearing'],
        )

    @cached_property
    def as_exif_gps_ifd(self) -> Dict[int, Any]:
        ifd = {}
        # https://www.chiark.greenend.org.uk/doc/libimage-exiftool-perl/html/TagNames/GPS.html
        ifd[ExifTags.GPS.GPSLatitudeRef] = self.latitude.hemisphere
        ifd[ExifTags.GPS.GPSLatitude] = decimal_to_ifd_dms(float(self.latitude))

        ifd[ExifTags.GPS.GPSLongitudeRef] = self.longitude.hemisphere
        ifd[ExifTags.GPS.GPSLongitude] = decimal_to_ifd_dms(float(self.longitude))

        ifd[ExifTags.GPS.GPSTimeStamp] = datetime_to_ifd_timestamp(self.datetime)
        ifd[ExifTags.GPS.GPSDateStamp] = self.datetime.strftime("%Y:%m:%d")

        # TODO: verify if null check is needed for speed, i put one here previously but not sure why. would rather it breaks.
        ifd[ExifTags.GPS.GPSSpeedRef] = 'N'  # for knots
        ifd[ExifTags.GPS.GPSSpeed] = IFDRational(
            self.speed_kts / float(0.514444))  # we lose precision here! undoing fix_speed().

        bearing = self.bearing

        # TODO: verify if null check is needed for bearing, i put one here previously but not sure why. would rather it breaks.
        ifd[ExifTags.GPS.GPSImgDirectionRef] = 'T'  # true north (this is an assumption)
        ifd[ExifTags.GPS.GPSImgDirection] = IFDRational(bearing)

        return ifd
