"""The rf_lith class set, the GNS per-unit lookup and the geology features (bed, wall, catchment shares) on synthetic
data (rf-hyg.14)."""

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


def test_side_table_join_and_registered_recipes(tmp_path, monkeypatch):
    side = pd.DataFrame({"gid": [1, 2], "rf_lith": ["S_weak", "M_foliated"], "bed_strength": [2, 4],
                         "bed_consolidated": [1, 1], "bed_karst": [0, 0], "wall_dist_m": [0.0, 0.0],
                         "wall_strength": [2, 4], "wall_rf_lith": ["S_weak", "M_foliated"],
                         "upstream_s4_frac": [0.1, 0.9], "upstream_karst_rf_frac": [0.0, 0.0],
                         "upstream_cons_frac": [1.0, 1.0]})
    side.to_parquet(tmp_path / G.SIDE_TABLE)
    t = pd.DataFrame({"gid": [2, 3, 1], "rf_lith": ["old", "old", "old"]})
    j = G.join(t, tmp_path / G.SIDE_TABLE, log=lambda m: None)
    assert j["rf_lith"].tolist() == ["M_foliated", G.NONE, "S_weak"] and j["upstream_s4_frac"].isna().sum() == 1
    before, cbefore = dict(ml.EXTRA), dict(ml.CATEGORICAL)
    a, b, c, *_ = G.specs()
    assert a is ml.spec_by_id("gbm_xsec")
    assert not set(b.features + b.categorical) & {*G.OLD_NZ, "rockclass", "rockgroup"}
    assert set(G.NEW) <= set(b.features) and b.categorical == ["rf_lith"] and "rock_age" in b.features
    assert c.features[:len(a.features)] == a.features and set(G.NEW) <= set(c.features)
    with G.registered():
        assert all(k in ml.EXTRA for k in G.FEATURES_RF) and "rf_lith" in ml.CATEGORICAL
        X = ml.matrix(j.fillna(0), ["hard_up_s4", "bed_strength", "wall_dist_m"])
        assert X.shape == (3, 3) and X[0, 0] == 0.9
    assert ml.EXTRA == before and ml.CATEGORICAL == cbefore
    assert list(ml._cats(pd.DataFrame({"area_km2": [3.0], "rockclass": ["schist"]})).columns) == ["rockclass"]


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
    with G.registered():
        c1, _ = ml.train_card(t, mapped, split, "g1", "t", "", spec=spec, order=9)
        c2, _ = ml.train_card(t, mapped, split, "g2", "t", "", spec=spec, order=9, seed=ml.SEED + 1)
        lg = ml.gbm_logits(c1, t)
    assert c1["recipe"] == "gbm_xsec_geo2" and c1["categorical"] == ["rf_lith"] and c1["seed"] == ml.SEED
    assert c2["seed"] == ml.SEED + 1 and c1["booster_sha256"] != c2["booster_sha256"]
    assert c1["importance"]["hard_up_s4"] > 0.5
    pos = np.concatenate([m.rows for m in mapped if m.key in split["train"]])
    assert lg[pos].mean() > np.delete(lg, pos).mean()
