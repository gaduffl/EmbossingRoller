"""Parametric rotary embossing tool for round gold labels on a roll.

Run:  python3 build.py            -> writes STL files to ../stl
      python3 build.py --no-text  -> logo without the two text lines

All dimensions in millimetres.  See README.md for the meaning of every value.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
from manifold3d import Manifold, CrossSection, OpType
from shapely import affinity
from shapely.geometry import Polygon

from logo import load_logo, geom_to_contours
from gears import involute_gear

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- labels / web
LABEL_PITCH = 482.5 / 9   # centre-to-centre distance of two labels (measured: label 1 -> 10 = 482.5 mm)
LABEL_INNER_D = 46.0      # label diameter at the base of the teeth
WEB_WIDTH = 54.0          # width of the carrier (liner)
WEB_THICKNESS = 0.20      # label + adhesive + liner
LOGOS_PER_TURN = 2        # logos around the roller -> roller circumference = 2 x pitch
PITCH_CORRECTION = 1.000  # scale after a test run (see README "Calibration")

# ---------------------------------------------------------------- logo / relief
LOGO_SVG = ROOT / "logo" / "praegestempel.svg"
LOGO_DIAMETER = 42.0      # outer diameter of the logo ring on the label
LOGO_ROTATION = 0.0       # extra rotation of the logo on the label (deg, CCW seen on gold side)
TEXT_BOOST = 0.05         # thickens text strokes per side (0.29 -> ~0.39 mm, two 0.2 mm nozzle lines)
RELIEF_HEIGHT = 0.60      # height of the raised logo on the male roller
RELIEF_TAPER = 0.12       # male relief is this much wider at its base (draft)
FEMALE_CLEARANCE = 0.05   # extra gap around the relief in the female, on top of web thickness
FEMALE_EXTRA_DEPTH = 0.20 # female recess is this much deeper than the relief

# ---------------------------------------------------------------- mechanics
FACE_LENGTH = 58.0        # working face of each roller (web 54 + 2 x 2)
NECK_LENGTH = 2.0
GEAR_WIDTH = 8.0
GEAR_TEETH = 24
GEAR_BACKLASH = 0.25
ROD_HOLE = 8.4            # M8 threaded rod
NUT_AF = 13.3             # M8 nut across flats (+clearance)
NUT_DEPTH = 7.0
BEARING_D = 22.2          # 608 bearing pocket
BEARING_W = 7.2
END_GAP = 8.0             # space between roller end and wall
WALL = 12.0               # wall thickness
BASE_T = 6.0              # base plate thickness
Z_LOWER = 65.0            # height of the lower (male) roller axis (crank clearance)
CRANK_RADIUS = 35.0

SEG = 512                 # circle resolution for rollers

# derived ---------------------------------------------------------------------
R_EFF = LOGOS_PER_TURN * LABEL_PITCH * PITCH_CORRECTION / (2 * math.pi)  # web / gear pitch radius
R_BASE = R_EFF - WEB_THICKNESS / 2      # male base surface = female surface
CENTER_DIST = 2 * R_EFF
GEAR_MODULE = CENTER_DIST / GEAR_TEETH
ROLLER_LEN = FACE_LENGTH + NECK_LENGTH + GEAR_WIDTH
FACE_CENTER = FACE_LENGTH / 2           # logo centre along the roller (roller-local x)
NECK_R = CENTER_DIST - (R_EFF + GEAR_MODULE) - 0.6
Z_UPPER = Z_LOWER + CENTER_DIST
INNER_W = ROLLER_LEN + 2 * END_GAP      # between the walls
X0 = END_GAP                            # roller left end in frame coordinates


# ============================================================ helpers
def cs_from_geom(geom) -> CrossSection:
    return CrossSection(geom_to_contours(geom))


def cyl_x(r, x0, x1, seg=SEG):
    """Cylinder along +X from x0 to x1."""
    return Manifold.cylinder(x1 - x0, r, quality=seg).rotate((0, 90, 0)).translate((x0, 0, 0))


def hex_prism_x(af, x0, x1):
    r = af / math.sqrt(3)
    pts = [(r * math.cos(math.radians(30 + 60 * i)), r * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
    return Manifold.extrude(CrossSection([np.array(pts)]), x1 - x0).rotate((0, 90, 0)).translate((x0, 0, 0))


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def union(parts):
    parts = [p for p in parts if p is not None]
    return Manifold.batch_boolean(parts, OpType.Add)


def wrap_top(geom, r0, r1):
    """Extrude a 2D shape given in (x, s) [s = arc length on the web] from radius
    r0 to r1 and wrap it around the X axis so that s=0 sits on top (+Z)."""
    cs = cs_from_geom(geom)
    flat = Manifold.extrude(cs, r1 - r0).translate((0, 0, r0)).refine_to_length(1.5)

    def f(p):
        x, s, r = p[:, 0], p[:, 1], p[:, 2]
        a = s / R_EFF
        return np.stack([x, r * np.sin(a), r * np.cos(a)], axis=1)

    return flat.warp_batch(f)


# ============================================================ logo
def logo_on_web(include_text=True):
    """Logo in web coordinates: x along the roller axis (roller-local), s along
    the web travel direction at the nip.  The logo's 'up' points upstream
    (towards the supply roll) and it reads correctly on the gold side."""
    lg = load_logo(LOGO_SVG, LOGO_DIAMETER)
    g = lg.combined(text_boost=TEXT_BOOST, include_text=include_text)
    if LOGO_ROTATION:
        g = affinity.rotate(g, LOGO_ROTATION, origin=(0, 0))
    # (u, v) -> (x, s) = (FACE_CENTER - u, -v): 180 deg rotation, no mirror
    g = affinity.affine_transform(g, [-1, 0, 0, -1, FACE_CENTER, 0])
    return g.buffer(0)


# ============================================================ rollers
def gear_x(phase_deg, x0, x1):
    pts = involute_gear(GEAR_MODULE, GEAR_TEETH, backlash=GEAR_BACKLASH, phase_deg=phase_deg)
    g = Manifold.extrude(CrossSection([pts]), x1 - x0)
    # 2D (x,y) -> rotate about Y by +90: (x,y,z) -> (z, y, -x)
    return g.rotate((0, 90, 0)).translate((x0, 0, 0))


def tri_dimple(x_face, z_tip, direction, depth=1.0, size=3.6):
    """Timing mark on the gear end face at x_face: a triangle pointing to +Z
    (direction=+1) or -Z (direction=-1) with its tip at z_tip, cut `depth` deep."""
    d = direction
    v = [(0.0, z_tip), (size / 2, z_tip - size * d), (-size / 2, z_tip - size * d)]
    poly = Polygon(v)
    poly = poly if poly.exterior.is_ccw else Polygon(v[::-1])
    pts = np.asarray(poly.exterior.coords)[:-1]
    m = Manifold.extrude(CrossSection([pts]), depth + 1.0)
    # 2D (a, b) extruded along w  ->  X = w, Y = a, Z = b  (det = +1)
    m = m.transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], dtype=float))
    return m.translate((x_face - depth, 0, 0))


def seam_groove():
    """Shallow axial groove at 90 deg from the logos (= gap between two labels).
    With seam position 'aligned' the slicer hides the wall seam in it, so the
    seam never presses a line into a label."""
    w, d = 0.6, 0.35
    return box(-1, FACE_LENGTH + 0.01, R_BASE - d, R_BASE + 1.0, -w / 2, w / 2).rotate((0, 0, 0)) \
        .transform(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]], dtype=float))


def male_roller(include_text=True):
    g = logo_on_web(include_text)
    body = cyl_x(R_BASE, 0, FACE_LENGTH)
    neck = cyl_x(NECK_R, FACE_LENGTH - 0.01, FACE_LENGTH + NECK_LENGTH + 0.01, 128)
    # tooth 0 centred on +Z (towards the female roller) -> 2D phase 180 deg
    gear = gear_x(180.0, FACE_LENGTH + NECK_LENGTH, ROLLER_LEN)

    # stepped draft: 3 layers, widest at the base
    h = RELIEF_HEIGHT
    layers = []
    steps = [(-0.5, h / 3, RELIEF_TAPER), (h / 3 - 0.01, 2 * h / 3, RELIEF_TAPER / 2), (2 * h / 3 - 0.01, h, 0.0)]
    for z0, z1, off in steps:
        gg = g.buffer(off, join_style=1, quad_segs=6) if off else g
        layers.append(wrap_top(gg, R_BASE + z0, R_BASE + z1))
    relief = union(layers)
    relief = union([relief, relief.rotate((180, 0, 0))])

    m = union([body, neck, gear, relief])
    cut = [cyl_x(ROD_HOLE / 2, -1, ROLLER_LEN + 1, 64),
           hex_prism_x(NUT_AF, -1, NUT_DEPTH),
           tri_dimple(ROLLER_LEN, R_EFF - GEAR_MODULE * 1.25 - 0.5, +1),
           seam_groove()]
    return Manifold.batch_boolean([m] + cut, OpType.Subtract)


def female_roller(include_text=True):
    g = logo_on_web(include_text)
    off = RELIEF_TAPER + WEB_THICKNESS + FEMALE_CLEARANCE
    gg = g.buffer(off, join_style=1, quad_segs=8)
    # built with the male-style warp (orientation preserving), mirrored in s and
    # turned 180 deg about X so it sits at the bottom of the upper roller
    gg = affinity.scale(gg, 1, -1, origin=(0, 0))
    depth = RELIEF_HEIGHT + FEMALE_EXTRA_DEPTH
    recess = wrap_top(gg, R_BASE - depth, R_BASE + 0.6).rotate((180, 0, 0))
    recess = union([recess, recess.rotate((180, 0, 0))])

    body = cyl_x(R_BASE, 0, FACE_LENGTH)
    neck = cyl_x(NECK_R, FACE_LENGTH - 0.01, FACE_LENGTH + NECK_LENGTH + 0.01, 128)
    # tooth gap centred on -Z (towards the male roller): 2D direction 0 deg is -Z
    gear = gear_x(180.0 / GEAR_TEETH, FACE_LENGTH + NECK_LENGTH, ROLLER_LEN)
    m = union([body, neck, gear])
    cut = [recess,
           cyl_x(5.0, -1, ROLLER_LEN + 1, 64),
           cyl_x(BEARING_D / 2, -1, BEARING_W, 128),
           cyl_x(BEARING_D / 2, ROLLER_LEN - BEARING_W, ROLLER_LEN + 1, 128),
           tri_dimple(ROLLER_LEN, -(R_EFF - GEAR_MODULE * 1.25 - 0.5), -1, size=3.2),
           seam_groove()]
    return Manifold.batch_boolean([m] + cut, OpType.Subtract)


# ============================================================ frame & small parts
WIN_Y = 8.2               # half width of the slot for the upper bearing blocks
BLOCK_H = 18.0
WIN_Z0 = Z_UPPER - BLOCK_H / 2 - 3.0
WIN_Z1 = Z_UPPER + BLOCK_H / 2 + 1.5   # max lift 1.5 mm: gears stay engaged
WALL_TOP = WIN_Z1 + 10.0
WALL_Y = 22.0
BASE_Y0, BASE_Y1 = -62.0, 40.0
GUIDE_Y0, GUIDE_Y1 = -58.0, -20.0
WEB_Z = Z_LOWER + R_BASE                # underside of the web at the nip
X_WEB = X0 + FACE_CENTER                # web centre in frame coordinates


def frame():
    parts = [box(-WALL, INNER_W + WALL, BASE_Y0, BASE_Y1, 0, BASE_T)]
    for x0 in (-WALL, INNER_W):
        parts.append(box(x0, x0 + WALL, -WALL_Y, WALL_Y, 0, WALL_TOP))
        # small gussets towards the base, outside the roller area
        for ys in (-1, 1):
            y0 = ys * WALL_Y
            tri = np.array([[0, 0], [ys * 14.0, 0], [0, 28.0]]) if ys > 0 else np.array([[0, 0], [0, 28.0], [ys * 14.0, 0]])
            g = Manifold.extrude(CrossSection([tri]), WALL)
            g = g.transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], dtype=float))
            parts.append(g.translate((x0, y0, BASE_T - 0.01)))
    f = union(parts)
    cuts = []
    for xin, xout in ((0.0, -WALL), (INNER_W, INNER_W + WALL)):
        lo, hi = min(xin, xout), max(xin, xout)
        # lower bearing: pocket open to the outside, 14 mm hole through the rest
        if xout < xin:
            cuts.append(cyl_x(BEARING_D / 2, lo - 1, lo + BEARING_W, 128).translate((0, 0, Z_LOWER)))
        else:
            cuts.append(cyl_x(BEARING_D / 2, hi - BEARING_W, hi + 1, 128).translate((0, 0, Z_LOWER)))
        cuts.append(cyl_x(7.0, lo - 1, hi + 1, 64).translate((0, 0, Z_LOWER)))
        # window for the upper bearing block
        cuts.append(box(lo - 1, hi + 1, -WIN_Y, WIN_Y, WIN_Z0, WIN_Z1))
        # M5 pressure screw + nut trap from the top
        cx = (lo + hi) / 2
        cuts.append(Manifold.cylinder(WALL_TOP - WIN_Z1 + 2, 2.75, quality=32).translate((cx, 0, WIN_Z1 - 1)))
        # nut sits under the top beam (inserted from the window) so the screw
        # force pushes it against the beam instead of out of its pocket
        nut = Manifold.cylinder(4.2 + 0.01, 8.1 / math.sqrt(3), quality=6).rotate((0, 0, 30))
        cuts.append(nut.translate((cx, 0, WIN_Z1 - 0.01)))
    # mounting holes in the base (front/back, clear of the crank)
    for x in (8.0, INNER_W - 8.0):
        for y in (BASE_Y0 + 7, BASE_Y1 - 7):
            cuts.append(Manifold.cylinder(BASE_T + 2, 2.3, quality=32).translate((x, y, -1)))
    # grooves that locate the infeed guide
    for x in (GUIDE_X0 + 1.5, GUIDE_X1 - 1.5):
        cuts.append(box(x - 1.8, x + 1.8, GUIDE_Y0 - 0.3, GUIDE_Y1 + 0.3, BASE_T - 3.0, BASE_T + 1))
    # nip marker: small notch on the top of each wall at y = 0
    for x0 in (-WALL, INNER_W):
        cuts.append(box(x0 - 1, x0 + WALL + 1, -0.6, 0.6, WALL_TOP - 1.0, WALL_TOP + 1))
    return Manifold.batch_boolean([f] + cuts, OpType.Subtract)


GUIDE_X0, GUIDE_X1 = 0.3, INNER_W - 0.3


def infeed_guide():
    """Profile in the XZ plane, extruded along Y (print it standing on its end)."""
    top = WEB_Z - 0.05
    t = 2.5
    leg = 3.0
    rail_in = WEB_WIDTH / 2 + 0.3
    shapes = [
        box(GUIDE_X0, GUIDE_X1, GUIDE_Y0, GUIDE_Y1, top - t, top),                       # table
        box(GUIDE_X0, GUIDE_X0 + leg, GUIDE_Y0, GUIDE_Y1, BASE_T, top - t + 0.01),       # legs
        box(GUIDE_X1 - leg, GUIDE_X1, GUIDE_Y0, GUIDE_Y1, BASE_T, top - t + 0.01),
        box(GUIDE_X0 + 1.5 - 1.5, GUIDE_X0 + 1.5 + 1.5, GUIDE_Y0, GUIDE_Y1, BASE_T - 2.7, BASE_T + 0.01),  # keys
        box(GUIDE_X1 - 1.5 - 1.5, GUIDE_X1 - 1.5 + 1.5, GUIDE_Y0, GUIDE_Y1, BASE_T - 2.7, BASE_T + 0.01),
        box(X_WEB - rail_in - 3, X_WEB - rail_in, GUIDE_Y0, GUIDE_Y1, top - 0.01, top + 4),  # rails
        box(X_WEB + rail_in, X_WEB + rail_in + 3, GUIDE_Y0, GUIDE_Y1, top - 0.01, top + 4),
    ]
    g = union(shapes)
    braces = []
    for xs, x in ((1, GUIDE_X0 + leg - 0.01), (-1, GUIDE_X1 - leg + 0.01)):
        pts = [(x, top - t + 0.01), (x + xs * 8, top - t + 0.01), (x, top - t - 8)]
        poly = Polygon(pts)
        if not poly.exterior.is_ccw:
            poly = Polygon(pts[::-1])
        prof = Manifold.extrude(CrossSection([np.asarray(poly.exterior.coords)[:-1]]), GUIDE_Y1 - GUIDE_Y0)
        # 2D (x, z) extruded along w -> (x, y=w, z): rows X=a, Y=w, Z=b ; det = -1 -> use Y=-w
        prof = prof.transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0]], dtype=float))
        braces.append(prof.translate((0, GUIDE_Y1, 0)))
    g = union([g] + braces)
    # registration notch across both rails: the gap between two labels goes here
    y_mark = -LABEL_PITCH / 2
    notch = box(X_WEB - rail_in - 4, X_WEB + rail_in + 4, y_mark - 0.5, y_mark + 0.5, top + 3.0, top + 5)
    return g - notch


def bearing_block():
    w, t, h = 2 * WIN_Y - 0.4, WALL, BLOCK_H
    b = box(0, t, -w / 2, w / 2, -h / 2, h / 2)
    b = b - cyl_x(ROD_HOLE / 2, -1, t + 1, 64)
    b = b - Manifold.cylinder(1.2, 3.0, quality=32).translate((t / 2, 0, h / 2 - 1.0))
    return b


def tube(length, od, idia, seg=96):
    return Manifold.cylinder(length, od / 2, quality=seg) - Manifold.cylinder(length + 2, idia / 2, quality=64).translate((0, 0, -1))


def lower_spacer():
    """Roller end -> through the wall -> inner race of the 608.
    The wide part faces the roller and has room for the M8 nut."""
    wide = END_GAP - 0.5               # 0.5 mm air gap to the wall (it turns with the rod)
    thin = WALL - BEARING_W + 0.5
    s = union([tube(wide, 20.0, ROD_HOLE), tube(thin + wide, 11.5, ROD_HOLE)])
    s = s - Manifold.cylinder(7.0, 15.6 / 2, quality=64).translate((0, 0, -1))  # room for an M8 nut
    return s


def upper_spacer():
    return tube(END_GAP, 11.5, ROD_HOLE)


def crank():
    """Crank arm. z=0 is the face towards the wall (small boss touches only the
    inner race of the bearing), the M8 nut sits in the outer face."""
    hub_r, hub_t, arm_t = 13.0, 12.0, 8.0
    hub = Manifold.cylinder(hub_t, hub_r, quality=96)
    boss = Manifold.cylinder(1.0, 11.5 / 2, quality=64).translate((0, 0, -1.0 + 0.01))
    arm = box(0, CRANK_RADIUS, -7, 7, hub_t - arm_t, hub_t)
    end = Manifold.cylinder(arm_t, 9.0, quality=64).translate((CRANK_RADIUS, 0, hub_t - arm_t))
    c = union([hub, boss, arm, end])
    c = c - Manifold.cylinder(hub_t + 4, ROD_HOLE / 2, quality=64).translate((0, 0, -2))
    nut = Manifold.cylinder(NUT_DEPTH + 1, NUT_AF / math.sqrt(3), quality=6).rotate((0, 0, 30))
    c = c - nut.translate((0, 0, hub_t - NUT_DEPTH))
    # handle: M5 bolt through the arm, M5 nut on the wall side
    c = c - Manifold.cylinder(hub_t + 2, 2.75, quality=32).translate((CRANK_RADIUS, 0, -1))
    m5 = Manifold.cylinder(4.5, 8.2 / math.sqrt(3), quality=6).rotate((0, 0, 30))
    c = c - m5.translate((CRANK_RADIUS, 0, hub_t - arm_t - 0.5))
    return c


def crank_handle():
    """Turns on an M5 x 40 bolt."""
    h = Manifold.cylinder(30, 8.0, quality=64)
    h = h - Manifold.cylinder(32, 2.9, quality=32).translate((0, 0, -1))
    h = h - Manifold.cylinder(5.0, 9.4 / 2, quality=48).translate((0, 0, 30 - 4.0))  # bolt head recess
    return h


def knob():
    r = 12.0
    k = Manifold.cylinder(10, r, quality=96)
    for i in range(12):
        a = 2 * math.pi * i / 12
        k = k - Manifold.cylinder(12, 2.0, quality=24).translate((r * math.cos(a), r * math.sin(a), -1))
    hexs = Manifold.cylinder(4.0, 8.15 / math.sqrt(3), quality=6).rotate((0, 0, 30)).translate((0, 0, -0.01))
    k = k - hexs - Manifold.cylinder(14, 2.8, quality=32).translate((0, 0, -1))
    return k


# ============================================================ export
def to_print_z(m: Manifold, gear_down=True):
    """Rotate a roller (axis along +X, gear at high X) so the gear end is on the bed."""
    r = m.rotate((0, 90, 0)) if gear_down else m.rotate((0, -90, 0))
    bb = r.bounding_box()
    return r.translate((0, 0, -bb[2]))


def export(m: Manifold, path: Path):
    import trimesh
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    f = np.asarray(mesh.tri_verts)
    tm = trimesh.Trimesh(v, f, process=True)
    bodies = tm.split(only_watertight=False)
    if len(bodies) > 1:  # drop zero-volume slivers left by the booleans
        tm = trimesh.util.concatenate([b for b in bodies if abs(b.volume) > 1e-3])
    path.parent.mkdir(parents=True, exist_ok=True)
    tm.export(path)
    bb = m.bounding_box()
    print(f"  {path.name:34s} {len(f):7d} tris  size {bb[3]-bb[0]:.1f} x {bb[4]-bb[1]:.1f} x {bb[5]-bb[2]:.1f} mm  vol {m.volume()/1000:.1f} cm3")


def summary():
    print(f"label pitch           {LABEL_PITCH:.3f} mm  (x{PITCH_CORRECTION})")
    print(f"logos per turn        {LOGOS_PER_TURN}")
    print(f"web / gear pitch dia  {2*R_EFF:.3f} mm  (circumference {2*math.pi*R_EFF:.3f})")
    print(f"roller surface dia    {2*R_BASE:.3f} mm")
    print(f"gear                  {GEAR_TEETH} teeth, module {GEAR_MODULE:.4f}, OD {2*(R_EFF+GEAR_MODULE):.2f}")
    print(f"centre distance       {CENTER_DIST:.3f} mm")


def build_all(outdir: Path, include_text=True, frame_parts=True):
    summary()
    suffix = "" if include_text else "_no_text"
    parts = {
        f"roller_male_logo{suffix}.stl": to_print_z(male_roller(include_text)),
        f"roller_female_counter{suffix}.stl": to_print_z(female_roller(include_text)),
    }
    if frame_parts:
        parts.update({
            "frame.stl": frame(),
            "infeed_guide.stl": infeed_guide().rotate((-90, 0, 0)),
            "bearing_block_x2.stl": bearing_block().rotate((0, -90, 0)),
            "lower_spacer_x2.stl": lower_spacer(),
            "upper_spacer_x2.stl": upper_spacer(),
            "crank_arm.stl": crank().mirror((0, 0, 1)),
            "crank_handle.stl": crank_handle(),
            "pressure_knob_x2.stl": knob(),
        })
    for name, m in parts.items():
        bb = m.bounding_box()
        m = m.translate((-(bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2]))
        export(m, outdir / name)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-text", action="store_true")
    ap.add_argument("--rollers-only", action="store_true")
    ap.add_argument("--out", default=str(ROOT / "stl"))
    a = ap.parse_args()
    build_all(Path(a.out), include_text=not a.no_text, frame_parts=not a.rollers_only)


# ============================================================ assembly (for previews / checks)
def star_label(r_in=LABEL_INNER_D / 2, r_out=LABEL_INNER_D / 2 + 3.0, n=36):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / n
        pts.append((r * math.cos(a), r * math.sin(a)))
    return np.array(pts)


def assembly(include_text=True, crank_angle=-60.0):
    """All parts placed in frame coordinates. Returns {name: (Manifold, hex colour)}."""
    def along_x(m, x_start, direction=+1):
        m = m.rotate((0, 90, 0)) if direction > 0 else m.rotate((0, -90, 0))
        return m.translate((x_start, 0, 0))

    parts = {}
    parts["frame"] = (frame(), "#3d7ea6")
    parts["infeed_guide"] = (infeed_guide(), "#5aa0c8")
    parts["male"] = (male_roller(include_text).translate((X0, 0, Z_LOWER)), "#d9d9d9")
    parts["female"] = (female_roller(include_text).translate((X0, 0, Z_UPPER)), "#e8c46a")
    bb = bearing_block()
    parts["block_l"] = (bb.translate((-WALL, 0, Z_UPPER)), "#f08a4b")
    parts["block_r"] = (bb.translate((INNER_W, 0, Z_UPPER)), "#f08a4b")
    us = upper_spacer()
    parts["uspacer_l"] = (along_x(us, 0.0).translate((0, 0, Z_UPPER)), "#f08a4b")
    parts["uspacer_r"] = (along_x(us, INNER_W - END_GAP).translate((0, 0, Z_UPPER)), "#f08a4b")
    ls = lower_spacer()
    parts["lspacer_l"] = (along_x(ls, X0, -1).translate((0, 0, Z_LOWER)), "#f08a4b")
    parts["lspacer_r"] = (along_x(ls, X0 + ROLLER_LEN, +1).translate((0, 0, Z_LOWER)), "#f08a4b")
    c = union([crank(), crank_handle().translate((CRANK_RADIUS, 0, 12.0))]).rotate((0, 0, crank_angle))
    parts["crank"] = (along_x(c, -WALL - 1.0, -1).translate((0, 0, Z_LOWER)), "#f08a4b")
    for i, x in enumerate((-WALL / 2, INNER_W + WALL / 2)):
        parts[f"knob{i}"] = (knob().translate((x, 0, WALL_TOP + 4)), "#f08a4b")
        parts[f"screw{i}"] = (Manifold.cylinder(WALL_TOP + 4 - WIN_Z1 + 3, 2.5, quality=24).translate((x, 0, Z_UPPER + BLOCK_H / 2)), "#888888")
    # hardware
    rod = Manifold.cylinder(140, 4.0, quality=32)
    parts["rod_lower"] = (along_x(rod, -WALL - 24, +1).translate((0, 0, Z_LOWER)), "#888888")
    parts["rod_upper"] = (along_x(Manifold.cylinder(130, 4.0, quality=32), -WALL - 9, +1).translate((0, 0, Z_UPPER)), "#888888")
    brg = tube(7.0, 22.0, 8.0, 64)
    parts["bearings"] = (union([
        along_x(brg, -WALL, +1).translate((0, 0, Z_LOWER)),
        along_x(brg, INNER_W + WALL - 7.0, +1).translate((0, 0, Z_LOWER)),
        along_x(brg, X0, +1).translate((0, 0, Z_UPPER)),
        along_x(brg, X0 + ROLLER_LEN - 7.0, +1).translate((0, 0, Z_UPPER)),
    ]), "#555555")
    # web with labels
    web = box(X_WEB - WEB_WIDTH / 2, X_WEB + WEB_WIDTH / 2, GUIDE_Y0 - 30, 95, WEB_Z, WEB_Z + 0.12)
    parts["web"] = (web, "#f4f4f0")
    lab = Manifold.extrude(CrossSection([star_label()]), 0.1)
    labels = [lab.translate((X_WEB, k * LABEL_PITCH, WEB_Z + 0.12)) for k in range(-1, 2)]
    parts["labels"] = (union(labels), "#c9a227")
    return parts


def check_mesh(include_text=True, step_deg=1.0, span_deg=60.0):
    """Turn both rollers through the nip and report any overlap volume."""
    male = male_roller(include_text).translate((0, 0, 0))
    female = female_roller(include_text)
    worst = 0.0
    for a in np.arange(-span_deg, span_deg + 1e-9, step_deg):
        m = male.rotate((-a, 0, 0)).translate((0, 0, Z_LOWER))
        f = female.rotate((a, 0, 0)).translate((0, 0, Z_UPPER))
        v = (m ^ f).volume()
        worst = max(worst, v)
        if v > 1e-3:
            print(f"  overlap at {a:+.1f} deg: {v:.4f} mm3")
    print(f"max overlap over +/-{span_deg} deg: {worst:.5f} mm3")
    return worst
