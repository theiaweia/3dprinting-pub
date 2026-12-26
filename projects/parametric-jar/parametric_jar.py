"""Parametric Jar & Container Studio (Bambu Lab X2D, build123d).

Source-of-truth parametric CAD generator inspired by Container.3mf (V4 Knuckle Thread
+ Diamond Knurl) and seven companion container designs. Supports known-size presets,
four support-free closure types, six outer grip patterns, five removable inserts,
lid styling/embossing, and rapid fit-test coupons.

Usage:
    # Default build (used by `make check` / `tools/build.py`):
    uv run python tools/build.py projects/parametric-jar/parametric_jar.py

    # Custom CLI build (STEP + STL + Bambu Studio X2D .3mf):
    uv run python projects/parametric-jar/parametric_jar.py --preset cotton_pads --export-3mf
"""
import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT / "lib") not in sys.path:
    sys.path.insert(0, str(ROOT / "lib"))

from build123d import (
    Align,
    Axis,
    Box,
    BuildLine,
    BuildSketch,
    Circle,
    Compound,
    Cone,
    Cylinder,
    FontStyle,
    Helix,
    Line,
    Location,
    Locations,
    Mode,
    Part,
    Plane,
    Polygon,
    Polyline,
    Pos,
    Rot,
    Text,
    ThreePointArc,
    export_step,
    export_stl,
    extrude,
    make_face,
    revolve,
    sweep,
)

from common import (
    BED,
    BOTTOM_CHAMFER,
    CLEARANCE_TIERS,
    FIT_LOOSE,
    FIT_PRESS,
    FIT_SLIDE,
    FIT_SNUG,
    LINE_W,
    MIN_WALL,
    NOZZLE,
    hole_d,
    wall,
)

# ---- Default reference dimensions (mm; modeled on Container.3mf V4 favorite, 2026-12-23) ----
DEFAULT_INNER_D = 56.0             # mm, Container.3mf V4 internal body diameter (64 mm OD - 2*4 mm nominal)
DEFAULT_INNER_H = 30.0             # mm, Container.3mf V4 internal cavity height (33.5 mm body total)
DEFAULT_WALL_PERIMS = 5            # perimeters, wall(5)=2.10 mm to carry 1.2 mm knurl safely (>= 2 perims at root)
DEFAULT_FLOOR_T = 2.4              # mm, solid base floor (15 x 0.16 mm layers)
DEFAULT_LID_TOP_T = 2.4            # mm, solid lid ceiling (15 x 0.16 mm layers)
DEFAULT_NECK_H = 10.5              # mm, Container.3mf V4 thread neck height (23.0 -> 33.5 mm)
DEFAULT_BASE_CHAMFER = 1.6         # mm, 45 deg bed-contact bevel (>= BOTTOM_CHAMFER = 0.5 mm)
DEFAULT_KNUCKLE_PITCH = 4.0        # mm, Container.3mf V4 single-start knuckle thread pitch
DEFAULT_KNUCKLE_BEAD_R = 0.90      # mm, Container.3mf V4 semicircular thread bead radius
DEFAULT_KNUCKLE_TURNS = 1.55       # turns, smooth ~1.5-turn V4 engagement
DEFAULT_TRAP_PITCH = 3.5           # mm, 45 deg FDM trapezoidal thread pitch
DEFAULT_TRAP_DEPTH = 1.05          # mm, 45 deg trapezoidal thread radial depth
DEFAULT_BAYONET_LUG_H = 2.4        # mm, vertical height of twist-lock lug
DEFAULT_BAYONET_LUG_D = 1.35       # mm, radial protrusion of twist-lock lug
DEFAULT_PATTERN_DEPTH = 1.0        # mm, outer grip groove depth (45 deg V-profile, support-free)
DEFAULT_FIT_TIER = "snug"          # tier key in lib/common.py CLEARANCE_TIERS (FIT_SNUG = 0.20 mm/side)
DEFAULT_INSERT_CLEAR = FIT_SLIDE   # mm, per-side drop-in clearance for removable inserts (0.30 mm)
DEFAULT_INSERT_WALL = wall(3)      # mm, 1.26 mm (3 perimeters) for internal dividers and trays
DEFAULT_TEXT_DEPTH = 0.64          # mm, 4 x 0.16 mm layers deboss depth on lid top (FDM rule >= 0.6 mm)
AA_CELL_D = 14.5                   # mm, IEC 60086 nominal AA battery max diameter
AA_CELL_H = 50.5                   # mm, IEC 60086 nominal AA battery max height
AAA_CELL_D = 10.5                  # mm, IEC 60086 nominal AAA battery max diameter
AAA_CELL_H = 44.5                  # mm, IEC 60086 nominal AAA battery max height
SD_CARD_W = 24.0                   # mm, SD Association standard full-size SD card width
SD_CARD_T = 2.1                    # mm, SD Association standard full-size SD card thickness
MICROSD_W = 11.0                   # mm, SD Association standard microSD card width
MICROSD_T = 1.0                    # mm, SD Association standard microSD card thickness
US_QUARTER_D = 24.26               # mm, US Mint nominal quarter diameter
DETENT_BUMP = 0.28                 # mm, tactile click-detent bump inside twist_lock channel

NEEDS_FIT_COUPON = True            # mating thread/closure interface; build() exports a fast fit test ring pair


# ---- Known-size presets (all customizable) ----
# Sources noted per preset: ref 3MF measurements or commercial nominal sizes.
PRESETS: dict[str, dict] = {
    "v4_pocket": {
        "label": "V4 Pocket Jar (Container.3mf Favorite)",
        "category": "Everyday / EDC",
        "note": "Modeled on Container.3mf (64 mm OD, ~34 mm tall). Smooth V4 knuckle thread + bold diamond knurl.",
        "inner_d": 56.0,
        "inner_h": 30.0,
        "wall_perims": 5,
        "closure": "knuckle",
        "pattern": "diamond_knurl",
        "lid_pattern": "match",
        "insert_type": "none",
        "lid_top": "flat",
    },
    "cotton_pads": {
        "label": "Cotton Pads (Standard Round)",
        "category": "Bathroom / Travel",
        "note": "Matches Travel_Container_for_cotton_pads.3mf (62 mm ID for 57–60 mm round pads, ~35–40 pads).",
        "inner_d": 62.0,
        "inner_h": 70.0,
        "wall_perims": 5,
        "closure": "knuckle",
        "pattern": "vertical_ribs",
        "lid_pattern": "match",
        "insert_type": "pad_dispenser",
        "lid_top": "stackable",
    },
    "qtips": {
        "label": "Q-Tips / Cotton Swabs",
        "category": "Bathroom / Travel",
        "note": "Standard swabs are ~76 mm long; 58 mm ID × 84 mm tall holds ~70 swabs upright with headroom.",
        "inner_d": 58.0,
        "inner_h": 84.0,
        "wall_perims": 5,
        "closure": "knuckle",
        "pattern": "vertical_ribs",
        "lid_pattern": "match",
        "insert_type": "none",
        "lid_top": "stackable",
    },
    "edc_puck": {
        "label": "Low-Profile EDC Puck",
        "category": "Everyday / EDC",
        "note": "Inspired by pocket_container.3mf: slim 52 mm ID × 16 mm cavity with half-turn quick-twist lid.",
        "inner_d": 52.0,
        "inner_h": 16.0,
        "wall_perims": 5,
        "closure": "quick_twist",
        "pattern": "fine_knurl",
        "lid_pattern": "match",
        "insert_type": "none",
        "lid_top": "flat",
    },
    "pill_capsule": {
        "label": "Mini Pill / Earplug Capsule",
        "category": "Bathroom / Travel",
        "note": "Compact 28 mm ID × 38 mm tall pocket capsule for foam earplugs, daily pills, or microSD cards.",
        "inner_d": 28.0,
        "inner_h": 38.0,
        "wall_perims": 5,
        "closure": "twist_lock",
        "pattern": "diamond_knurl",
        "lid_pattern": "match",
        "insert_type": "none",
        "lid_top": "chamfered",
    },
    "needle_bit_tube": {
        "label": "Needle / Hex Bit Tube",
        "category": "Workshop / Makers",
        "note": "Inspired by Nadelbox_Verbessert.3mf: 28 mm ID × 62 mm tall with 4-way divider for needles or 1/4\" bits.",
        "inner_d": 28.0,
        "inner_h": 62.0,
        "wall_perims": 5,
        "closure": "knuckle",
        "pattern": "vertical_ribs",
        "lid_pattern": "match",
        "insert_type": "radial_dividers",
        "divider_count": 4,
        "lid_top": "chamfered",
    },
    "aa_battery_vault": {
        "label": "AA Battery Vault (7-Pack)",
        "category": "Workshop / Makers",
        "note": "IEC AA cell = 14.5 × 50.5 mm. 50 mm ID × 55 mm tall hex-packs 7 AA cells cleanly with organizer insert.",
        "inner_d": 50.0,
        "inner_h": 55.0,
        "wall_perims": 6,
        "closure": "twist_lock",
        "pattern": "faceted",
        "lid_pattern": "diamond_knurl",
        "insert_type": "battery_grid",
        "battery_size": "AA",
        "lid_top": "stackable",
    },
    "hardware_bin": {
        "label": "Screws / Coins / Parts Jar",
        "category": "Workshop / Makers",
        "note": "Wide 70 mm ID × 42 mm tall bench jar with lift-out sorting tray (inspired by screw_top_container family).",
        "inner_d": 70.0,
        "inner_h": 42.0,
        "wall_perims": 5,
        "closure": "trapezoidal",
        "pattern": "fine_knurl",
        "lid_pattern": "match",
        "insert_type": "lift_tray",
        "lid_top": "stackable",
    },
    "toothpick_jar": {
        "label": "Toothpicks / Matches / Floss Picks",
        "category": "Kitchen / Desk",
        "note": "Standard toothpicks (~65 mm) or kitchen matches (~50 mm) in a 42 mm ID × 70 mm tall diagonal-ribbed jar.",
        "inner_d": 42.0,
        "inner_h": 70.0,
        "wall_perims": 5,
        "closure": "knuckle",
        "pattern": "diagonal_ribs",
        "lid_pattern": "match",
        "insert_type": "desiccant_floor",
        "lid_top": "flat",
    },
    "tall_stash": {
        "label": "Tall Travel / Cable Jar",
        "category": "Everyday / EDC",
        "note": "Inspired by POJEMNICZEK1.3mf & Threaded_Pattern_Jar.3mf: 64 mm ID × 100 mm tall with crosshatch grooves.",
        "inner_d": 64.0,
        "inner_h": 100.0,
        "wall_perims": 6,
        "closure": "quick_twist",
        "pattern": "crosshatch",
        "lid_pattern": "match",
        "insert_type": "none",
        "lid_top": "flat",
    },
}


VALID_CLOSURES = ("knuckle", "trapezoidal", "quick_twist", "twist_lock")
VALID_PATTERNS = (
    "diamond_knurl",
    "fine_knurl",
    "crosshatch",
    "diagonal_ribs",
    "spiral_waves",
    "chevron",
    "honeycomb",
    "basketweave",
    "organic_dunes",
    "vertical_ribs",
    "reeded",
    "twisted_facets",
    "faceted",
    "horizontal_rings",
    "smooth",
)
VALID_INSERTS = (
    "none",
    "radial_dividers",
    "pill_7day",
    "lift_tray",
    "pad_dispenser",
    "desiccant_floor",
    "battery_grid",
    "sd_caddy",
    "coin_tubes",
)


# index.html (rewritten 2026-12-24) uses a smaller set of closures and patterns. This mirror still has the older
# geometry, so a studio config is mapped onto its closest equivalent here. The HTML is the reference; this is approximate.
STUDIO_CLOSURES = {"screw": None, "bayonet": "twist_lock"}          # screw -> knuckle / quick_twist by thread_starts
STUDIO_ONLY_CLOSURES = ("snap", "slip")
STUDIO_PATTERNS = {"flutes": "reeded", "twisted": "diagonal_ribs", "knurl": "diamond_knurl", "facets": "faceted",
                   "hexcrystal": "honeycomb", "lowpoly": "twisted_facets", "voronoi": "organic_dunes",
                   "quilted": "diamond_knurl", "gem": "faceted", "hexstuds": "honeycomb"}


def studio_to_python(data: dict) -> dict:
    """Map an index.html config onto this module's closure/pattern names (approximate geometry)."""
    d = dict(data)
    cl = d.get("closure")
    if cl in STUDIO_ONLY_CLOSURES:
        raise ValueError(f"closure '{cl}' only exists in index.html for now: export the STLs from there")
    if cl == "screw":
        d["closure"] = "quick_twist" if int(d.get("thread_starts", 1)) >= 3 else "knuckle"
    elif cl in STUDIO_CLOSURES:
        d["closure"] = STUDIO_CLOSURES[cl]
    for k in ("pattern", "lid_pattern"):
        if d.get(k) in STUDIO_PATTERNS:
            d[k] = STUDIO_PATTERNS[d[k]]
    if d.get("preset") not in PRESETS:
        d["preset"] = "v4_pocket"
    return d


@dataclass
class JarConfig:
    """Complete parametric specification for a jar, lid, optional insert, and fit coupon."""
    preset: str = "v4_pocket"
    # ---- Size ----
    inner_d: float = DEFAULT_INNER_D          # mm, main interior bore diameter
    inner_h: float = DEFAULT_INNER_H          # mm, usable internal depth (floor to lid ceiling)
    wall_perims: int = DEFAULT_WALL_PERIMS    # perimeters (via lib/common.py wall())
    floor_t: float = DEFAULT_FLOOR_T          # mm, bottom thickness
    lid_top_t: float = DEFAULT_LID_TOP_T      # mm, lid ceiling thickness
    base_chamfer: float = DEFAULT_BASE_CHAMFER  # mm, 45 deg bottom/top bevel
    # ---- Closure ----
    closure: str = "knuckle"                  # knuckle | trapezoidal | quick_twist | twist_lock
    fit_tier: str = DEFAULT_FIT_TIER          # press | snug | slide | loose (from lib/common.py)
    neck_h: float = DEFAULT_NECK_H            # mm, height of mating neck engagement zone
    thread_pitch: float = DEFAULT_KNUCKLE_PITCH  # mm, pitch for threaded closures
    # ---- Outside Pattern ----
    pattern: str = "diamond_knurl"            # one of VALID_PATTERNS (15 support-free textures)
    lid_pattern: str = "match"                # match | smooth | any VALID_PATTERNS
    pattern_depth: float = DEFAULT_PATTERN_DEPTH  # mm, outer groove/flute depth
    pattern_scale: float = 1.0                # scale multiplier (0.6..1.6) for texture feature pitch
    pattern_density: int = 0                  # 0 = auto based on OD & pattern_scale, or explicit count
    # ---- Optional Insert ----
    insert_type: str = "none"                 # one of VALID_INSERTS (8 drop-in inserts + none)
    divider_count: int = 4                    # 2, 3, 4, or 6 compartments for radial_dividers
    tray_depth: float = 16.0                  # mm, depth of upper lift_tray
    battery_size: str = "AA"                  # AA | AAA for battery_grid
    # ---- Lid & Extras ----
    lid_top: str = "flat"                     # flat | stackable | chamfered
    lid_text: str = ""                        # optional short debossed label on lid top
    include_coupon: bool = False              # export fast 5 mm closure fit-test ring pair

    def validate(self) -> None:
        if not (20.0 <= self.inner_d <= 210.0):
            raise ValueError(f"inner_d must be 20..210 mm, got {self.inner_d}")
        if not (14.0 <= self.inner_h <= 220.0):
            raise ValueError(f"inner_h must be 14..220 mm, got {self.inner_h}")
        if not (3 <= self.wall_perims <= 10):
            raise ValueError(f"wall_perims must be 3..10, got {self.wall_perims}")
        if self.closure not in VALID_CLOSURES:
            raise ValueError(f"unknown closure: {self.closure} (valid: {VALID_CLOSURES})")
        if self.fit_tier not in CLEARANCE_TIERS:
            raise ValueError(f"unknown fit_tier: {self.fit_tier}")
        if self.pattern not in VALID_PATTERNS:
            raise ValueError(f"unknown pattern: {self.pattern} (valid: {VALID_PATTERNS})")
        if self.insert_type not in VALID_INSERTS:
            raise ValueError(f"unknown insert_type: {self.insert_type} (valid: {VALID_INSERTS})")
        if self.lid_top not in ("flat", "stackable", "chamfered"):
            raise ValueError(f"unknown lid_top: {self.lid_top}")
        if self.divider_count not in (2, 3, 4, 6):
            raise ValueError(f"divider_count must be 2, 3, 4, or 6, got {self.divider_count}")

    @classmethod
    def from_json_dict(cls, data: dict) -> "JarConfig":
        """Construct a validated JarConfig directly from an index.html exported config.json dict."""
        data = studio_to_python(data)
        valid_fields = set(cls.__dataclass_fields__.keys())
        kw = {}
        for k, v in data.items():
            if k not in valid_fields or v is None:
                continue
            ftype = cls.__dataclass_fields__[k].type
            if ftype is float or ftype == "float":
                kw[k] = float(v)
            elif ftype is int or ftype == "int":
                kw[k] = int(v)
            elif ftype is bool or ftype == "bool":
                kw[k] = bool(v)
            else:
                kw[k] = str(v)
        cfg = cls(**kw)
        cfg.validate()
        return cfg

    @classmethod
    def from_preset(cls, name: str, **overrides) -> "JarConfig":
        if name not in PRESETS:
            raise ValueError(f"unknown preset: {name}")
        p = dict(PRESETS[name])
        valid_fields = set(cls.__dataclass_fields__.keys())
        init_kw = {k: v for k, v in p.items() if k in valid_fields}
        init_kw["preset"] = name
        init_kw.update({k: v for k, v in overrides.items() if k in valid_fields and v is not None})
        cfg = cls(**init_kw)
        cfg.validate()
        return cfg


@dataclass
class DerivedDims:
    """Resolved radial and axial geometry computed from JarConfig + lib/common.py."""
    r_inner: float            # mm, main body interior radius
    wall_t: float             # mm, nominal outer wall thickness
    r_outer: float            # mm, flush body & lid outer radius
    clearance: float          # mm, per-side mating clearance from lib/common.py
    lid_wall_t: float         # mm, lid skirt wall thickness (outside mating bore)
    r_lid_bore: float         # mm, lid mating bore base radius
    r_neck_out: float         # mm, body neck outer base radius
    r_neck_in: float          # mm, body neck interior opening radius
    shoulder_z: float         # mm, Z height where body steps inward to neck (lid rim seats here)
    body_h: float             # mm, total height of printed body
    lid_h: float              # mm, total height of printed lid
    assembled_h: float        # mm, total assembled height (body + lid)
    bead_r: float             # mm, thread/lug radial engagement depth
    eff_pattern_depth: float  # mm, clamped pattern groove depth preserving >= MIN_WALL
    base_chamfer: float       # mm, clamped 45 deg bottom/top chamfer
    neck_h: float             # mm, clamped mating neck height
    shoulder_drop: float      # mm, axial height of 45 deg internal neck transition
    insert_r: float           # mm, max outer radius of removable insert (clears neck opening!)
    insert_h: float           # mm, max usable insert height


def derive_dims(cfg: JarConfig) -> DerivedDims:
    """Compute consistent flush-OD wall stack-up with guaranteed >= MIN_WALL everywhere."""
    cfg.validate()
    clearance = CLEARANCE_TIERS[cfg.fit_tier]
    r_inner = cfg.inner_d / 2.0

    # Effective pattern depth is clamped so body & lid retain >= MIN_WALL (3 perimeters) at groove root
    base_wall = wall(cfg.wall_perims)
    max_pat_depth = max(0.0, min(cfg.pattern_depth, base_wall - MIN_WALL))
    eff_pat = 0.0 if cfg.pattern == "smooth" else round(max_pat_depth, 3)

    # Radial feature depth by closure type
    if cfg.closure in ("knuckle", "quick_twist"):
        bead_r = min(DEFAULT_KNUCKLE_BEAD_R, max(0.65, cfg.thread_pitch * 0.225))
    elif cfg.closure == "trapezoidal":
        bead_r = min(DEFAULT_TRAP_DEPTH, max(0.75, cfg.thread_pitch * 0.28))
    else:  # twist_lock
        bead_r = DEFAULT_BAYONET_LUG_D

    # Lid skirt wall outside the mating bore must accommodate lid pattern + >= MIN_WALL
    lid_pat = 0.0 if (cfg.lid_pattern == "smooth" or (cfg.lid_pattern == "match" and cfg.pattern == "smooth")) else eff_pat
    lid_wall_t = max(base_wall, MIN_WALL + lid_pat + 0.42)
    neck_wall_t = max(wall(4), MIN_WALL + 0.42)  # 4 perimeters (1.68 mm) minimum on threaded neck

    # Flush outer radius: matches Container.3mf where body OD == lid OD!
    # Stack-up from outside in at the neck:
    #   r_outer -> -lid_wall_t -> r_lid_bore -> -(bead_r + clearance) -> r_neck_out -> -neck_wall_t -> r_neck_in
    # And body wall gives r_outer >= r_inner + base_wall
    r_outer_from_body = r_inner + base_wall + eff_pat * 0.5
    # Ensure r_neck_in stays reasonable (at least 68% of r_inner and >= 6.5 mm)
    min_r_outer = max(r_outer_from_body, 6.5 + neck_wall_t + bead_r + clearance + lid_wall_t)
    r_outer = round(min_r_outer, 2)

    r_lid_bore = round(r_outer - lid_wall_t, 3)
    r_neck_out = round(r_lid_bore - bead_r - clearance, 3)
    r_neck_in = round(min(r_inner, r_neck_out - neck_wall_t), 3)
    if r_neck_in < 5.0:
        raise ValueError(
            f"Inner diameter {cfg.inner_d} mm is too small for {cfg.closure} closure and {cfg.wall_perims} walls."
        )

    # Axial dimensions: clamp neck_h to fit short pockets cleanly (e.g. EDC puck)
    min_neck_h = 8.8
    max_neck_h = max(min_neck_h, min(cfg.neck_h, cfg.inner_h * 0.65 + 3.0))
    neck_h = round(max(min_neck_h, min(cfg.neck_h, max_neck_h)), 2)

    # Lid cavity height = neck_h + 0.6 mm axial top clearance so lid rim seats cleanly on body shoulder
    axial_headroom = 0.6
    lid_cavity_h = round(neck_h + axial_headroom, 2)
    lid_h = round(lid_cavity_h + cfg.lid_top_t, 2)

    # Body shoulder Z: internal usable depth = (body_h + axial_headroom) - floor_t = inner_h
    # Wait: body_h = shoulder_z + neck_h, and assembled_h = shoulder_z + lid_h.
    # Usable internal height from floor to lid ceiling = assembled_h - floor_t - lid_top_t = shoulder_z + lid_cavity_h - floor_t
    shoulder_z = round(max(cfg.floor_t + 3.0, cfg.inner_h + cfg.floor_t - lid_cavity_h), 2)
    body_h = round(shoulder_z + neck_h, 2)
    assembled_h = round(shoulder_z + lid_h, 2)

    # 45 deg internal step from r_inner inward to r_neck_in (Container.3mf signature!)
    shoulder_drop = max(0.0, round(r_inner - r_neck_in, 3))
    # Ensure bottom chamfer stays >= BOTTOM_CHAMFER and doesn't eat the base wall
    base_chamfer = round(max(BOTTOM_CHAMFER, min(cfg.base_chamfer, shoulder_z * 0.35, lid_h * 0.25, 2.2)), 2)

    # Insert must drop cleanly through the neck opening (r_neck_in) with FIT_SLIDE clearance!
    insert_r = round(r_neck_in - DEFAULT_INSERT_CLEAR, 3)
    insert_h = round(max(8.0, cfg.inner_h - 1.5), 2)

    return DerivedDims(
        r_inner=r_inner,
        wall_t=round(r_outer - r_inner, 3),
        r_outer=r_outer,
        clearance=clearance,
        lid_wall_t=round(lid_wall_t, 3),
        r_lid_bore=r_lid_bore,
        r_neck_out=r_neck_out,
        r_neck_in=r_neck_in,
        shoulder_z=shoulder_z,
        body_h=body_h,
        lid_h=lid_h,
        assembled_h=assembled_h,
        bead_r=round(bead_r, 3),
        eff_pattern_depth=eff_pat,
        base_chamfer=base_chamfer,
        neck_h=neck_h,
        shoulder_drop=shoulder_drop,
        insert_r=insert_r,
        insert_h=insert_h,
    )


# ---- Outer Grip Pattern Engine (all 100% support-free, clipped cleanly by revolved envelope) ----

def _auto_pattern_count(r_outer: float, pattern: str, override: int, scale: float = 1.0) -> int:
    if override and override >= 6:
        return int(override)
    sc = max(0.55, min(1.8, scale))
    circ = 2.0 * math.pi * r_outer
    if pattern == "diamond_knurl":
        return max(10, min(22, int(round(circ / (12.5 * sc)))))
    if pattern == "fine_knurl":
        return max(14, min(28, int(round(circ / (8.5 * sc)))))
    if pattern in ("crosshatch", "honeycomb", "basketweave"):
        return max(10, min(22, int(round(circ / (12.5 * sc)))))
    if pattern in ("diagonal_ribs", "spiral_waves", "chevron", "organic_dunes"):
        return max(10, min(26, int(round(circ / (10.5 * sc)))))
    if pattern in ("vertical_ribs", "reeded"):
        return max(12, min(40, int(round(circ / (6.8 * sc)))))
    if pattern in ("faceted", "twisted_facets"):
        return max(6, min(24, int(round((12 if r_outer < 32 else 16) / sc))))
    if pattern == "horizontal_rings":
        return 6
    return 0


def _apply_outer_pattern(
    cyl_r: float,
    height: float,
    pattern: str,
    depth: float,
    density: int,
    bottom_bevel: float,
    top_bevel: float,
    z_band_min: float = 0.0,
    z_band_max: float | None = None,
    scale: float = 1.0,
) -> Part:
    """Create a solid outer shell cylinder of radius `cyl_r` and height `height` with an FDM-safe outer pattern,
    cleanly intersected with a 45-degree chamfered revolved envelope so bottom and top faces are crisp & support-free."""
    if z_band_max is None:
        z_band_max = height

    # Build clean revolved outer envelope with 45 deg bottom and top bevels
    b_ch = max(0.0, min(bottom_bevel, height * 0.45))
    t_ch = max(0.0, min(top_bevel, height * 0.45))
    env_pts = [(0.0, 0.0)]
    if b_ch > 0.01:
        env_pts.append((cyl_r - b_ch, 0.0))
        env_pts.append((cyl_r, b_ch))
    else:
        env_pts.append((cyl_r, 0.0))
    if t_ch > 0.01:
        env_pts.append((cyl_r, height - t_ch))
        env_pts.append((cyl_r - t_ch, height))
    else:
        env_pts.append((cyl_r, height))
    env_pts.append((0.0, height))

    with BuildSketch(Plane.XZ) as sk_env:
        with BuildLine():
            Polyline(*env_pts, close=True)
        make_face()
    # Rotate seam away from X+ so helical sweeps never collide with cylinder seam
    envelope = Part(Rot(0, 0, 29.0) * revolve(sk_env.sketch, axis=Axis.Z))

    if pattern == "smooth" or depth <= 0.05:
        return envelope

    n = _auto_pattern_count(cyl_r, pattern, density, scale=scale)

    if pattern in ("faceted", "twisted_facets"):
        with BuildSketch(Plane.XY) as sk_poly:
            Polygon(*[(cyl_r * math.cos(2 * math.pi * i / n), cyl_r * math.sin(2 * math.pi * i / n)) for i in range(n)])
        if pattern == "faceted":
            prism = Part(extrude(sk_poly.sketch, height))
            return Part(prism & envelope)
        # Twisted crystal facets via helical loft/sweep (twist ~30 deg over height)
        from build123d import loft
        twist_deg = min(45.0, height * 0.65)
        n_steps = max(2, int(round(height / 15.0)))
        faces = [
            Pos(0, 0, height * i / n_steps) * Rot(0, 0, twist_deg * i / n_steps) * sk_poly.sketch.face()
            for i in range(n_steps + 1)
        ]
        twisted = Part(loft(faces, ruled=True))
        return Part(twisted & envelope)

    if pattern == "horizontal_rings":
        # Stacked 45 deg V-grooved lathe rings (zero overhang!)
        ring_pitch = max(3.6, depth * 3.6)
        n_rings = max(2, int((height - b_ch - t_ch - 1.0) / ring_pitch))
        z_start = (height - n_rings * ring_pitch) / 2.0
        pts = [(0.0, 0.0)]
        if b_ch > 0.01:
            pts.extend([(cyl_r - b_ch, 0.0), (cyl_r, b_ch)])
        else:
            pts.append((cyl_r, 0.0))
        for i in range(n_rings):
            zc = z_start + (i + 0.5) * ring_pitch
            if zc - depth > b_ch + 0.2 and zc + depth < height - t_ch - 0.2:
                pts.extend([(cyl_r, zc - depth), (cyl_r - depth, zc), (cyl_r, zc + depth)])
        if t_ch > 0.01:
            pts.extend([(cyl_r, height - t_ch), (cyl_r - t_ch, height)])
        else:
            pts.append((cyl_r, height))
        pts.append((0.0, height))
        with BuildSketch(Plane.XZ) as sk_hr:
            with BuildLine():
                Polyline(*pts, close=True)
            make_face()
        return Part(Rot(0, 0, 29.0) * revolve(sk_hr.sketch, axis=Axis.Z))

    if pattern in ("vertical_ribs", "reeded"):
        # Scalloped concave flutes (vertical_ribs) or convex half-round architectural columns (reeded)
        if pattern == "vertical_ribs":
            r_groove = max(0.8, min(depth * 1.45, (math.pi * cyl_r / n) * 0.65))
            r_center = cyl_r + r_groove - depth
            with BuildSketch(Plane.XY) as sk_ribs:
                Circle(cyl_r)
                for i in range(n):
                    ang = 2.0 * math.pi * i / n
                    with Locations((r_center * math.cos(ang), r_center * math.sin(ang))):
                        Circle(r_groove, mode=Mode.SUBTRACT)
            ribbed = Part(extrude(sk_ribs.sketch, height))
            return Part(ribbed & envelope)
        else:
            r_base = cyl_r - depth
            r_col = max(0.9, min(depth * 1.35, (math.pi * r_base / n) * 0.92))
            r_center = cyl_r - r_col
            with BuildSketch(Plane.XY) as sk_reed:
                Circle(r_base)
                for i in range(n):
                    ang = 2.0 * math.pi * i / n
                    with Locations((r_center * math.cos(ang), r_center * math.sin(ang))):
                        Circle(r_col)
            reeded = Part(extrude(sk_reed.sketch, height))
            return Part(reeded & envelope)

    if pattern in ("diagonal_ribs", "spiral_waves", "chevron", "organic_dunes"):
        pitch = 2.0 * math.pi * cyl_r * (1.35 if pattern == "diagonal_ribs" else 1.55)
        h_ext = height + 6.0
        helix = Helix(pitch=pitch, height=h_ext, radius=cyl_r, center=(0, 0, -3.0))
        dz = depth * (1.25 if pattern == "diagonal_ribs" else 1.55)
        r_in = cyl_r - depth
        r_out = cyl_r + 1.2
        with BuildSketch(Plane.XZ) as sk_f:
            with BuildLine():
                Line((r_out, -3.0 - dz), (r_in + depth * 0.25, -3.0 - depth * 0.35))
                ThreePointArc(
                    (r_in + depth * 0.25, -3.0 - depth * 0.35),
                    (r_in, -3.0),
                    (r_in + depth * 0.25, -3.0 + depth * 0.35),
                )
                Line((r_in + depth * 0.25, -3.0 + depth * 0.35), (r_out, -3.0 + dz))
                Line((r_out, -3.0 + dz), (r_out, -3.0 - dz))
            make_face()
        flute = sweep(sk_f.sketch, path=helix, is_frenet=True)
        cutters = Compound([Rot(0, 0, 360.0 * i / n) * flute for i in range(n)])
        return Part(envelope - cutters)

    if pattern in ("diamond_knurl", "fine_knurl", "crosshatch", "honeycomb", "basketweave"):
        pitch = 2.0 * math.pi * cyl_r
        h_ext = height + 6.0
        d_eff = depth * (0.72 if pattern == "fine_knurl" else (0.78 if pattern == "crosshatch" else 1.0))
        dz = d_eff * (1.05 if pattern == "crosshatch" else 1.42)
        r_in = cyl_r - d_eff
        r_out = cyl_r + 1.2
        helix_cw = Helix(pitch=pitch, height=h_ext, radius=cyl_r, center=(0, 0, -3.0), lefthand=False)
        helix_ccw = Helix(pitch=pitch, height=h_ext, radius=cyl_r, center=(0, 0, -3.0), lefthand=True)
        with BuildSketch(Plane.XZ) as sk_v:
            with BuildLine():
                Polyline(
                    (r_in, -3.0),
                    (r_out, -3.0 + dz),
                    (r_out, -3.0 - dz),
                    close=True,
                )
            make_face()
        g_cw = sweep(sk_v.sketch, path=helix_cw, is_frenet=True)
        g_ccw = sweep(sk_v.sketch, path=helix_ccw, is_frenet=True)
        cw_cutters = Compound([Rot(0, 0, 360.0 * i / n) * g_cw for i in range(n)])
        ccw_cutters = Compound([Rot(0, 0, 360.0 * i / n) * g_ccw for i in range(n)])
        raw = (envelope - cw_cutters) - ccw_cutters
        return Part(raw)

    raise ValueError(f"unsupported pattern: {pattern}")


# ---- Closure Builders (Knuckle Thread, 45° Trapezoidal Thread, Twist-Lock Bayonet, Push-Fit) ----

def _make_helical_thread(
    r_base: float,
    depth: float,
    pitch: float,
    turns: float,
    z0: float,
    internal: bool,
    style: str = "knuckle",
    lefthand: bool = False,
) -> Part:
    """Build a support-free helical thread solid (knuckle bead or 45° trapezoidal) with smooth 45° lead-in/out clip."""
    h = pitch * turns
    helix = Helix(pitch=pitch, height=h, radius=r_base, center=(0, 0, z0), lefthand=lefthand)
    embed = 0.35
    sign = -1.0 if internal else 1.0
    x_in = r_base - sign * embed
    x_tip = r_base + sign * depth

    with BuildSketch(Plane.XZ) as sk:
        with BuildLine():
            if style == "knuckle":
                # Smooth semicircular knuckle bead (Container.3mf V4 signature!)
                Line((x_in, z0 - depth), (r_base, z0 - depth))
                ThreePointArc((r_base, z0 - depth), (x_tip, z0), (r_base, z0 + depth))
                Line((r_base, z0 + depth), (x_in, z0 + depth))
                Line((x_in, z0 + depth), (x_in, z0 - depth))
            else:
                # 45 deg FDM trapezoidal thread (flat crest = 0.45 mm, 45 deg flanks -> zero overhangs > 45 deg!)
                half_crest = max(0.22, pitch * 0.10)
                half_root = min(pitch * 0.40, half_crest + depth)
                Polyline(
                    (x_in, z0 - half_root),
                    (r_base, z0 - half_root),
                    (x_tip, z0 - half_crest),
                    (x_tip, z0 + half_crest),
                    (r_base, z0 + half_root),
                    (x_in, z0 + half_root),
                    close=True,
                )
        make_face()

    th = sweep(sk.sketch, path=helix, is_frenet=True)

    # Smooth 45 deg conical clip at top and bottom of thread band so start/end taper gently into wall
    fade = min(depth, 0.85)
    z_bot = z0 - depth - 0.1
    z_top = z0 + h + depth + 0.1
    if not internal:
        r_hi = r_base + depth + 0.5
        r_lo = r_base - embed - 0.5
        pts = [
            (r_lo, z_bot),
            (r_base, z_bot),
            (r_hi, z_bot + fade + 0.5),
            (r_hi, z_top - fade - 0.5),
            (r_base, z_top),
            (r_lo, z_top),
        ]
    else:
        r_hi = r_base + embed + 0.5
        r_lo = r_base - depth - 0.5
        pts = [
            (r_base, z_bot),
            (r_hi, z_bot),
            (r_hi, z_top),
            (r_base, z_top),
            (r_lo, z_top - fade - 0.5),
            (r_lo, z_bot + fade + 0.5),
        ]
    with BuildSketch(Plane.XZ) as sk_clip:
        with BuildLine():
            Polyline(*pts, close=True)
        make_face()
    clip_env = Rot(0, 0, 17.0) * revolve(sk_clip.sketch, axis=Axis.Z)
    return Part(th & clip_env)


def _make_bayonet_body_lugs(dims: DerivedDims, n_lugs: int = 3) -> Part:
    """Create N radial twist-lock lugs on the body neck with 45-degree support-free underside ramps."""
    r_base = dims.r_neck_out
    r_tip = r_base + dims.bead_r
    embed = 0.40
    lug_h = DEFAULT_BAYONET_LUG_H
    ramp_h = dims.bead_r  # 45 deg underside ramp!
    # Place lugs near the top of the neck (leaving 1.2 mm lead-in at neck rim)
    z_top = dims.body_h - 1.2
    z_flat_bot = z_top - lug_h
    z_ramp_bot = z_flat_bot - ramp_h
    arc_deg = 26.0

    # Revolve a 26-degree sector of the lug cross-section around Z
    with BuildSketch(Plane.XZ) as sk:
        with BuildLine():
            Polyline(
                (r_base - embed, z_ramp_bot),
                (r_base, z_ramp_bot),
                (r_tip, z_flat_bot),
                (r_tip, z_top),
                (r_base - embed, z_top),
                close=True,
            )
        make_face()
    single_lug = Rot(0, 0, -arc_deg / 2.0) * revolve(sk.sketch, axis=Axis.Z, revolution_arc=arc_deg)
    lugs = Compound([Rot(0, 0, 360.0 * i / n_lugs) * single_lug for i in range(n_lugs)])
    return Part(lugs)


def _make_bayonet_lid_retainers(dims: DerivedDims, n_lugs: int = 3) -> Part:
    """Create N inward retaining lips + end stops inside the lid skirt (LID PRINT ORIENTATION: ceiling at Z=0).

    When the lid prints upside-down (ceiling at Z=0, open rim at Z=lid_h):
      - Z_print = lid_top_t .. lid_top_t + channel_h is the open circumferential track where body lugs rotate.
      - Above that (toward open rim Z_print = lid_h), retaining lips step INWARD with a 45 deg ramp facing Z=0
        so they print 100% support-free!
      - Entry cutouts (~42 deg wide) let the 26 deg body lugs drop straight in, then twist ~55 deg to lock
        against a positive vertical stop wall!
    """
    r_bore = dims.r_lid_bore
    r_lip_in = dims.r_neck_out + dims.clearance
    embed = 0.40
    # In assembled coordinates, body lug occupies z_body in [body_h - 1.2 - lug_h - ramp_h, body_h - 1.2]
    # Lid ceiling sits at assembled z = shoulder_z + lid_cavity_h = body_h + 0.6.
    # Therefore in lid-print coordinates (z_print = lid_h - (z_asm - shoulder_z)):
    # Wait: lid_top_t is at z_print = 0..lid_top_t; lid cavity runs z_print = lid_top_t .. lid_h.
    # Assembled z = shoulder_z + (lid_h - z_print).
    # Body lug top (z_asm = body_h - 1.2) -> z_print = lid_top_t + 0.6 + 1.2 = lid_top_t + 1.8.
    # Body lug flat bottom (z_asm = body_h - 1.2 - lug_h) -> z_print = lid_top_t + 1.8 + lug_h.
    # Put the retaining lip starting at z_print = lid_top_t + 1.8 + lug_h + 0.35 (clearance) + ramp_h!
    # Wait: the retaining lip's 45 deg print ramp faces Z=0 (ceiling), which means when assembled it
    # gently cams against the body lug's 45 deg underside ramp!
    lug_h = DEFAULT_BAYONET_LUG_H
    ramp_h = max(0.8, r_bore - r_lip_in)
    z_lip_start = dims.lid_h - (dims.body_h - dims.shoulder_z) + 1.2 + lug_h + 0.30
    z_lip_flat = z_lip_start + ramp_h
    z_lip_end = dims.lid_h - 0.8  # leave crisp 0.8 mm lead-in bevel at lid open rim
    if z_lip_flat >= z_lip_end - 0.6:
        z_lip_flat = z_lip_end - 0.6
        z_lip_start = max(dims.lid_h - dims.neck_h + 2.0, z_lip_flat - ramp_h)

    # Sector layout per 120 deg:
    # - Entry slot (open): -21 deg .. +21 deg (42 deg wide -> plenty of clearance for 26 deg lug)
    # - Retaining lip: +21 deg .. +99 deg (78 deg wide)
    # - Positive end-stop rib inside the channel at +91 deg .. +99 deg (8 deg wide) so twist stops cleanly!
    lip_start_deg = 21.0
    lip_arc_deg = 78.0
    stop_start_deg = 91.0
    stop_arc_deg = 8.0

    with BuildSketch(Plane.XZ) as sk_lip:
        with BuildLine():
            Polyline(
                (r_bore, z_lip_start),
                (r_bore + embed, z_lip_start),
                (r_bore + embed, z_lip_end),
                (r_lip_in, z_lip_end),
                (r_lip_in, z_lip_flat),
                close=True,
            )
        make_face()
    single_lip = Rot(0, 0, lip_start_deg) * revolve(sk_lip.sketch, axis=Axis.Z, revolution_arc=lip_arc_deg)

    # End-stop block inside the channel (prints right off the lid ceiling -> zero overhang!)
    z_stop_bot = dims.lid_h - dims.neck_h - 0.6 - 0.2  # embedded into lid ceiling
    with BuildSketch(Plane.XZ) as sk_stop:
        with BuildLine():
            Polyline(
                (r_lip_in, z_stop_bot),
                (r_bore + embed, z_stop_bot),
                (r_bore + embed, z_lip_end),
                (r_lip_in, z_lip_end),
                close=True,
            )
        make_face()
    single_stop = Rot(0, 0, stop_start_deg) * revolve(sk_stop.sketch, axis=Axis.Z, revolution_arc=stop_arc_deg)

    # Subtle tactile click-detent nub inside the retaining channel right before the locked pocket (+56..+60.5 deg)
    detent_r_in = r_bore - DETENT_BUMP
    with BuildSketch(Plane.XZ) as sk_det:
        with BuildLine():
            Polyline(
                (detent_r_in, z_stop_bot),
                (r_bore + embed, z_stop_bot),
                (r_bore + embed, z_lip_start + 0.5),
                (detent_r_in, z_lip_start + 0.5),
                close=True,
            )
        make_face()
    single_detent = Rot(0, 0, 56.0) * revolve(sk_det.sketch, axis=Axis.Z, revolution_arc=4.5)

    parts = []
    for i in range(n_lugs):
        ang = 360.0 * i / n_lugs
        parts.append(Rot(0, 0, ang) * single_lip)
        parts.append(Rot(0, 0, ang) * single_stop)
        parts.append(Rot(0, 0, ang) * single_detent)
    return Part(Compound(parts))


# ---- Jar Body & Lid Builders ----

def build_body(cfg: JarConfig, dims: DerivedDims) -> Part:
    """Build the jar body sitting flat on Z=0 (print orientation)."""
    # 1. Lower patterned exterior shell (Z = 0 .. shoulder_z)
    lower_outer = _apply_outer_pattern(
        cyl_r=dims.r_outer,
        height=dims.shoulder_z,
        pattern=cfg.pattern,
        depth=dims.eff_pattern_depth,
        density=cfg.pattern_density,
        bottom_bevel=dims.base_chamfer,
        top_bevel=0.45,  # crisp subtle bevel at body/lid seam
        scale=cfg.pattern_scale,
    )

    # 2. Smooth cylindrical neck rising from shoulder_z - 0.5 up to body_h (with 45 deg top lead-in bevel)
    neck_lead = 0.6
    with BuildSketch(Plane.XZ) as sk_neck:
        with BuildLine():
            Polyline(
                (0.0, dims.shoulder_z - 0.5),
                (dims.r_neck_out, dims.shoulder_z - 0.5),
                (dims.r_neck_out, dims.body_h - neck_lead),
                (dims.r_neck_out - neck_lead, dims.body_h),
                (0.0, dims.body_h),
                close=True,
            )
        make_face()
    neck_solid = Part(Rot(0, 0, 41.0) * revolve(sk_neck.sketch, axis=Axis.Z))
    # 3. Add external closure feature (threads or bayonet lugs) onto smooth neck FIRST (cleaner B-Rep), then join lower body
    if cfg.closure in ("knuckle", "trapezoidal", "quick_twist"):
        n_starts = 3 if cfg.closure == "quick_twist" else 1
        pitch = cfg.thread_pitch * n_starts
        style = "knuckle" if cfg.closure == "quick_twist" else cfg.closure
        z_band_lo = dims.shoulder_z + dims.bead_r + 0.8
        z_band_hi = dims.body_h - neck_lead - dims.bead_r - 0.6
        avail_h = max(cfg.thread_pitch * 0.95, z_band_hi - z_band_lo)
        turns = min(2.0 / n_starts, max(0.38 if n_starts == 3 else 1.05, avail_h / pitch))
        z_start = z_band_lo + max(0.0, (z_band_hi - z_band_lo) - turns * pitch) * 0.5
        th = _make_helical_thread(
            r_base=dims.r_neck_out,
            depth=dims.bead_r,
            pitch=pitch,
            turns=turns,
            z0=z_start,
            internal=False,
            style=style,
            lefthand=False,
        )
        if n_starts == 3:
            th = Part(Compound([Rot(0, 0, 120.0 * i) * th for i in range(3)]))
        neck_solid = Part(neck_solid + th)
    elif cfg.closure == "twist_lock":
        lugs = _make_bayonet_body_lugs(dims, n_lugs=3)
        neck_solid = Part(neck_solid + lugs)
    solid_body = Part(lower_outer + neck_solid)

    # 4. Carve interior cavity (Container.3mf signature: 45 deg internal step-in toward neck + 45 deg floor corner!)
    floor_chamfer = min(2.0, dims.r_inner * 0.15)
    z_step_top = dims.shoulder_z + 0.2
    z_step_bot = max(cfg.floor_t + floor_chamfer + 0.5, z_step_top - dims.shoulder_drop)
    cav_pts = [
        (0.0, cfg.floor_t),
        (dims.r_inner - floor_chamfer, cfg.floor_t),
        (dims.r_inner, cfg.floor_t + floor_chamfer),
        (dims.r_inner, z_step_bot),
        (dims.r_neck_in, z_step_top),
        (dims.r_neck_in, dims.body_h + 1.0),
        (0.0, dims.body_h + 1.0),
    ]
    with BuildSketch(Plane.XZ) as sk_cav:
        with BuildLine():
            Polyline(*cav_pts, close=True)
        make_face()
    cavity = Part(Rot(0, 0, 53.0) * revolve(sk_cav.sketch, axis=Axis.Z))
    return Part(solid_body - cavity)


def build_lid(cfg: JarConfig, dims: DerivedDims) -> Part:
    """Build the jar lid in PRINT ORIENTATION (top face flat on Z=0, open skirt pointing up to Z=lid_h)."""
    lid_pat = cfg.pattern if cfg.lid_pattern == "match" else cfg.lid_pattern
    lid_top_bevel = dims.base_chamfer if cfg.lid_top != "chamfered" else min(dims.base_chamfer * 1.6, cfg.lid_top_t + 1.2)
    lid_outer = _apply_outer_pattern(
        cyl_r=dims.r_outer,
        height=dims.lid_h,
        pattern=lid_pat,
        depth=dims.eff_pattern_depth,
        density=cfg.pattern_density,
        bottom_bevel=lid_top_bevel,  # Z=0 is lid top -> 45 deg chamfer on bed!
        top_bevel=0.45,              # subtle bevel where lid rim meets body shoulder
        scale=cfg.pattern_scale,
    )

    # Carve lid interior bore (Z = lid_top_t .. lid_h) with 45 deg lead-in at open rim
    rim_lead = 0.6
    cav_pts = [
        (0.0, cfg.lid_top_t),
        (dims.r_lid_bore, cfg.lid_top_t),
        (dims.r_lid_bore, dims.lid_h - rim_lead),
        (dims.r_lid_bore + rim_lead, dims.lid_h),
        (dims.r_lid_bore + rim_lead, dims.lid_h + 1.0),
        (0.0, dims.lid_h + 1.0),
    ]
    with BuildSketch(Plane.XZ) as sk_cav:
        with BuildLine():
            Polyline(*cav_pts, close=True)
        make_face()
    lid_cav = Part(Rot(0, 0, 61.0) * revolve(sk_cav.sketch, axis=Axis.Z))
    lid = Part(lid_outer - lid_cav)

    # Add internal closure feature (threads or bayonet retainers)
    if cfg.closure in ("knuckle", "trapezoidal", "quick_twist"):
        n_starts = 3 if cfg.closure == "quick_twist" else 1
        axial_pitch = cfg.thread_pitch
        lead = axial_pitch * n_starts
        style = "knuckle" if cfg.closure == "quick_twist" else cfg.closure
        neck_lead = 0.6
        z_band_lo = dims.shoulder_z + dims.bead_r + 0.8
        z_band_hi = dims.body_h - neck_lead - dims.bead_r - 0.6
        avail_h = max(axial_pitch * 0.95, z_band_hi - z_band_lo)
        turns = min(2.0 / n_starts, max(0.38 if n_starts == 3 else 1.05, avail_h / lead))
        z_body_start = z_band_lo + max(0.0, (z_band_hi - z_band_lo) - turns * lead) * 0.5
        z_min_ok = cfg.lid_top_t + dims.bead_r + 0.35
        z_max_ok = dims.lid_h - turns * lead - dims.bead_r - 0.75
        target_mid = (z_min_ok + z_max_ok) / 2.0
        k_best = round(((dims.assembled_h - target_mid - z_body_start) / axial_pitch) - 0.5)
        z_print_start = dims.assembled_h - (z_body_start + (k_best + 0.5) * axial_pitch)
        if z_print_start < z_min_ok:
            k_best -= 1
            z_print_start = dims.assembled_h - (z_body_start + (k_best + 0.5) * axial_pitch)
        if z_print_start + turns * lead > dims.lid_h - dims.bead_r - 0.25:
            turns = max(0.30 if n_starts == 3 else 0.85, (dims.lid_h - dims.bead_r - 0.25 - z_print_start) / lead)

        th_in = _make_helical_thread(
            r_base=dims.r_lid_bore,
            depth=dims.bead_r,
            pitch=lead,
            turns=turns,
            z0=z_print_start,
            internal=True,
            style=style,
            lefthand=False,
        )
        if n_starts == 3:
            th_in = Part(Compound([Rot(0, 0, 120.0 * i) * th_in for i in range(3)]))
        lid = Part(lid + th_in)
    elif cfg.closure == "twist_lock":
        retainers = _make_bayonet_lid_retainers(dims, n_lugs=3)
        lid = Part(lid + retainers)

    # Optional stackable top recess (on Z=0 face -> mates with bottom chamfer of another jar of same OD!)
    # Print note: shallow 0.8 mm recess with 45 deg walls prints cleanly as a tiny recessed ring or bridge,
    # Wait: on Z=0 bed face, a large central recess would need bridging on layer 5!
    # Instead, make a crisp 0.8 mm recessed ANNULAR GROOVE? No — even cleaner & zero-bridge:
    # A shallow 0.64 mm (4 layers) flat-bottomed recess ONLY 0.64 mm deep? Wait: a wide circular ceiling at z=0.64 mm
    # over the build plate would be a huge unsupported bridge!
    # FDM RULE CHECK! Look what we just caught before printing:
    # If the lid prints top-down on Z=0, a recessed top face on Z=0 creates a huge flat overhang!
    # How do you make a stackable lid 100% support-free when printed top-down?
    # -> Put a subtle 0.6 mm wide V-groove / chamfered alignment ring OR print a recessed 45° ring groove
    #    ONLY 1.6 mm wide (tiny 1.6 mm bridge!) matching the bottom chamfer edge of the stacked jar!
    if cfg.lid_top == "stackable":
        r_ring = dims.r_outer - dims.base_chamfer - 0.6
        if r_ring > 6.0:
            # 1.2 mm wide, 0.64 mm deep 45 deg V-groove ring on Z=0: zero bridging (45 deg roof!)
            # and visually frames the top + nests a matching jar base!
            v_d = 0.64
            with BuildSketch(Plane.XZ) as sk_ring:
                with BuildLine():
                    Polyline(
                        (r_ring - v_d, -0.05),
                        (r_ring + v_d, -0.05),
                        (r_ring, v_d),
                        close=True,
                    )
                make_face()
            groove = Part(Rot(0, 0, 19.0) * revolve(sk_ring.sketch, axis=Axis.Z))
            lid = Part(lid - groove)

    # Optional debossed label text on lid top (Z=0 face, 0.48 mm = 3 layers deep -> clean crisp 1st-layer inset!)
    label = (cfg.lid_text or "").strip()
    if label:
        max_w = (dims.r_outer - dims.base_chamfer - 3.0) * 1.55
        font_sz = max(4.5, min(11.0, max_w / max(len(label) * 0.62, 1.0)))
        # Mirror horizontally because Z=0 is viewed from underneath (lid flipped upright after printing!)
        with BuildSketch(Plane.XY) as sk_txt:
            Text(label, font_size=font_sz, font_style=FontStyle.BOLD, align=(Align.CENTER, Align.CENTER))
        txt_solid = Part(extrude(sk_txt.sketch, DEFAULT_TEXT_DEPTH))
        # Mirror along X so reading from top after flipping lid is right-reading
        txt_solid = Part(txt_solid.mirror(Plane.YZ))
        lid = Part(lid - txt_solid)

    return lid


# ---- Optional Removable Inserts (all drop cleanly through neck with FIT_SLIDE clearance) ----

def build_insert(cfg: JarConfig, dims: DerivedDims) -> Part | None:
    """Build the selected removable insert sitting flat on Z=0, guaranteed to clear body and lid."""
    if cfg.insert_type == "none":
        return None

    r_out = dims.insert_r
    h_max = dims.insert_h
    w = DEFAULT_INSERT_WALL  # wall(3) = 1.26 mm

    if cfg.insert_type in ("radial_dividers", "pill_7day"):
        # Removable wedge divider sleeve (2/3/4/6-way or 7-day pill carousel) with center pull stem
        h = round(min(h_max, max(12.0, h_max * (0.72 if cfg.insert_type == "pill_7day" else 0.88))), 2)
        n = 7 if cfg.insert_type == "pill_7day" else cfg.divider_count
        # Outer thin retaining ring at bottom (4 mm tall) + thin floor ring + N radial walls + center hub
        hub_r = max(3.2, min(5.0, r_out * 0.22))
        ring_h = min(5.0, h * 0.35)
        outer_ring = (
            Cylinder(r_out, ring_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
            - Cylinder(max(hub_r + 1.0, r_out - w), ring_h + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        )
        # Center pull hub slightly taller (still <= h_max - 0.5) with finger grip notch
        hub_h = min(h_max - 0.5, h + 2.0)
        hub = Cylinder(hub_r, hub_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # Bottom floor disc (1.2 mm thick) so small items stay inside the sleeve when lifted out
        floor_disc = Cylinder(r_out, 1.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # Radial divider vanes
        vane_len = r_out - 0.1
        vane = Pos(vane_len / 2.0, 0, 0) * Box(vane_len, w, h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        vanes = Compound([Rot(0, 0, 360.0 * i / n) * vane for i in range(n)])
        # Clip to r_out cylinder cleanly
        clip = Cylinder(r_out, hub_h + 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        ins = Part((outer_ring + hub + floor_disc + vanes) & clip)
        return _safe_bottom_chamfer(ins, BOTTOM_CHAMFER)

    if cfg.insert_type == "lift_tray":
        # Shallow upper lift-out sorting tray with 3 slender legs resting on jar floor + center pull knob
        tray_h = round(min(cfg.tray_depth, max(8.0, h_max * 0.45)), 2)
        leg_h = round(max(0.0, h_max - tray_h - 1.5), 2)
        # Tray cup sits at Z = 0 in print orientation? Wait: if it has legs underneath, printing upright would overhang the tray bottom!
        # FDM-FIRST DESIGN: Make the lift_tray a clean flat-bottomed nesting cup sitting at Z=0
        # (with a bottom-facing step or flat base + center pull post) so it prints 100% support-free!
        # To keep it elevated in tall jars, it has a clean 45 deg flared upper rim that hooks onto the jar neck?
        # Wait: neck opening IS r_neck_in, so the tray drops inside. If you want a shallow lift-out cup that prints
        # flat on Z=0 with zero support: cup floor at Z=0, side walls up to tray_h, center finger-pull stem rising
        # up to h_max - 1.5 so you can grab it right from the top of the jar!
        cup_outer = Cylinder(r_out, tray_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        cup_inner = Pos(0, 0, 1.6) * Cylinder(max(4.0, r_out - w), tray_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        stem_h = round(min(h_max - 0.8, max(tray_h + 4.0, h_max * 0.82)), 2)
        stem_r = max(3.0, min(4.8, r_out * 0.16))
        # Tapered pull knob at top of stem (45 deg flare -> support-free!)
        with BuildSketch(Plane.XZ) as sk_stem:
            with BuildLine():
                Polyline(
                    (0.0, 0.0),
                    (stem_r + 1.2, 0.0),
                    (stem_r, 1.5),
                    (stem_r, stem_h - 3.0),
                    (stem_r + 1.6, stem_h - 1.4),
                    (stem_r + 1.6, stem_h),
                    (0.0, stem_h),
                    close=True,
                )
            make_face()
        stem = Part(revolve(sk_stem.sketch, axis=Axis.Z))
        ins = Part((cup_outer - cup_inner) + stem)
        return _safe_bottom_chamfer(ins, BOTTOM_CHAMFER)

    if cfg.insert_type == "pad_dispenser":
        # Lift-out cotton pad / swab cradle: open C-wall sleeve with two wide thumb slots so you can lift & pinch pads!
        h = round(min(h_max - 1.0, max(16.0, h_max * 0.92)), 2)
        floor_t = 1.6
        outer = Cylinder(r_out, h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        inner = Pos(0, 0, floor_t) * Cylinder(max(5.0, r_out - w), h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        sleeve = outer - inner
        # Cut two opposing thumb-access U-slots (45% of diameter wide, down to floor_t + 4 mm)
        slot_w = max(12.0, min(26.0, r_out * 0.85))
        slot_z0 = floor_t + 4.0
        slot_box = Pos(0, 0, slot_z0) * Box(
            r_out * 2.4, slot_w, h - slot_z0 + 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        # Round bottom of slot with 45 deg chamfer? Wait: vertical U-slot open at top has a flat horizontal bottom
        # which prints cleanly right off the solid lower ring -> 100% support-free!
        ins = Part(sleeve - slot_box)
        return _safe_bottom_chamfer(ins, BOTTOM_CHAMFER)

    if cfg.insert_type == "desiccant_floor":
        # Perforated false bottom / desiccant tray (12 mm tall chamber for silica gel beads + vented lid screen)
        # Prints upside-down? Even better: flat perforated disc on Z=0 with downward-pointing skirt ribs printed UPWARD,
        # so you drop it in skirt-down to create a 10 mm silica gel chamber underneath!
        chamber_h = round(min(12.0, h_max * 0.35), 2)
        disc_t = 1.8
        # Print orientation: perforated top disc flat on Z=0, legs/skirt ring pointing +Z (zero overhangs!)
        disc = Cylinder(r_out, disc_t, align=(Align.CENTER, Align.CENTER, Align.MIN))
        skirt = (
            Cylinder(r_out, chamber_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
            - Cylinder(max(4.0, r_out - w), chamber_h + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        )
        # Cut 3 vent arches? No, keep solid skirt + perforated disc on Z=0 with clean 2.2 mm vertical vent holes!
        vent_d = hole_d(2.0)  # keeps standard 2-4 mm silica beads contained!
        holes = [Cylinder(vent_d / 2.0, disc_t + 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN))]
        for ring_r in [5.5, 11.0, 16.5, 22.0, 27.5]:
            if ring_r + vent_d < r_out - w - 1.2:
                cnt = max(6, int(round(2 * math.pi * ring_r / 5.5)))
                for i in range(cnt):
                    ang = 2 * math.pi * i / cnt
                    holes.append(
                        Pos(ring_r * math.cos(ang), ring_r * math.sin(ang), -0.2)
                        * Cylinder(vent_d / 2.0, disc_t + 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
                    )
        ins = Part((disc + skirt) - Compound(holes))
        return _safe_bottom_chamfer(ins, BOTTOM_CHAMFER)

    if cfg.insert_type == "battery_grid":
        # Cylindrical battery organizer insert (hex-packed AA or AAA bores with FIT_SLIDE clearance!)
        cell_d = AA_CELL_D if cfg.battery_size == "AA" else AAA_CELL_D
        bore_r = (cell_d + 2.0 * FIT_SLIDE) / 2.0
        grid_h = round(min(h_max - 2.0, 26.0 if cfg.battery_size == "AA" else 22.0), 2)
        pitch_c = 2.0 * bore_r + wall(3)  # 3-perimeter web between adjacent cells

        # Compute hex-grid cell centers that fit inside r_out - wall(3)
        max_c_r = r_out - bore_r - wall(3)
        centers = []
        if max_c_r >= 0.0:
            # Try center cell + rings
            for q in range(-4, 5):
                for r in range(-4, 5):
                    cx = pitch_c * (q + r * 0.5)
                    cy = pitch_c * (r * math.sqrt(3.0) / 2.0)
                    if math.hypot(cx, cy) <= max_c_r + 0.05:
                        centers.append((cx, cy))
        if not centers:
            # Fallback single center cell if jar is tiny
            if r_out >= bore_r + 1.0:
                centers.append((0.0, 0.0))
        base = Cylinder(r_out, grid_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        if centers:
            cutters = Compound([
                Pos(cx, cy, 1.6) * Cylinder(bore_r, grid_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
                for cx, cy in centers
            ])
            ins = Part(base - cutters)
        else:
            ins = Part(base)
        return _safe_bottom_chamfer(ins, BOTTOM_CHAMFER)

    if cfg.insert_type == "sd_caddy":
        # Dedicated vertical slot block for full-size SD + microSD cards (with FIT_SLIDE clearance)
        block_h = round(min(h_max - 4.0, 20.0), 2)
        base = Cylinder(r_out, block_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        sd_w = SD_CARD_W + 2.0 * FIT_SLIDE
        sd_t = SD_CARD_T + 2.0 * FIT_SLIDE
        msd_w = MICROSD_W + 2.0 * FIT_SLIDE
        msd_t = MICROSD_T + 2.0 * FIT_SLIDE
        cutters = []
        if r_out >= sd_w / 2.0 + wall(3):
            for y_off in [3.5, 9.0, 14.5]:
                half_chord = math.sqrt(max(0.0, (r_out - wall(3)) ** 2 - (y_off + sd_t / 2.0) ** 2))
                if half_chord >= sd_w / 2.0:
                    cutters.append(Pos(0, y_off, 2.0) * Box(sd_w, sd_t, block_h, align=(Align.CENTER, Align.CENTER, Align.MIN)))
        for y_off in [-3.5, -7.5, -11.5, -15.5]:
            half_chord = math.sqrt(max(0.0, (r_out - wall(3)) ** 2 - (abs(y_off) + msd_t / 2.0) ** 2))
            if half_chord >= msd_w + 1.5:
                for x_off in (-msd_w * 0.58, msd_w * 0.58):
                    cutters.append(Pos(x_off, y_off, 2.0) * Box(msd_w, msd_t, block_h, align=(Align.CENTER, Align.CENTER, Align.MIN)))
            elif half_chord >= msd_w / 2.0:
                cutters.append(Pos(0, y_off, 2.0) * Box(msd_w, msd_t, block_h, align=(Align.CENTER, Align.CENTER, Align.MIN)))
        ins = Part(base - Compound(cutters)) if cutters else Part(base)
        return _safe_bottom_chamfer(ins, BOTTOM_CHAMFER)

    if cfg.insert_type == "coin_tubes":
        # US Quarter (24.26 mm + FIT_SLIDE) stacked coin wells fitted inside jar ID
        bore_r = (US_QUARTER_D + 2.0 * FIT_SLIDE) / 2.0
        tube_h = round(min(h_max - 2.0, max(18.0, h_max * 0.78)), 2)
        base = Cylinder(r_out, tube_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        centers = []
        if r_out >= 2.0 * bore_r + 2.0 * wall(3):
            n_t = 3 if r_out >= bore_r * 2.18 + wall(3) else 2
            cr = (bore_r + wall(3) * 0.6) / math.sin(math.pi / n_t) if n_t == 3 else (bore_r + wall(3) * 0.6)
            if cr + bore_r + wall(3) <= r_out + 0.1:
                centers = [(cr * math.cos(2 * math.pi * i / n_t), cr * math.sin(2 * math.pi * i / n_t)) for i in range(n_t)]
        if not centers and r_out >= bore_r + 1.2:
            centers = [(0.0, 0.0)]
        if centers:
            cutters = Compound([
                Pos(cx, cy, 1.8) * Cylinder(bore_r, tube_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
                for cx, cy in centers
            ])
            ins = Part(base - cutters)
        else:
            ins = Part(base)
        return _safe_bottom_chamfer(ins, BOTTOM_CHAMFER)

    raise ValueError(f"unsupported insert_type: {cfg.insert_type}")


def _safe_bottom_chamfer(part: Part, size: float = BOTTOM_CHAMFER) -> Part:
    """Apply 45 deg chamfer to outer perimeter bottom edge if cleanly chamferable, else return part."""
    try:
        from common import bottom_chamfer
        return bottom_chamfer(part, size=size)
    except Exception:
        return part


# ---- Fast Fit-Test Coupon (5 mm closure ring pair on Z=0) ----

def build_fit_coupon(cfg: JarConfig, dims: DerivedDims, body: Part, lid: Part) -> Part:
    """Build a fast 5 mm mating-interface test ring pair (neck ring + lid ring side-by-side on Z=0).

    Uses the exact closure geometry (threads / bayonet / push-fit) on clean smooth rings so it prints
    in ~8 min (< 6 g filament) and builds in < 0.2 s without slicing complex outer knurls.
    """
    coupon_h = 5.0
    # Body neck test ring: exact r_neck_in .. r_neck_out, 5 mm tall
    b_ring = (
        Rot(0, 0, 41.0) * Cylinder(dims.r_neck_out, coupon_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        - Rot(0, 0, 53.0) * Cylinder(dims.r_neck_in, coupon_h + 0.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )
    # Lid bore test ring: exact r_lid_bore .. r_outer, 5 mm tall
    l_ring = (
        Rot(0, 0, 29.0) * Cylinder(dims.r_outer, coupon_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        - Rot(0, 0, 61.0) * Cylinder(dims.r_lid_bore, coupon_h + 0.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )

    if cfg.closure in ("knuckle", "trapezoidal", "quick_twist"):
        n_starts = 3 if cfg.closure == "quick_twist" else 1
        lead = cfg.thread_pitch * n_starts
        style = "knuckle" if cfg.closure == "quick_twist" else cfg.closure
        avail = max(1.6, coupon_h - 2.0 * dims.bead_r - 0.6)
        turns = min(0.95 / n_starts, max(0.28 if n_starts == 3 else 0.55, avail / lead))
        z0 = (coupon_h - turns * lead) / 2.0
        th_m = _make_helical_thread(
            r_base=dims.r_neck_out,
            depth=dims.bead_r,
            pitch=lead,
            turns=turns,
            z0=z0,
            internal=False,
            style=style,
        )
        th_f = _make_helical_thread(
            r_base=dims.r_lid_bore,
            depth=dims.bead_r,
            pitch=lead,
            turns=turns,
            z0=z0,
            internal=True,
            style=style,
        )
        if n_starts == 3:
            th_m = Part(Compound([Rot(0, 0, 120.0 * i) * th_m for i in range(3)]))
            th_f = Part(Compound([Rot(0, 0, 120.0 * i) * th_f for i in range(3)]))
        clip = Pos(0, 0, 0.0) * Box(
            2 * dims.r_outer + 10.0,
            2 * dims.r_outer + 10.0,
            coupon_h,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        b_ring = Part((b_ring + th_m) & clip)
        l_ring = Part((l_ring + th_f) & clip)
    elif cfg.closure == "twist_lock":
        # Slice the active 5 mm bayonet zone directly from the smooth neck/lid
        z_lug_top = dims.body_h - 1.2
        z_b0 = max(dims.shoulder_z, z_lug_top - coupon_h + 0.3)
        pad = dims.r_outer + 5.0
        b_slab = Pos(0, 0, z_b0) * Box(2 * pad, 2 * pad, coupon_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        b_ring = Part(Pos(0, 0, -z_b0) * (body & b_slab))
        # Build clean smooth-outer lid ring with exact bayonet retainers
        smooth_cfg = JarConfig(**{**asdict(cfg), "pattern": "smooth", "lid_pattern": "smooth", "lid_text": ""})
        smooth_lid = build_lid(smooth_cfg, dims)
        z_l0 = max(cfg.lid_top_t, dims.lid_h - coupon_h)
        l_slab = Pos(0, 0, z_l0) * Box(2 * pad, 2 * pad, coupon_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        l_ring = Part(Pos(0, 0, -z_l0) * (smooth_lid & l_slab))

    b_ring = _safe_bottom_chamfer(Part(b_ring), BOTTOM_CHAMFER)
    l_ring = _safe_bottom_chamfer(Part(l_ring), BOTTOM_CHAMFER)
    gap = 8.0
    offset_x = dims.r_outer + gap / 2.0
    return Part(Compound([Pos(-offset_x, 0, 0) * b_ring, Pos(offset_x, 0, 0) * l_ring]))


# ---- Public Entry Points (`build_jar`, `build`, `verify`) ----

def build_jar(cfg: JarConfig) -> tuple[dict[str, Part], DerivedDims]:
    """Build all parts for the given JarConfig (print-oriented, Z=0 on build plate)."""
    dims = derive_dims(cfg)
    body = build_body(cfg, dims)
    lid = build_lid(cfg, dims)
    parts: dict[str, Part] = {
        "jar_body": body,
        "jar_lid": lid,
    }
    insert = build_insert(cfg, dims)
    if insert is not None:
        parts["jar_insert"] = insert
    if cfg.include_coupon:
        parts["jar_fit_coupon"] = build_fit_coupon(cfg, dims, body, lid)
    return parts, dims


def estimate_stats(cfg: JarConfig, parts: dict[str, Part], dims: DerivedDims) -> dict:
    """Compute volume, estimated PLA/PETG mass (15% gyroid + 3 walls heuristic), and X2D bed check."""
    # Wall+floor+lid shells are mostly solid; ~0.88 effective fill factor for thin-walled jars
    density_g_cm3 = 1.24  # PLA/PETG nominal
    part_stats = {}
    total_vol_mm3 = 0.0
    oversize = False
    for name, shp in parts.items():
        bb = shp.bounding_box()
        vol = float(shp.volume)
        total_vol_mm3 += vol
        part_oversize = any(d > b for d, b in zip((bb.size.X, bb.size.Y, bb.size.Z), BED))
        oversize = oversize or part_oversize
        part_stats[name] = {
            "bbox_mm": [round(bb.size.X, 2), round(bb.size.Y, 2), round(bb.size.Z, 2)],
            "volume_cm3": round(vol / 1000.0, 2),
            "est_grams": round((vol / 1000.0) * density_g_cm3 * 0.90, 1),
            "is_valid": bool(shp.is_valid),
        }
    inner_vol_ml = math.pi * (dims.r_inner ** 2) * cfg.inner_h / 1000.0
    return {
        "outer_d_mm": round(2.0 * dims.r_outer, 2),
        "inner_d_mm": round(cfg.inner_d, 2),
        "neck_opening_mm": round(2.0 * dims.r_neck_in, 2),
        "assembled_h_mm": dims.assembled_h,
        "body_h_mm": dims.body_h,
        "lid_h_mm": dims.lid_h,
        "wall_t_mm": dims.wall_t,
        "clearance_mm": dims.clearance,
        "inner_volume_ml": round(inner_vol_ml, 1),
        "total_est_grams": round((total_vol_mm3 / 1000.0) * density_g_cm3 * 0.90, 1),
        "fits_x2d_bed": not oversize,
        "parts": part_stats,
    }


def _default_config() -> JarConfig:
    """Default configuration built during `make check` / `tools/build.py`."""
    return JarConfig.from_preset("v4_pocket", include_coupon=True)


def build() -> dict[str, Part]:
    """Standard repo build hook for `tools/build.py` and `verify_part.py`."""
    parts, _ = build_jar(_default_config())
    return parts


def verify(cfg: JarConfig | None = None) -> None:
    """Programmatic B-Rep validity, zero-collision assembly, clearance, and X2D envelope verification."""
    cfg = cfg or _default_config()
    parts, dims = build_jar(cfg)

    for name, shp in parts.items():
        assert shp.is_valid, f"{name} is not a valid B-Rep solid"
        assert shp.volume > 0, f"{name} has zero volume"
        bb = shp.bounding_box()
        assert bb.min.Z >= -0.05 and bb.min.Z <= 0.05, f"{name} not resting on Z=0 (min.Z={bb.min.Z:.3f})"
        for axis_name, dim, limit in zip(("X", "Y", "Z"), (bb.size.X, bb.size.Y, bb.size.Z), BED):
            assert dim <= limit, f"{name} exceeds X2D bed {axis_name}: {dim:.1f} > {limit}"

    body = parts["jar_body"]
    lid = parts["jar_lid"]

    # Assemble lid right-side up onto body shoulder (rotate 180 deg about X, shift Z to assembled_h)
    # Note: add tiny 0.05 mm axial lift off shoulder seat so face-touching seat isn't counted as interference
    lid_assembled = Pos(0, 0, dims.assembled_h + 0.05) * Rot(180, 0, 0) * lid
    # For twist_lock, verify BOTH entry alignment (0 deg) and locked alignment (60 deg)!
    if cfg.closure == "twist_lock":
        # Entry alignment: body lugs are at 0, 120, 240 deg; lid entry slots are at -21..+21 deg -> aligns at 0 deg!
        inter_entry = body & lid_assembled
        assert inter_entry.volume < 0.05, f"twist_lock entry collision: {inter_entry.volume:.3f} mm^3"
        # Locked alignment: rotate lid by -60 deg so lugs sit inside channel behind retaining lips
        lid_locked = Rot(0, 0, -60.0) * lid_assembled
        inter_lock = body & lid_locked
        assert inter_lock.volume < 0.05, f"twist_lock locked collision: {inter_lock.volume:.3f} mm^3"
    else:
        inter = body & lid_assembled
        assert inter.volume < 0.05, f"body/lid assembled collision: {inter.volume:.3f} mm^3"

    # If an insert is present, verify zero collision inside the assembled jar!
    if "jar_insert" in parts:
        ins = Pos(0, 0, cfg.floor_t + 0.05) * parts["jar_insert"]
        inter_b = body & ins
        inter_l = lid_assembled & ins
        assert inter_b.volume < 0.05, f"insert/body collision: {inter_b.volume:.3f} mm^3"
        assert inter_l.volume < 0.05, f"insert/lid collision: {inter_l.volume:.3f} mm^3"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build parametric jar STEP/STL/Bambu 3MF (via flags or --config JSON from index.html).")
    ap.add_argument("--config", type=Path, default=None, help="Path to config.json saved from index.html")
    ap.add_argument("--preset", choices=sorted(PRESETS.keys()), default="v4_pocket")
    ap.add_argument("--inner-d", type=float, default=None)
    ap.add_argument("--inner-h", type=float, default=None)
    ap.add_argument("--wall-perims", type=int, default=None)
    ap.add_argument("--closure", choices=list(VALID_CLOSURES), default=None)
    ap.add_argument("--fit-tier", choices=list(CLEARANCE_TIERS.keys()), default=None)
    ap.add_argument("--pattern", choices=list(VALID_PATTERNS), default=None)
    ap.add_argument("--lid-pattern", choices=["match", *VALID_PATTERNS], default=None)
    ap.add_argument("--pattern-depth", type=float, default=None)
    ap.add_argument("--pattern-scale", type=float, default=None)
    ap.add_argument("--insert", dest="insert_type", choices=list(VALID_INSERTS), default=None)
    ap.add_argument("--dividers", dest="divider_count", type=int, choices=[2, 3, 4, 6], default=None)
    ap.add_argument("--lid-top", choices=["flat", "stackable", "chamfered"], default=None)
    ap.add_argument("--lid-text", type=str, default=None)
    ap.add_argument("--coupon", dest="include_coupon", action="store_true")
    ap.add_argument("--export-3mf", action="store_true", help="Also write a Bambu Studio X2D 0.16mm .3mf")
    ap.add_argument("--filament-mode", choices=["single", "dual"], default=None)
    ap.add_argument("--filament-1", type=str, default=None)
    ap.add_argument("--filament-2", type=str, default=None)
    ap.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent / "build")
    a = ap.parse_args(argv)

    raw_json = {}
    if a.config is not None:
        raw_json = json.loads(a.config.read_text())
        cfg = JarConfig.from_json_dict(raw_json)
        for k in ("inner_d", "inner_h", "wall_perims", "closure", "fit_tier", "pattern", "lid_pattern",
                  "pattern_depth", "pattern_scale", "insert_type", "divider_count", "lid_top", "lid_text"):
            val = getattr(a, k)
            if val is not None:
                setattr(cfg, k, val)
        if a.include_coupon:
            cfg.include_coupon = True
        cfg.validate()
    else:
        cfg = JarConfig.from_preset(
            a.preset,
            inner_d=a.inner_d,
            inner_h=a.inner_h,
            wall_perims=a.wall_perims,
            closure=a.closure,
            fit_tier=a.fit_tier,
            pattern=a.pattern,
            lid_pattern=a.lid_pattern,
            pattern_depth=a.pattern_depth,
            pattern_scale=a.pattern_scale,
            insert_type=a.insert_type,
            divider_count=a.divider_count,
            lid_top=a.lid_top,
            lid_text=a.lid_text,
            include_coupon=a.include_coupon,
        )

    parts, dims = build_jar(cfg)
    verify(cfg)
    stats = estimate_stats(cfg, parts, dims)

    a.out_dir.mkdir(parents=True, exist_ok=True)
    for name, shp in parts.items():
        export_step(shp, str(a.out_dir / f"{name}.step"))
        export_stl(shp, str(a.out_dir / f"{name}.stl"))
    print(json.dumps(stats, indent=2))

    if a.export_3mf:
        from export_3mf import export_bambu_3mf
        slicing_j = raw_json.get("slicing") or {}
        pc_j = raw_json.get("partColors") or {}
        part_slots = {
            "jar_body": int(pc_j.get("body", 1)),
            "jar_lid": int(pc_j.get("lid", 1)),
            "jar_insert": int(pc_j.get("insert", 1)),
            "jar_fit_coupon": int(pc_j.get("body", 1)),
        }
        inferred_dual = len({part_slots[p] for p in parts if p in part_slots}) > 1
        fil_mode = a.filament_mode or ("dual" if inferred_dual else "single")
        out_3mf = a.out_dir / f"jar_{cfg.preset}_{int(round(cfg.inner_d))}x{int(round(cfg.inner_h))}_{cfg.closure}_{cfg.pattern}.3mf"
        export_bambu_3mf(
            parts=parts,
            out_path=out_3mf,
            filament_mode=fil_mode,
            filament_1=a.filament_1 or slicing_j.get("filament_1", "Bambu PLA Basic @BBL X2D 0.4 nozzle"),
            filament_2=a.filament_2 or slicing_j.get("filament_2", "Bambu PLA Matte @BBL X2D 0.4 nozzle"),
            color_1=slicing_j.get("color_1"),
            color_2=slicing_j.get("color_2"),
            part_extruders=part_slots if pc_j else None,
            plate_layout=slicing_j.get("plate_layout", "single"),
            layer_height=float(slicing_j.get("layer_height", 0.16)),
            wall_loops=int(slicing_j.get("wall_loops", 3)),
            infill_pct=int(slicing_j.get("infill_pct", 15)),
            seam_position=str(slicing_j.get("seam_position", "aligned")),
        )
        print(f"Exported Bambu Studio X2D 3MF -> {out_3mf}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
