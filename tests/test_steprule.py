"""Spread drops (rf-lxa.9, steprule.py, docs/step-rule.md): the second step rule on a tile's stored 1 m profiles, the
per-reach side table, the evaluation on mapped falls, the ML join and features, and the finish step."""

import json

import numpy as np
import pandas as pd
import pytest
from test_lidarpipe import _spread_creek

from river_finder import lidarpipe as P
from river_finder import lidarspec as S
from river_finder import ml, nz
from river_finder import steprule as SR

TID = "q10y10"


def _tile(root, with_fall=True):
    """A synthetic done tile: one link of two core reaches (300 m and 400 m, due east) with a 5.2 m fall spread over
    35 m at the top of the second reach, a third reach on another link, and an OSM waterfall at the fall."""
    import geopandas as gpd
    import pyarrow as pa
    import pyarrow.feather as pf
    import shapely

    x0, y0, _, _ = nz.Tile.parse(TID).core
    x, y = x0 + 1000.0, y0 + 1000.0
    lines = [shapely.LineString([(x, y), (x + 300, y)]), shapely.LineString([(x + 300, y), (x + 700, y)]),
             shapely.LineString([(x, y + 5000), (x + 200, y + 5000)])]
    gid = np.array([S.gid(10, 10, k) for k in (5, 6, 9)], np.int64)
    g = gpd.GeoDataFrame({"gid": gid, "seg_id": [5, 6, 9], "link": [1, 1, 2], "down_seg": [6, -1, -1],
                          "length_m": [300.0, 400.0, 200.0], "area_tile_km2": [3.0, 3.5, 1.0]},
                         geometry=lines, crs="EPSG:2193")
    td = root / "tiles" / TID
    td.mkdir(parents=True)
    g.to_file(td / "segments_core.gpkg", layer="segments", driver="GPKG")
    z = _spread_creek(n_up=300, over=35, n_dn=365) if with_fall else 100.0 - 0.004 * np.arange(700)
    z3 = 50.0 - 0.01 * np.arange(200)
    reach = np.repeat(gid, [300, 400, 200])
    enc = P.encode_profiles(reach, np.r_[z, z3].astype(np.float32), np.zeros(900, np.uint8))
    pf.write_feather(pa.table({"gid": enc["gid"], "n": enc["n"], "z0_cm": enc["z0_cm"],
                               "dz": pa.array(enc["dz"], type=pa.list_(pa.int16())),
                               "w4": pa.array(enc["w4"], type=pa.list_(pa.uint8()))}), td / "profiles.arrow")
    w = gpd.GeoDataFrame({"kind": ["waterfall", "waterfall", "rapids"], "name": ["Test Falls", "Far Falls", ""],
                          "height_m": [7.0, 20.0, np.nan], "grade": ["", "", ""], "linz": [False] * 3,
                          "osm": ["n1", "n2", "n3"], "photo": ["{}"] * 3},
                         geometry=gpd.points_from_xy([x + 318, x + 300, x + 100], [y + 3, y + 900, y + 5000]),
                         crs="EPSG:2193")
    w.to_file(root / "waterfalls.gpkg", layer="waterfalls", driver="GPKG")
    return gid


def test_tile_pass_chains_the_stored_profiles_and_places_the_drops(tmp_path):
    gid = _tile(tmp_path)
    g, dec, n, chain = SR.load_tile(tmp_path / "tiles" / TID)
    assert g["gid"].tolist() == gid.tolist() and chain.tolist() == [0, 0, 1]     # reaches 5 -> 6 are one chain
    r = SR.tile_pass(tmp_path / "tiles" / TID)
    D = r["drops"]
    assert (D["rule"] == -1).sum() == 0                                           # the step rule finds nothing
    sp = D[D["rule"] == 0]
    assert len(sp) == 1
    d = sp.iloc[0]
    assert d["gid"] == gid[1] and d["kind"] == P.STEP_BED and d["new"] and d["h"] == pytest.approx(5.2, abs=0.35)
    assert 0 <= d["s_top"] <= 5                                                   # from the top of the 2nd reach
    x0, y0, _, _ = nz.Tile.parse(TID).core
    assert d["xm"] == pytest.approx(x0 + 1000 + 300 + 17, abs=6) and d["ym"] == pytest.approx(y0 + 1000, abs=0.01)
    assert r["km"] == pytest.approx(0.9)


def test_station_xy_follows_the_smoothed_distance():
    import shapely

    line = shapely.LineString([(0, 0), (100, 0), (100, 100)])                     # a bend: the smoothed path cuts it
    xy = SR.station_xy(line, 190.0, [0.0, 95.0, 190.0])
    assert np.allclose(xy[0], [0, 0]) and np.allclose(xy[2], [100, 100])
    assert abs(xy[1, 0] - 100) < 10 and abs(xy[1, 1]) < 10                        # the middle station near the bend


def test_build_writes_the_side_table_the_drops_and_the_evaluation(tmp_path):
    gid = _tile(tmp_path)
    s = SR.build(tmp_path, workers=1, log=lambda m: None)
    side = pd.read_parquet(tmp_path / SR.SIDE_TABLE)
    assert list(side.columns) == ["gid", *SR.SIDE_COLS] and sorted(side["gid"]) == sorted(gid)
    b = side.set_index("gid").loc[gid[1]]
    assert b["spread_n"] == 1 and b["falls3_n"] == 1 and b["spread_max_m"] == pytest.approx(5.2, abs=0.35)
    assert side.set_index("gid").loc[gid[0], "spread_n"] == 0
    import pyarrow.feather as pf

    t = pf.read_table(tmp_path / SR.SPREAD_FILE).to_pandas()
    assert list(t.columns) == [c[0] for c in SR.SPREAD_STORE["columns"]] and len(t) == 1 and t["new"].all()
    w = s["points"]["waterfall"]
    assert w["points"] == 2 and w["on_reach"] == 1                               # the far fall is off the network
    assert w["-1"]["hit"] == 0 and w["0"]["hit"] == 1 and w["0_union"]["hit"] == 1
    assert s["rules"]["0"]["bed"] == 1 and s["with_spread"] == 1
    summ = json.loads((tmp_path / SR.ANALYSIS / "summary.json").read_text())
    assert summ["settings"] == {k: list(v) if isinstance(v, tuple) else v for k, v in P.SPREAD.items()}


def test_join_and_ml_features(tmp_path):
    from river_finder import national

    gid = _tile(tmp_path)
    SR.build(tmp_path, workers=1, log=lambda m: None)
    t = pd.DataFrame({"gid": np.r_[gid[::-1], 99], "spread_n": [7, 7, 7, 7]})
    j = SR.join(t, tmp_path / SR.SIDE_TABLE, log=lambda m: None)
    assert j["spread_n"].tolist() == [0, 1, 0, 0] and j["falls3_max_m"].iloc[3] == 0.0   # not in it: 0
    spec = ml.Spec("v7ish", "gbm", "", ["maf", *ml.STEPS1M], ["rf_lith"])
    assert ml.uses_spread(spec.features) and not ml.uses_spread(ml.spec_by_id("gbm_xsec_geo2").features)
    assert not ml.available(t.drop(columns="spread_n"), spec)
    assert not ml.available(t, ml.Spec("old", "gbm", "", ["steps1m"]))                  # no steps_n: the 8 m scan
    assert ml.available(t.assign(steps_n=1, step_max_m=2.0), ml.Spec("old", "gbm", "", ["steps1m"]))
    from river_finder import mlpage

    assert set(ml.STEPS1M + ml.STEPS1M_OLD) <= set(mlpage.SHOW)
    with national.using_root(tmp_path):
        assert ml.join_spread(t.drop(columns="gid")) is None
        f = ml.enrich(t.drop(columns="spread_n").assign(**{c: 0 for c in ml.GEO_COLS}, confinement_ratio=1.0,
                                                         style="x"), steps=True)
        assert f["spread_n"].tolist() == [0, 1, 0, 0]
        assert ml.sync_spread(f) is f
    X = ml.matrix(f, ml.STEPS1M)
    assert X.shape == (4, 4) and X[1, 0] == pytest.approx(np.log1p(1)) and X[1, 1] == pytest.approx(5.2, abs=0.35)
    assert all(ml.EXTRA[k][2] == "steps1m" and ml.describe(k) != k for k in ml.STEPS1M + ml.STEPS1M_OLD)


def test_spec_fields_finish_step_and_experiment_recipes():
    from river_finder import nz1mfinish as F

    assert all(S.BY_NAME[c].stage == "store" and S.BY_NAME[c].group == "steps" for c in SR.SIDE_COLS)
    assert "falls1m.parquet" in " ".join(f["name"] for f in S.NATIONAL_FILES)
    names = [s.name for s in F.STEPS]
    assert names.index("spread") < names.index("ml") and "spread" in F.BY_NAME["ml"].needs
    assert {"ml", "cv"} <= F._dependents("spread")
    v6, tidy, v7, diag = SR.specs()
    assert v6 is ml.spec_by_id("gbm_xsec_geo2") and v6.features == ml.rf_geology(ml.BASE + ml.TERRAIN + ml.XSEC)
    assert not set(SR.TIDY_DROP) & set(tidy.features) and set(tidy.features) | set(SR.TIDY_DROP) == set(v6.features)
    assert v7.id == SR.V7_RECIPE and v7.features == tidy.features + ml.STEPS1M and v7.categorical == ["rf_lith"]
    assert diag.features[:len(v7.features)] == v7.features and set(ml.STEPS1M_OLD) <= set(diag.features)


def test_decide_needs_every_headline_metric_and_most_repeats_and_regions():
    def spec(v, rep, loro):
        return {"heldout": {k: {"first": v} for k in SR.HEADLINE},
                "cv": {k: {"mean": v} for k in SR.HEADLINE.values()},
                "cv_vs_v6": {"auc_style": {"better": rep, "repeats": 5}},
                "loro": [{"region": f"r{i}", "auc_style": x} for i, x in enumerate(loro)]}

    base = spec(0.9, 0, [0.9] * 4)
    res = {"specs": {"gbm_xsec_geo2": base, SR.V7_RECIPE: spec(0.91, 4, [0.91, 0.91, 0.91, 0.89])}}
    assert SR.decide(res)["adopt"] and SR.decide(res)["loro_better"] == "3/4"
    res["specs"][SR.V7_RECIPE]["heldout"]["recall_top10"]["first"] = 0.9                 # a tie is not a win
    assert not SR.decide(res)["adopt"]
    res["specs"][SR.V7_RECIPE] = spec(0.91, 2, [0.91] * 4)                                 # 2 of 5 repeats
    assert not SR.decide(res)["adopt"]
    res["specs"][SR.V7_RECIPE] = spec(0.91, 5, [0.91, 0.91, 0.89, 0.89])                   # half the regions
    assert not SR.decide(res)["adopt"]
