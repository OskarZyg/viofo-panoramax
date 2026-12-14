import datetime
from dataclasses import dataclass
from typing import Literal, Dict

import dateutil

"""
The nvtk_mp42gpx code is great, however as a result of it being developed around the time we were migrating from
python 2 to python 3, it had to do a lot of compatibility hacks and used things like dicts where we'd normally use
dataclasses today. So, instead of rewriting all the old well-tested code, we use a small compatibility layer-esque
approach. 
"""

@dataclass(frozen=True)
class GPSAxis:
    _raw: str # eventually we will compute the other two properties from this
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
    speed_kts: float # m/s (1 knot = 0.514444 m/s)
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
