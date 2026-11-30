"""The rf_lith class set, the GNS per-unit lookup and the geology features (bed, wall, catchment shares) on synthetic
data (rf-hyg.14)."""

import json

import numpy as np
import pandas as pd
import pytest

from river_finder import geology as G
from river_finder import ml

# the 61 rock groups of the GNS 1:250k map (4th ed., 2023)
GNS_GROUPS = [
    "agglomerate", "alternating sandstone/mudstone", "alternating sandstone/siltstone", "amphibolite", "andesite",
    "argillite", "basalt", "breccia", "cataclasite", "chert", "conglomerate", "dacite", "diorite", "dolerite", "fill",
    "gabbro", "gabbronorite", "gneiss", "granite", "granodiorite", "gravel", "greenschist", "greywacke",
    "hornblendite", "hornfels", "ignimbrite", "limestone", "loess", "marble", "melange", "metaplutonic",
    "metasediment", "metavolcanic", "migmatite", "monzodiorite", "monzonite", "mud", "mudstone", "mylonite",
    "orthogneiss", "paragneiss", "peat", "peridotite", "pyroxenite", "quartzite", "rhyolite", "sand", "sandstone",
    "schist", "scoria", "semischist", "serpentinite", "shale", "silt", "siltstone", "syenite", "till", "tonalite",
    "trachyte", "tuff", "unknown"]


def _unit(rockgroup, simplename="Paleogene sedimentary rocks", rockclass="clastic sediment", lithology="",
          mainrock="", age=30.0):
    return {"rockgroup": rockgroup, "rockclass": rockclass, "simplename": simplename, "lithology": lithology,
            "mainrock": mainrock or rockgroup, "age_min_ma": age}


def _classify(*units):
    return G.classify(pd.DataFrame(list(units)))


def test_class_table_and_lookup_load():
    c = G.load_classes()
    assert len(c) == 15 and G.NONE in c.index
    assert set(c["glim_l1"]) <= set(G.GLIM_L1)
    assert c["strength"].between(0, 5).all() and set(c["consolidated"]) <= {0, 1}
    assert (c.loc[[k for k in c.index if k.startswith("U_")], "consolidated"] == 0).all()
    assert c.loc["C_carbonate", "karst"] == 1 and c.loc["E_evaporite", "karst"] == 1
    lk = G.load_lookup()
    assert lk.match[0] == "rockgroup" and set(lk.match) == set(G.GNS_FIELDS)
    assert set(lk.rules["rf_lith"]) <= set(c.index)


def test_every_gns_rock_group_has_a_rule():
    """Each of the 61 groups, as rock (not under a deposit name), meets a rule that names it, never the catch-all."""
    lk = G.load_lookup()
    out = G.classify(pd.DataFrame([_unit(g) for g in GNS_GROUPS]), lk)
    assert not (out["rule"] == "no_rule").any() and (out["rule"] != "").all()
    named = {g: lk.rules.loc[lk.rules["rule"] == r, "rockgroup"].iloc[0]
             for g, r in zip(GNS_GROUPS, out["rule"], strict=True)}
    assert all(p != ".*" for p in named.values()), named
    assert out.loc[GNS_GROUPS.index("unknown"), "rf_lith"] == G.NONE
    assert out["strength"].between(0, 5).all()


def test_nz_lookup_fixes_the_known_misclassifications():
    out = _classify(
        _unit("sandstone", "Holocene windblown deposits", mainrock="sand", age=0.0),          # 0 dune sand
        _unit("mudstone", "Holocene river deposits", mainrock="mud", age=0.0),                # 1 river mud
        _unit("breccia", "Holocene hill slope deposits", age=0.0),                            # 2 landslide debris
        _unit("conglomerate", "Holocene river deposits", mainrock="gravel", age=0.0),         # 3 river gravel
        _unit("sandstone", "Basement (Eastern Province) sedimentary rocks", age=150.0),       # 4 greywacke facies
        _unit("sandstone", "Neogene sedimentary rocks", age=10.0),                            # 5 Neogene sandstone
        _unit("sandstone", "Paleogene sedimentary rocks", age=40.0),                          # 6
        _unit("mudstone", "Neogene sedimentary rocks", age=5.0),                              # 7 papa
        _unit("semischist", "Basement (Eastern Province) metamorphic rocks", "schist", age=200.0),   # 8
        _unit("granodiorite", "Basement (Median Batholith) igneous rocks", "felsic intrusive", age=130.0),   # 9
        _unit("ignimbrite", "Neogene igneous rocks", "felsic extrusive", "pyroclastic rock", age=2.0),       # 10
        _unit("ignimbrite", "Middle Pleistocene igneous rocks", "felsic extrusive",
              "pyroclastic material, ash and lapilli", age=0.3),                              # 11 non-welded
        _unit("limestone", "Paleogene sedimentary rocks", "chemical sediment", age=30.0),     # 12
        _unit("quartzite", "Neogene sedimentary rocks", "chemical sediment", age=11.0),       # 13 silcrete
        _unit("gravel", "Neogene sedimentary rocks", age=3.0),                                # 14
        _unit("till", "Late Pleistocene glacier deposits", age=0.014),                        # 15
        _unit("melange", "Allochthonous rocks", "tectonic", age=20.0),                        # 16
        _unit("schist", "Basement (Eastern Province) metamorphic rocks", "schist", age=200.0),          # 17
        _unit("ignimbrite", "Early Pleistocene - Middle Pleistocene river and igneous deposits", "felsic extrusive",
              "pyroclastic material, sand, gravel, tephra", age=0.4),                         # 18
    )
    r = out.to_dict("records")
    for i in (0, 1, 2, 3, 15):
        assert r[i]["consolidated"] == 0 and r[i]["rf_lith"].startswith("U_") and r[i]["strength"] == 1
    assert r[2]["rf_lith"] == "U_other" and r[3]["rf_lith"] == "U_alluvial" and r[15]["rf_lith"] == "U_glacial"
    assert (r[4]["rf_lith"], r[4]["strength"]) == ("S_strong", 4)
    assert (r[5]["rf_lith"], r[5]["strength"]) == ("S_weak", 2)
    assert (r[6]["rf_lith"], r[6]["strength"]) == ("S_strong", 3)
    assert (r[7]["rf_lith"], r[7]["strength"]) == ("S_weak", 2)
    assert (r[8]["rf_lith"], r[8]["strength"]) == ("M_foliated", 4)
    assert (r[9]["rf_lith"], r[9]["strength"], r[9]["glim_l1"]) == ("I_plutonic", 5, "pa")
    assert (r[10]["rf_lith"], r[10]["strength"]) == ("V_felsic", 4)
    assert (r[11]["rf_lith"], r[11]["strength"]) == ("P_pyroclastic", 2)
    assert (r[12]["rf_lith"], r[12]["karst"], r[12]["glim_l1"]) == ("C_carbonate", 1, "sc")
    assert (r[13]["rf_lith"], r[13]["strength"]) == ("S_strong", 5)
    assert (r[14]["rf_lith"], r[14]["consolidated"], r[14]["strength"]) == ("S_weak", 1, 1)
    assert (r[16]["rf_lith"], r[16]["strength"]) == ("T_tectonic", 2)
    assert (r[17]["rf_lith"], r[17]["strength"]) == ("M_foliated", 4)
    assert (r[18]["rf_lith"], r[18]["consolidated"]) == ("P_pyroclastic", 1)
    assert (out["karst"] == 1).sum() == 1


def _write(tmp_path, rows, header="rule,group,kind,age_ge,age_lt,rf_lith,strength,consolidated,karst,glim_l1,note"):
    p = tmp_path / "t.csv"
    p.write_text("# a test table\n" + header + "\n" + "\n".join(rows) + "\n")
    return p


def test_decision_table_semantics(tmp_path):
    p = _write(tmp_path, [
        "young,sand|silt,,,2.58,S_weak,1,,,,",         # first match wins; whole-value match on the first column
        "sand,sand,,,,S_strong,,,,,",                  # empty outputs: the class default (S_strong 3)
        "lime,.*,carb,,,C_carbonate,,,,,",             # other columns are searched
        "last,.*,,,,X_none,,,,,"])
    lk = G.load_lookup(p)
    assert lk.match == ("group", "kind")
    out = G.classify(pd.DataFrame({"group": ["Sand", "sand", "sandy", "x", "silt", None],
                                   "kind": ["", "", "", "a carbonate", "", ""],
                                   "age_min_ma": [1.0, 5.0, 1.0, 1.0, np.nan, 1.0]}), lk)
    assert out["rule"].tolist() == ["young", "sand", "last", "lime", "last", "last"]
    assert out["strength"].tolist() == [1, 3, 0, 3, 0, 0]
    assert out["karst"].tolist() == [0, 0, 0, 1, 0, 0] and out["consolidated"].tolist() == [1, 1, 0, 1, 0, 0]
    assert out.loc[3, "glim_l1"] == "sc"
    # no rule at all: X_none and an empty rule id
    lk2 = G.load_lookup(_write(tmp_path, ["only,sand,,,,S_weak,,,,,"]))
    out2 = G.classify(pd.DataFrame({"group": ["clay"], "kind": [""]}), lk2)
    assert out2.loc[0, "rf_lith"] == G.NONE and out2.loc[0, "rule"] == ""


@pytest.mark.parametrize("row,msg", [
    ("a,sand,,,,S_middle,,,,,", "unknown class"),
    ("a,sand,,,,S_weak,7,,,,", "strength"),
    ("a,sand,,,,S_weak,,2,,,", "consolidated"),
    ("a,sand,,,,S_weak,,,,zz,", "GLiM"),
    ("a,sand,,old,,S_weak,,,,,", "not a number"),
    ("a,sa(nd,,,,S_weak,,,,,", "missing"),
])
def test_bad_tables_are_refused(tmp_path, row, msg):
    with pytest.raises(ValueError, match=msg):
        G.load_lookup(_write(tmp_path, [row]))


def _units():
    """Three units on a line: rock (strength 5) x 0-1000, river gravel 1000-2000, weak rock 2000-3000; a hole of
    gravel in the strong rock at 400-600; outside y 0-1000 there is no map."""
    import geopandas as gpd
    from shapely.geometry import Polygon, box

    rock = Polygon([(0, 0), (1000, 0), (1000, 1000), (0, 1000)], [[(400, 400), (600, 400), (600, 600), (400, 600)]])
    g = gpd.GeoDataFrame({"rf_lith": ["I_plutonic", "U_alluvial", "S_weak", "U_alluvial"],
                          "strength": np.array([5, 1, 2, 1], np.int8), "consolidated": np.array([1, 0, 1, 0], np.int8),
                          "karst": np.array([0, 0, 0, 0], np.int8), "hard_rock": np.array([1, 0, 0, 0], np.int8)},
                         geometry=[rock, box(1000, 0, 2000, 1000), box(2000, 0, 3000, 1000), box(400, 400, 600, 600)],
                         crs="EPSG:2193")
    return g


def test_bed_and_wall_on_synthetic_units():
    u = _units()
    t = pd.DataFrame({"x": [100.0, 1100.0, 1900.0, 1500.0, 500.0, 5000.0, 2500.0],
                      "y": [500.0, 500.0, 500.0, 500.0, 500.0, 500.0, 500.0]})
    rc = G.reach_columns(t, u, cap_m=450.0)
    assert rc["rf_lith"].tolist() == ["I_plutonic", "U_alluvial", "U_alluvial", "U_alluvial", "U_alluvial", G.NONE,
                                      "S_weak"]
    assert rc["bed_consolidated"].tolist() == [1, 0, 0, 0, 0, 0, 1]
    assert np.allclose(rc["wall_dist_m"], [0, 100, 100, 450, 100, 450, 0])
    assert rc["wall_strength"].tolist() == [5, 5, 2, 0, 5, 0, 2]    # on rock: the bed's own
    assert rc["wall_rf_lith"].tolist() == ["I_plutonic", "I_plutonic", "S_weak", G.NONE, "I_plutonic", G.NONE,
                                           "S_weak"]
    assert rc["bed_hard_old"].tolist() == [1, 0, 0, 0, 0, 0, 0]


def test_bed_carries_the_cgi_lithology_when_the_units_have_it():
    u = _units()
    u["cgi_lith"] = [G.CGI_PREFIX + t for t in ("granite", "clastic_sediment", "clastic_mudstone", "clastic_sediment")]
    rc = G.reach_columns(pd.DataFrame({"x": [100.0, 1500.0, 5000.0], "y": [500.0] * 3}), u, cap_m=450.0)
    assert [G.cgi_term(v) for v in rc["cgi_lith"]] == ["granite", "clastic_sediment", ""]   # "" off the map
    assert "cgi_lith" not in G.reach_columns(pd.DataFrame({"x": [100.0], "y": [500.0]}), _units())
    assert G.cgi_term(None) == "" and G.cgi_term("rock") == "rock"


def test_fetch_cgi_adds_replith_uri_to_the_layer_in_place(tmp_path):
    """``geology cgi``: the GNS replith_uri of every unit (object id order) is written into geology.gpkg as a new field
    and read by nz_units as cgi_lith; a layer that does not match the service is refused."""
    import geopandas as gpd
    import pyogrio
    from shapely.geometry import box

    g = gpd.GeoDataFrame({"mapsymbol": ["Q1a", "eK", "Kg"], "mapname": ["a", "b", "c"],
                          "simplename": ["Holocene river deposits", "Basement sedimentary rocks", "granite"],
                          "keygrpname": ["", "", ""],
                          "rockclass": ["clastic sediment", "clastic sediment", "plutonic"],
                          "rockgroup": ["gravel", "sandstone", "granite"],
                          "mainrock": ["gravel", "sandstone", "granite"],
                          "lithology": ["gravel, sand", "sandstone, mudstone", "granite"],
                          "absmin_ma": [0.0, 97.5, 100.0], "absmax_ma": [0.01, 140.0, 110.0], "hard_rock": [0, 0, 1]},
                         geometry=[box(0, 0, 1, 1), box(1, 0, 2, 1), box(2, 0, 3, 1)], crs="EPSG:2193")
    p = tmp_path / "geology.gpkg"
    g.to_file(p, layer="geology", driver="GPKG")
    assert (G.nz_units(p, geometry=False)["cgi_lith"] == "").all()             # not fetched yet: ""
    rows = [{"objectid": k + 1, "mapsymbol": m, "simplename": n, "lithology": li, "replith_uri": G.CGI_PREFIX + t}
            for k, (m, n, li, t) in enumerate(zip(g["mapsymbol"], g["simplename"], g["lithology"],
                                                   ["clastic_sediment", "rock", "granite"], strict=True))][::-1]
    terms = G.fetch_cgi(p, rows=rows, log=lambda m: None)
    assert terms == {"clastic_sediment": 1, "rock": 1, "granite": 1}
    u = G.nz_units(p)
    assert [G.cgi_term(v) for v in u["cgi_lith"]] == ["clastic_sediment", "rock", "granite"]
    assert len(u) == 3 and pyogrio.read_info(p)["features"] == 3 and u.total_bounds.tolist() == [0, 0, 3, 1]
    G.fetch_cgi(p, rows=rows, log=lambda m: None)                                 # again: updated, not added twice
    assert list(pyogrio.read_info(p)["fields"]).count(G.CGI_FIELD) == 1
    bad = [dict(r, lithology="basalt") if r["objectid"] == 2 else r for r in rows]
    with pytest.raises(ValueError, match="lithology"):
        G.fetch_cgi(p, rows=bad, log=lambda m: None)


def test_boundary_pieces_keep_polygon_distances():
    import shapely

    rng = np.random.default_rng(3)
    a = np.linspace(0, 2 * np.pi, 400, endpoint=False)
    ring = np.column_stack([1000 * np.cos(a) * (1 + 0.3 * np.sin(5 * a)), 1000 * np.sin(a)])
    poly = shapely.Polygon(ring, [ring[::-1] * 0.3])
    lines, owner = G.boundary_pieces([poly], k=7)
    assert len(lines) > 400 // 7 and (owner == 0).all()
    pts = shapely.points(rng.uniform(-2000, 2000, (500, 2)))
    outside = ~shapely.contains(poly, pts)
    d_poly = shapely.distance(pts[outside], poly)
    d_lines = shapely.distance(pts[outside][:, None], lines[None, :]).min(axis=1)
    assert np.allclose(d_poly, d_lines)


def test_local_counts_and_catchment_shares(tmp_path):
    import rasterio
    from rasterio.transform import from_origin

    u = _units()
    # a 10 m grid over x 0-3000, y 0-1000: gid 101 drains the strong rock, 102 the gravel, 103 the weak rock
    lc = np.full((100, 300), -1, np.int64)
    lc[:, :100], lc[:, 100:200], lc[:, 200:250] = 101, 102, 103
    d = tmp_path / "q00y00"
    d.mkdir()
    with rasterio.open(d / "local_catchment_core.tif", "w", driver="GTiff", width=300, height=100, count=1,
                       dtype="int64", nodata=-1, crs="EPSG:2193", transform=from_origin(0, 1000, 10, 10)) as r:
        r.write(lc, 1)
    c = G.local_counts(tmp_path, u, workers=1, log=lambda m: None)
    assert c.loc[101, "n"] == 10000 and c.loc[101, "n_s4"] == 10000 - 400       # the gravel hole is not strong
    assert c.loc[101, "n_hard"] == 10000 - 400 and c.loc[102, "n_s4"] == 0 and c.loc[102, "n_cons"] == 0
    assert c.loc[103, "n_cons"] == 5000 and c.loc[103, "n_s4"] == 0
    # network: 103 -> 102 -> 104 (outlet); 101 -> 104; 105 a zero-length reach merged into 104; 106 no cells
    t = pd.DataFrame({"gid": [101, 102, 103, 104, 106], "down": [3, 3, 1, -1, 3],
                      "local_km2": [1.0, 1.0, 0.5, 0.2, 0.01]})
    counts = pd.concat([c, pd.DataFrame({"n": [100], "n_s4": [100], "n_cons": [100], "n_karst": [0], "n_hard": [0]},
                                        index=pd.Index([105], name="gid"))])
    bed = pd.DataFrame({"bed_strength": [5, 1, 2, 1, 4], "bed_consolidated": [1, 0, 1, 0, 1],
                        "bed_karst": [0, 0, 0, 0, 0], "bed_hard_old": [1, 0, 0, 0, 1]})
    sh = G.catchment_shares(t, counts, bed, merged=[[105, 104], [999, -1]])
    s4 = sh["upstream_s4_frac"].to_numpy()
    assert np.isclose(s4[0], 0.96) and s4[1] == 0 and s4[2] == 0
    assert np.isclose(s4[4], 1.0)                        # no cells: its bed unit (strength 4)
    assert np.isclose(s4[3], (0.96 + 0.2 + 0.01) / 2.71)  # 104 takes 105's cells (all strong) and 106's bed
    assert np.isclose(sh["upstream_cons_frac"].to_numpy()[1], 0.5 / 1.5)
    assert sh["local_cells_10m"].tolist() == [10000, 10000, 5000, 100, 0]

    # the per-class counts (river details: the classes upstream) leave the flag counts as they were
    classes = list(G.load_classes().index)
    cc = G.local_counts(tmp_path, u, workers=1, log=lambda m: None, classes=classes)
    assert cc[c.columns].equals(c)
    assert cc.loc[101, "c_I_plutonic"] == 9600 and cc.loc[101, "c_U_alluvial"] == 400
    assert cc.loc[102, "c_U_alluvial"] == 10000 and cc.loc[103, "c_S_weak"] == 5000
    assert (cc[[f"c_{k}" for k in classes]].sum(axis=1) == cc["n"]).all()
    extra = pd.DataFrame({"n": [100], "n_s4": [100], "n_cons": [100], "n_karst": [0], "n_hard": [0],
                          **{f"c_{k}": [100 if k == "M_foliated" else 0] for k in classes}},
                         index=pd.Index([105], name="gid"))
    bed["rf_lith"] = ["I_plutonic", "U_alluvial", "S_weak", "U_alluvial", "C_carbonate"]
    up = G.upstream_classes(t, pd.concat([cc, extra]), bed, merged=[[105, 104]], classes=classes)
    assert list(up.columns) == list(G.UP_COLS)
    assert up.loc[0, ["up_lith_1", "up_lith_2", "up_lith_3"]].tolist() == ["I_plutonic", "U_alluvial", ""]
    assert np.allclose(up.loc[0, ["up_lith_1_frac", "up_lith_2_frac", "up_lith_3_frac"]].astype(float), [0.96, 0.04, 0])
    assert up.loc[1, "up_lith_1"] == "U_alluvial" and np.isclose(up.loc[1, "up_lith_1_frac"], 1 / 1.5)
    assert up.loc[1, "up_lith_2"] == "S_weak" and np.isclose(up.loc[1, "up_lith_2_frac"], 0.5 / 1.5)
    assert up.loc[4, "up_lith_1"] == "C_carbonate" and up.loc[4, "up_lith_1_frac"] == 1   # no cells: its bed class
    # the outlet: 101, 102 + 103, its own cells (105's, all schist) and 106's bed (limestone) over 2.71 km2
    assert up.loc[3, ["up_lith_1", "up_lith_2", "up_lith_3"]].tolist() == ["U_alluvial", "I_plutonic", "S_weak"]
    assert np.allclose(up.loc[3, ["up_lith_1_frac", "up_lith_2_frac", "up_lith_3_frac"]].astype(float),
                       np.array([1.04, 0.96, 0.5]) / 2.71, atol=1e-6)


def test_side_table_join_and_permanent_recipes(tmp_path, monkeypatch):
    side = pd.DataFrame({"gid": [1, 2], "rf_lith": ["S_weak", "M_foliated"], "bed_strength": [2, 4],
                         "bed_consolidated": [1, 1], "bed_karst": [0, 0], "wall_dist_m": [0.0, 0.0],
                         "wall_strength": [2, 4], "wall_rf_lith": ["S_weak", "M_foliated"],
                         "upstream_s4_frac": [0.1, 0.9], "upstream_karst_rf_frac": [0.0, 0.0],
                         "upstream_cons_frac": [1.0, 1.0]})
    side.to_parquet(tmp_path / G.SIDE_TABLE)
    t = pd.DataFrame({"gid": [2, 3, 1], "rf_lith": ["old", "old", "old"]})
    j = G.join(t, tmp_path / G.SIDE_TABLE, log=lambda m: None)
    assert j["rf_lith"].tolist() == ["M_foliated", G.NONE, "S_weak"] and j["upstream_s4_frac"].isna().sum() == 1
    a, b, c, *_ = G.specs()
    assert a is ml.spec_by_id("gbm_xsec") and b is ml.spec_by_id("gbm_xsec_geo2")      # (b) is in the zoo (card v6)
    assert not set(b.features + b.categorical) & {*G.OLD_NZ, "rockclass", "rockgroup"}
    assert set(G.NEW) <= set(b.features) and b.categorical == ["rf_lith"] and "rock_age" in b.features
    assert c.features[:len(a.features)] == a.features and set(G.NEW) <= set(c.features)
    assert all(ml.EXTRA[k][2] == "geology_rf" and ml.describe(k) != k for k in G.FEATURES_RF)
    assert {k for k, v in ml.EXTRA.items() if v[2] == "geology_rf"} == set(G.FEATURES_RF)
    assert set(G.CATEGORICAL_RF) <= set(ml.CATEGORICAL) and set(ml.RF_COLS) <= set(G.SIDE_COLS)
    X = ml.matrix(j.fillna(0), ["hard_up_s4", "bed_strength", "wall_dist_m"])
    assert X.shape == (3, 3) and X[0, 0] == 0.9
    assert list(ml._cats(pd.DataFrame({"area_km2": [3.0], "rockclass": ["schist"]})).columns) == ["rockclass"]
    cats = ml._cats(pd.DataFrame({"area_km2": [3.0, 3.0], "rockclass": ["schist"] * 2,
                                  "rf_lith": ["S_weak", "X_none"]}))
    assert list(cats.columns) == ["rockclass", "rf_lith"]
    assert list(cats["rf_lith"].cat.categories) == ["S_weak", "X_none"]


def test_geology_recipe_trains_a_card_with_its_own_seed(monkeypatch):
    from test_ml import _synthetic_table

    from river_finder.labels import Section
    from river_finder.models import Mapped

    t = _synthetic_table()
    rng = np.random.default_rng(4)
    n = len(t)
    for k, v in {"upstream_s4_frac": rng.random(n), "bed_strength": rng.integers(0, 6, n),
                 "bed_consolidated": rng.integers(0, 2, n), "wall_dist_m": rng.uniform(0, 500, n),
                 "wall_strength": rng.integers(0, 6, n), "bed_karst": 0, "upstream_karst_rf_frac": 0.0,
                 "rf_lith": rng.choice(["S_weak", "U_alluvial", "M_foliated"], n)}.items():
        t[k] = v
    mapped = []
    for c in range(0, 120, 3):
        rows = np.arange(c * 12 + 6, c * 12 + 11)
        t.loc[rows, "upstream_s4_frac"] = 0.95             # known runs drain strong rock
        mapped.append(Mapped(Section(region=f"R{c % 4}", river=f"River {c}", status="runnable", grade="3"),
                             f"River {c} | R{c % 4}", rows, "name"))
    split = {"name": "s", "train": sorted(m.key for i, m in enumerate(mapped) if i % 4),
             "test": sorted(m.key for m in mapped[::4])}
    monkeypatch.setitem(ml.GBM_PARAMS, "n_estimators", 20)
    spec = G.specs(["gbm_xsec_geo2"])[0]
    spec = ml.Spec(spec.id, "gbm", spec.title, [f for f in spec.features if not f.startswith("x1_")],
                   spec.categorical)
    c1, _ = ml.train_card(t, mapped, split, "g1", "t", "", spec=spec, order=9)
    c2, _ = ml.train_card(t, mapped, split, "g2", "t", "", spec=spec, order=9, seed=ml.SEED + 1)
    lg = ml.gbm_logits(c1, t)
    assert c1["recipe"] == "gbm_xsec_geo2" and c1["categorical"] == ["rf_lith"] and c1["seed"] == ml.SEED
    assert c2["seed"] == ml.SEED + 1 and c1["booster_sha256"] != c2["booster_sha256"]
    assert c1["importance"]["hard_up_s4"] > 0.5
    pos = np.concatenate([m.rows for m in mapped if m.key in split["train"]])
    assert lg[pos].mean() > np.delete(lg, pos).mean()


# ---------------------------------------------------------------------------------------------- adopted as card v6
V6_FEATURES = ["gradient", "steep50", "ksn", "power", "maf", "gorge", "head", "plateau", "hard_up_s4", "bed_strength",
               "bed_consolidated", "wall_dist_m", "wall_strength", "knick", "melton", "h_to_w", "valley_w", "confine",
               "bed_karst", "karst_up_rf", "rock_age", "x1_w10", "x1_w20", "x1_wall", "x1_vf", "x1_b", "x1_ffbf",
               "x1_bank", "x1_steep", "x1_rough", "x1_dropconc"]


def _side(gids, rng):
    n = len(gids)
    lith = rng.choice(["S_strong", "U_alluvial", "M_foliated"], n)
    return pd.DataFrame({"gid": np.asarray(gids, np.int64), "rf_lith": lith, "bed_strength": rng.integers(0, 6, n),
                         "bed_consolidated": (lith != "U_alluvial").astype(np.int8), "bed_karst": 0,
                         "wall_dist_m": rng.uniform(0, 500, n).astype(np.float32),
                         "wall_strength": rng.integers(0, 6, n),
                         "wall_rf_lith": lith, "upstream_s4_frac": rng.random(n).astype(np.float32),
                         "upstream_karst_rf_frac": 0.0, "upstream_cons_frac": 1.0})


def test_gbm_xsec_geo2_is_in_the_zoo_in_the_experiments_order():
    s = ml.spec_by_id("gbm_xsec_geo2")
    assert s.kind == "gbm" and s.categorical == ["rf_lith"] and s.features == V6_FEATURES
    assert ml.rf_geology(ml.BASE + ml.TERRAIN + ml.XSEC) == V6_FEATURES     # the order reproduces the booster
    assert ml.uses_rf(s.features) and ml.uses_rf(["rf_lith"]) and not ml.uses_rf(ml.spec_by_id("gbm_xsec").features)
    assert ml.sections_of(s.features) == "1m" and "gbm_xsec" in [x.id for x in ml.ZOO]   # v5's recipe stays
    from river_finder import mlpage

    assert set(G.FEATURES_RF) <= set(mlpage.SHOW)


def test_ml_table_joins_the_side_table_and_enrich_needs_it(tmp_path):
    from test_ml import _synthetic_table

    from river_finder import national

    t = _synthetic_table(20, 6).assign(gid=lambda f: 13224 * 10**6 + np.arange(len(f)))
    spec = ml.Spec("geo", "gbm", "", ["hard_up_s4", "wall_strength", "maf"], ["rf_lith"])
    assert not ml.available(t, spec) and ml.available(t, ml.spec_by_id("gbm_terrain"))
    assert ml.join_geology_rf(t, tmp_path / G.SIDE_TABLE) is None                   # no side table: left out
    with pytest.raises(KeyError, match="rf_lith"), national.using_root(tmp_path):
        ml.enrich(t, geology=True)
    side = _side(t["gid"].iloc[:-3], np.random.default_rng(1))                       # 3 reaches not in it
    side.to_parquet(tmp_path / G.SIDE_TABLE)
    with national.using_root(tmp_path):
        assert ml.geology_rf_path() == tmp_path.resolve() / G.SIDE_TABLE
        f = ml.enrich(t, geology=True)
        assert ml.enrich(f, geology=True) is f                                       # has them: unchanged
        s = ml.sync_geology_rf(t, log=lambda m: None)
        with pytest.raises(KeyError, match="rf_lith"):
            ml.enrich(t.drop(columns="gid"), geology=True)
    assert set(ml.RF_COLS) <= set(f.columns) and ml.available(f, spec)
    assert (f["rf_lith"].iloc[-3:] == G.NONE).all() and f["upstream_s4_frac"].iloc[-3:].isna().all()
    assert np.allclose(f["upstream_s4_frac"].iloc[:-3].to_numpy(), side["upstream_s4_frac"].to_numpy())
    assert s["rf_lith"].tolist() == f["rf_lith"].tolist()
    X = ml.matrix(f, spec.features)                                                  # NaN (not in the table) -> 0
    assert np.isfinite(X).all() and X[-1, 0] == 0
    assert ml.enrich(t) is t                                                         # without geology=True: as before


def test_card_metrics_record_heldout_and_recipe_cv(tmp_path, monkeypatch):
    from river_finder import models as M

    calls = []

    def fake_eval(card, t, mapped, split, coords="any"):
        calls.append(coords)
        return {"test_rivers": 3, "test_reaches": 30, "auc": 0.9 if coords == "any" else 0.95,
                "auc_style_matched": 0.8, "rivers": [{"key": "x"}]}

    monkeypatch.setattr(M, "evaluate", fake_eval)
    monkeypatch.setattr(ml, "cv_dir", lambda: tmp_path / "cv-1m")
    card = {"id": "v9", "recipe": "gbm_xsec_geo2"}
    m = ml.card_metrics(card, None, [], {"name": "s"})
    assert calls == ["any", "sourced"] and m["split"] == "s" and m["cv"] is None
    assert m["heldout"]["any"]["auc"] == 0.9 and m["heldout"]["sourced"]["auc"] == 0.95
    assert m["heldout"]["any"]["recall_top10"] is None and "rivers" not in m["heldout"]["any"]
    (tmp_path / "cv-1m").mkdir()
    (tmp_path / "cv-1m" / "results.json").write_text(json.dumps({"created": "c", "folds": 5, "repeats": 5, "models": [
        {"id": "gbm_xsec_geo2", "cv": {"auc_style": {"mean": 0.947, "sd": 0.002, "fold_sd": 0.01}},
         "loro": [{"auc_style": 0.9}, {"auc_style": 0.94}]}]}))
    cv = ml.card_metrics(card, None, [], {"name": "s"})["cv"]
    assert cv["auc_style"] == {"mean": 0.947, "sd": 0.002} and cv["loro_auc_style"] == 0.92 and cv["repeats"] == 5


def test_finish_builds_the_side_table_before_the_ml_table_and_trains_v6(tmp_path, monkeypatch):
    from river_finder import models as M
    from river_finder import national
    from river_finder import nz1mfinish as F

    names = [s.name for s in F.STEPS]
    assert names.index("geology") < names.index("ml") and "geology" in F.BY_NAME["ml"].needs
    assert names.index("cv") < names.index("v6") < names.index("evaluate")
    assert "v6" in F.BY_NAME["evaluate"].needs and "v6" in F.BY_NAME["scores"].needs
    assert {"geology", "ml", "cv", "v6", "evaluate", "scores", "web"} <= F._dependents("geology") | {"geology"}
    assert {"geology", "v5", "v6"} <= set(F.REQUIRED_FOR_SWITCH)
    assert F.V6_RECIPE == "gbm_xsec_geo2" and F.V6_RECIPE in F.CARD_TEXT
    md = tmp_path / "models"
    M.set_models_dir(md)
    try:
        md.mkdir()
        (md / "v6.json").write_text(json.dumps({"id": "v6", "data": "1m", "labels": {"positives": 7}}))
        ctx = F.Ctx(root=tmp_path, inputs=tmp_path, merge=tmp_path, tiles=tmp_path, ref8m=tmp_path,
                    log=lambda m: None)
        assert F.step_v6(ctx) == {"card": str(md / "v6.json"), "trained": False, "positives": 7}   # frozen
        (md / "v7.json").write_text(json.dumps({"id": "v7", "labels": {"positives": 1}}))             # an 8 m card
        with pytest.raises(SystemExit, match="--v6-id"):
            F.step_v6(F.Ctx(**{**ctx.__dict__, "v6_id": "v7"}))
        seen = {}

        def fake_build(root, analysis_dir=None, log=print):
            seen.update(root=root, ad=analysis_dir)
            analysis_dir.mkdir(parents=True)
            (analysis_dir / "features.json").write_text(json.dumps({
                "reaches": 3, "units": 2, "check_old_flag": {"pearson": 1.0},
                "domain": {"on_cover": 0.5, "rf_lith": {"S_weak": 3}}}))
            (root / G.SIDE_TABLE).write_bytes(b"x")
            return root / G.SIDE_TABLE

        monkeypatch.setattr(G, "build", fake_build)
        out = F.step_geology(ctx)
        assert seen["root"] == tmp_path and seen["ad"] == tmp_path / "analysis" / "geology-rf_lith"
        assert out["reaches"] == 3 and out["domain"] == {"on_cover": 0.5} and out["bytes"] == 1
    finally:
        M.set_models_dir(national.REPO_ROOT / "models")


def test_card_v6_is_the_site_default_and_v5_stays(tmp_path):
    """The committed registry: v6 (rf_lith geology) is the 1 m site's default model, v5 is still offered."""
    import hashlib

    from river_finder import models as M
    from river_finder import national

    root = tmp_path / "nz1m"
    root.mkdir()
    pd.DataFrame({"gid": [1]}).to_parquet(root / "network.parquet")      # reads as a 1 m root
    with national.using_root(root):
        reg = M.viewer_models()
    assert reg["default"] == "v6" and {"v5", "v6"} <= {c["id"] for c in reg["models"]}
    v5, v6 = M.load_card("v5"), M.load_card("v6")
    assert v6["recipe"] == "gbm_xsec_geo2" and v6["features"] == V6_FEATURES and v6["categorical"] == ["rf_lith"]
    assert v6["data"] == "1m" and v6["seed"] == v5["seed"] == ml.SEED and v6["gbm_params"] == v5["gbm_params"]
    assert v6["neg_sample"] == v5["neg_sample"] and v6["order"] > v5["order"]
    assert {k: v6["labels"][k] for k in ("split", "variant", "positives", "training_reaches", "test_rivers")} == \
        {k: v5["labels"][k] for k in ("split", "variant", "positives", "training_reaches", "test_rivers")}
    assert set(v6["categories"]["rf_lith"]) <= set(G.load_classes().index)
    m = v6["metrics"]
    assert m["split"] == "guides-v1" and m["heldout"]["any"]["test_rivers"] == 49 and m["cv"]["recipe"] == v6["recipe"]
    text = (M.MODELS_DIR / v6["booster_file"]).read_text()
    assert hashlib.sha256(text.encode()).hexdigest() == v6["booster_sha256"]
