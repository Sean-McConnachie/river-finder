import geopandas as gpd
import numpy as np
from shapely.geometry import LineString, Point

from river_finder import external as X


def _lines():
    # two parallel east-flowing reaches 1 km apart
    return gpd.GeoSeries([LineString([(0, 0), (1000, 0)]), LineString([(0, 1000), (1000, 1000)])], crs=2193)


def test_reach_access_nearest_per_class():
    acc = gpd.GeoDataFrame({"cls": ["road", "track", "foot"]},
                           geometry=[LineString([(0, -300), (1000, -300)]),      # 300 m south of reach 0
                                     LineString([(500, 1200), (600, 1200)]),     # 200 m north of reach 1
                                     LineString([(500, 0), (500, 50)])], crs=2193)  # touches reach 0
    d = X.reach_access(_lines(), acc)
    assert np.allclose(d["d_road_m"], [300, 1300])
    assert np.allclose(d["d_track_m"], [1200, 200])
    assert np.allclose(d["d_foot_m"], [0, 950])


def test_reach_access_caps_far_lines():
    acc = gpd.GeoDataFrame({"cls": ["road", "track", "foot"]},
                           geometry=[LineString([(0, 50_000), (1, 50_000)])] * 3, crs=2193)
    d = X.reach_access(_lines(), acc)
    assert (d["d_road_m"] == X.MAX_DIST).all()


def test_reach_falls_snaps_and_keeps_nearby_only():
    falls = gpd.GeoDataFrame(
        {"kind": ["waterfall", "waterfall", "waterfall", "rapids", "waterfall"],
         "name": ["A", "B", "C", "R", "Far"], "height_m": [12.0, np.nan, 30.0, np.nan, 5.0]},
        geometry=[Point(200, 40), Point(800, -60), Point(500, 1500), Point(300, 990), Point(9000, 9000)], crs=2193)
    per, wf = X.reach_falls(_lines(), falls)
    assert list(per["falls_n"]) == [2, 0]          # C is 500 m away: on the map but not on a reach
    assert list(per["falls_max_h_m"]) == [12.0, 0.0]
    assert list(wf["name"]) == ["A", "B", "C", "R"]  # "Far" is outside the region
    assert list(wf["reach"]) == [0, 0, -1, -1]       # rapids are never snapped


def _rule(access, between=None, **when):
    """One Overture access rule, with the null fields Overture writes for unset scopes."""
    w = {k: None for k in ("during", "heading", "using", "recognized", "mode", "vehicle")} | when
    return {"access_type": access, "when": w, "between": between}


DENY, ALLOW = "denied", "allowed"
HEIGHT = [{"dimension": "height", "comparison": "greater_than", "value": 4.3, "unit": "m"}]
ACCESS_CASES = [  # (rules, motor_access, class on a minor road, class on a main road)
    (None, "open", "road", "road"),
    ([], "open", "road", "road"),
    ([_rule(DENY)], "closed", "track", "track"),                                   # access=no
    ([_rule(DENY, mode=["motor_vehicle"])], "closed", "track", "track"),           # motor_vehicle=no
    ([_rule(DENY, mode=["car"])], "closed", "track", "track"),                     # motorcar=no
    ([_rule(DENY), _rule(ALLOW, mode=["foot"])], "closed", "track", "track"),      # access=no + foot=yes
    ([_rule(DENY), _rule(ALLOW, mode=["motor_vehicle"])], "open", "road", "road"),  # access=no + motor_vehicle=yes
    ([_rule(DENY), _rule("designated", mode=["foot", "bicycle", "motor_vehicle"])], "open", "road", "road"),
    ([_rule(ALLOW, recognized=["as_private"])], "restricted", "restricted", "restricted"),   # access=private
    ([_rule(DENY), _rule(ALLOW, recognized=["as_private"])], "restricted", "restricted", "restricted"),
    ([_rule(ALLOW, recognized=["as_permitted"])], "restricted", "restricted", "restricted"),  # access=permit
    ([_rule(ALLOW, using=["at_destination"])], "restricted", "restricted", "restricted"),     # access=destination
    ([_rule(DENY, mode=["motor_vehicle"]), _rule(ALLOW, using=["at_destination"])],          # Overture docs example
     "restricted", "restricted", "restricted"),
    ([_rule(ALLOW, mode=["vehicle"], using=["as_customer"], during="09:00-17:00")],          # customers, office hours
     "restricted", "restricted", "restricted"),
    ([_rule(DENY), _rule(ALLOW, using=["to_deliver"])], "restricted", "restricted", "restricted"),
    ([_rule(ALLOW, using=["for_forestry"])], "restricted", "restricted", "restricted"),
    ([_rule(ALLOW), _rule(ALLOW, mode=["motor_vehicle"], using=["at_destination"])],         # motor_vehicle=destination
     "restricted", "restricted", "restricted"),
    ([_rule(ALLOW, recognized=["as_private"]), _rule(ALLOW, mode=["motor_vehicle"])],   # private, motor_vehicle=yes
     "open", "road", "road"),
    ([_rule(ALLOW, mode=["vehicle"]), _rule(ALLOW, recognized=["as_private"])],              # vehicle=yes beats access
     "open", "road", "road"),
    ([_rule(ALLOW, recognized=["as_private"]), _rule(DENY, mode=["motor_vehicle"])],         # private, motor_vehicle=no
     "closed", "track", "track"),
    ([_rule(DENY, heading="backward")], "open", "road", "road"),                   # one-way road
    ([_rule(DENY, during="22:00-05:00", mode=["motor_vehicle"])], "open", "road", "road"),  # closed at night
    ([_rule(DENY, during="Jul-Oct", mode=["vehicle"])], "open", "road", "road"),   # seasonal closure
    ([_rule(DENY), _rule(ALLOW, during="Mo-Fr 15:30-19:00")], "open", "road", "road"),  # gate open at set times
    ([_rule(DENY, vehicle=HEIGHT)], "open", "road", "road"),                       # height limit (bridge, tunnel)
    ([_rule(DENY, mode=["hgv"])], "open", "road", "road"),                         # trucks banned
    ([_rule(DENY, mode=["motorcycle"])], "open", "road", "road"),
    ([_rule(DENY, mode=["foot", "bicycle"])], "open", "road", "road"),             # motorway: no walking or cycling
    ([_rule(DENY, using=["as_customer"])], "open", "road", "road"),                # a denial for a group only
    ([_rule(DENY), _rule("designated", mode=["bus"])], "no_public", "track", "road"),     # busway
    ([_rule(DENY), _rule("designated", mode=["hgv", "hov"])], "no_public", "track", "road"),
    ([_rule(DENY, between=[0.9, 1.0])], "open", "road", "road"),                   # gate near one end
    ([_rule(DENY, between=[0.2, 1.0])], "closed", "track", "track"),               # most of the segment
    ([_rule(ALLOW, between=[0.0, 0.3], recognized=["as_private"])], "open", "road", "road"),
    ([_rule(ALLOW, mode=["bicycle"]), _rule("designated", mode=["foot"])], "open", "road", "road"),
]


def test_motor_access_rules():
    for rules, access, minor, main in ACCESS_CASES:
        assert X.motor_access(rules) == access, rules
        assert X.access_class("residential", rules) == minor, rules
        assert X.access_class("primary", rules) == main, rules


def test_clean_rules_drop_nulls():
    assert X._clean([_rule(DENY)]) == [{"access_type": "denied"}]
    assert X._clean([_rule(ALLOW, between=[0.1, 0.5], mode=["foot"])]) == [
        {"access_type": "allowed", "between": [0.1, 0.5], "when": {"mode": ["foot"]}}]


def test_access_frame_classes_and_rules():
    import json

    import pyarrow as pa
    import shapely

    line = shapely.to_wkb(LineString([(175.0, -39.0), (175.01, -39.0)]))
    rows = [("road", "service", [_rule(ALLOW, recognized=["as_private"])]),
            ("road", "primary", [_rule(DENY, vehicle=HEIGHT)]),
            ("road", "trunk", [_rule(DENY), _rule("designated", mode=["bus"])]),
            ("road", "unclassified", [_rule(DENY)]),
            ("road", "residential", None),
            ("road", "track", [_rule(ALLOW)]),
            ("road", "footway", None),
            ("rail", "rail", None)]
    t = pa.table({"subtype": [r[0] for r in rows], "class": [r[1] for r in rows],
                  "names": [{"primary": "A"}] + [None] * (len(rows) - 1),
                  "access_restrictions": [r[2] for r in rows],
                  "sources": [[{"dataset": "OpenStreetMap", "record_id": "w1@2"}]] + [None] * (len(rows) - 1),
                  "geometry": [line] * len(rows)})
    g = X.access_frame(t)
    assert list(g["cls"]) == ["restricted", "road", "road", "track", "road", "track", "foot"]
    assert list(g["osm"])[:2] == ["w1", ""] and g["name"].iloc[0] == "A"
    assert json.loads(g["rules"].iloc[0]) == [{"access_type": "allowed", "when": {"recognized": ["as_private"]}}]
    assert g["rules"].iloc[4] == ""


def test_restricted_roads_count_with_tracks():
    acc = gpd.GeoDataFrame({"cls": ["road", "restricted", "foot"]},
                           geometry=[LineString([(0, -3000), (1000, -3000)]),   # public road 3 km south of reach 0
                                     LineString([(0, -100), (1000, -100)]),     # private road 100 m south
                                     LineString([(0, 5000), (1, 5000)])], crs=2193)
    d = X.reach_access(_lines(), acc)
    assert np.allclose(d["d_road_m"], [3000, 4000])
    assert np.allclose(d["d_track_m"], [100, 1100])


def test_heights():
    assert X._height("22.0") == 22.0 and X._height("~5 m") == 5.0 and np.isnan(X._height("tall"))
