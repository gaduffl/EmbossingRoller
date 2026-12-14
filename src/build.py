"""Snap-together rotary embossing tool for round gold labels on a roll.

No hardware: printed pivot pins and bushings, printed pressure screws and a
crank that snaps into the logo roller.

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

# ---------------------------------------------------------------- rollers & gears
FACE_LENGTH = 60.0        # working face of each roller
FACE_CENTER = FACE_LENGTH - 2.0 - WEB_WIDTH / 2   # web/logo centre (roller-local x); web ends 2 mm before the gear
NECK_LENGTH = 2.0
GEAR_WIDTH = 8.0
GEAR_TEETH = 24
GEAR_BACKLASH = 0.25

# ---------------------------------------------------------------- printed pins, bushings, snaps
PIN_D = 12.0              # pivot pin / crank journal
BORE_D = 12.35            # running clearance for PIN_D (roller bores, crank bushing)
KEY_FLAT = 5.4            # D-flat of the pin's key section (distance from axis)
KEY_HOLE_R = 6.06         # D-hole the key section is pushed into (snug)
KEY_HOLE_FLAT = 5.46
PIN_HEAD = (9.0, 2.5)     # head radius, thickness
BORE_DEPTH = 21.0         # depth of the pivot-pin bore in the male roller
SNAP_SLIT = 1.6           # slit width of the split snap ends
PIN_LUG_R = 6.55          # lug radius on the pivot pins (bore radius 6.175)
PIN_GROOVE = (15.0, 19.0) # groove for the pin lugs, measured from the roller end
PIN_GROOVE_R = 6.9
HEX_AF = 10.0             # crank coupling
HEX_CLEAR = 0.15
HEX_DEPTH = 16.5
HEX_LUG_R = 5.55          # lug radius on the crank's hex (socket flats at 5.07)
HEX_GROOVE = (12.4, 15.6) # groove for the crank lugs, from the roller's left end
HEX_GROOVE_R = 6.3
THREAD_D = 12.0           # pressure screw: rounded thread, printed
THREAD_PITCH = 3.0
THREAD_DEPTH = 1.2
THREAD_CLEAR = 0.25

# ---------------------------------------------------------------- frame
END_GAP = 0.5             # roller end to wall / bearing block
WALL = 12.0               # wall thickness (= bearing block thickness)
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
    cut = [cyl_x(4.0, -1, ROLLER_LEN + 1, 48),                        # lightening / air
           hex_prism_x(HEX_AF + HEX_CLEAR, -1, HEX_DEPTH),             # crank socket
           cyl_x(HEX_GROOVE_R, HEX_GROOVE[0], HEX_GROOVE[1], 48),     # snap groove for the crank
           cyl_x(BORE_D / 2, ROLLER_LEN - BORE_DEPTH, ROLLER_LEN + 1, 96),   # pivot pin bore
           cyl_x(PIN_GROOVE_R, ROLLER_LEN - PIN_GROOVE[1], ROLLER_LEN - PIN_GROOVE[0], 96),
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
           cyl_x(BORE_D / 2, -1, ROLLER_LEN + 1, 96),                   # runs on two pivot pins
           cyl_x(PIN_GROOVE_R, PIN_GROOVE[0], PIN_GROOVE[1], 96),
           cyl_x(PIN_GROOVE_R, ROLLER_LEN - PIN_GROOVE[1], ROLLER_LEN - PIN_GROOVE[0], 96),
           tri_dimple(ROLLER_LEN, -(R_EFF - GEAR_MODULE * 1.25 - 0.5), -1, size=3.2),
           seam_groove()]
    return Manifold.batch_boolean([m] + cut, OpType.Subtract)


# ============================================================ small helpers (Z-axis parts)
def zcyl(r, z0, z1, seg=96):
    return Manifold.cylinder(z1 - z0, r, quality=seg).translate((0, 0, z0))


def revolve_z(profile):
    """profile: list of (r, z) points (CCW in the r-z plane) -> solid around Z."""
    poly = Polygon(profile)
    if not poly.exterior.is_ccw:
        poly = Polygon(profile[::-1])
    cs = CrossSection([np.asarray(poly.exterior.coords)[:-1]])
    return Manifold.revolve(cs, 96)


def z_to_x(m):
    """Map a part built along +Z onto +X (rotation, keeps handedness)."""
    return m.transform(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0]], dtype=float))


def groove_x(r_in, r_out, d0, d1, from_left=True):
    """Ring groove in a bore with 45 deg flanks (prints without support in either
    direction). d0 < d1 are depths from the roller end; from_left selects the end."""
    h = r_out - r_in
    prof = [(r_in - 0.3, d0), (r_in, d0), (r_out, d0 + h), (r_out, d1 - h), (r_in, d1), (r_in - 0.3, d1)]
    g = revolve_z(prof)          # along +Z, z = depth
    g = z_to_x(g)                # depth along +X
    return g if from_left else g.mirror((1, 0, 0)).translate((ROLLER_LEN, 0, 0))


def thread_solid(r_major, z0, z1, clearance=0.0):
    """Rounded single-start thread: twisted extrusion of an off-centre circle."""
    e = THREAD_DEPTH / 2
    rc = r_major - e + clearance
    h = z1 - z0
    cs = CrossSection.circle(rc, 64).translate((e, 0))
    turns = h / THREAD_PITCH
    return Manifold.extrude(cs, h, n_divisions=int(turns * 48), twist_degrees=-360.0 * turns).translate((0, 0, z0))


def d_section(r, flat, z0, z1, seg=96):
    """Cylinder with a flat at x = +flat."""
    return zcyl(r, z0, z1, seg) ^ box(-r - 1, flat, -r - 1, r + 1, z0 - 1, z1 + 1)


def snap_lugs(r_shaft, r_lug, z_catch, z_tip, slit, lug_axis="y", lug_width=3.0):
    """Lugs for a split snap end.  The 45 deg catch face (towards -z) grips the
    45 deg flank of a groove; the lead-in ramps back to the shaft at the tip side.
    Returns (lugs, slit_cutter)."""
    dr = r_lug - r_shaft
    prof = [(0, z_catch - dr), (r_shaft, z_catch - dr), (r_lug, z_catch), (r_lug, z_catch + 0.3),
            (r_shaft, z_catch + 0.3 + 2 * dr), (0, z_catch + 0.3 + 2 * dr)]
    ring = revolve_z(prof)
    if lug_axis == "y":
        lugs = ring ^ box(-lug_width / 2, lug_width / 2, -r_lug - 1, r_lug + 1, z_catch - 5, z_catch + 5)
        cut = box(-r_lug - 2, r_lug + 2, -slit / 2, slit / 2, z_tip - 11.0, z_tip + 1)
    else:
        lugs = ring ^ box(-r_lug - 1, r_lug + 1, -lug_width / 2, lug_width / 2, z_catch - 5, z_catch + 5)
        cut = box(-slit / 2, slit / 2, -r_lug - 2, r_lug + 2, z_tip - 11.0, z_tip + 1)
    return lugs, cut


# ============================================================ frame
WIN_Y = 8.2               # half width of the windows for the upper bearing blocks
BLOCK_H = 18.0
WIN_Z0 = Z_UPPER - BLOCK_H / 2 - 3.0
WIN_Z1 = Z_UPPER + BLOCK_H / 2 + 1.5   # max lift 1.5 mm: gears stay engaged
WALL_TOP = WIN_Z1 + 10.0
WALL_Y = 22.0
BASE_Y0, BASE_Y1 = -62.0, 40.0
GUIDE_Y0, GUIDE_Y1 = -58.0, -20.0
GUIDE_X0, GUIDE_X1 = 0.3, INNER_W - 0.3
WEB_Z = Z_LOWER + R_BASE                # underside of the web at the nip
X_WEB = X0 + FACE_CENTER                # web centre in frame coordinates
PIN_KEY_LEN = WALL                      # key section of a pivot pin = wall / block thickness
PIN_JOURNAL = PIN_GROOVE[1] - 0.4       # journal length inside the roller
PIN_LEN = PIN_HEAD[1] + PIN_KEY_LEN + END_GAP + PIN_JOURNAL
SCREW_LEN = 16.0


def teardrop_x(r, x0, x1, z, roof=1.12):
    """Horizontal hole along X with a short flat roof so it prints without support."""
    c = cyl_x(r, x0, x1, 96)
    h = r * roof
    w = r * math.sqrt(2) - (h - r)   # 45 deg roof, cut flat at h
    tri = np.array([[-r / math.sqrt(2), r / math.sqrt(2)], [r / math.sqrt(2), r / math.sqrt(2)],
                    [max(w, 0.8) / 2, h], [-max(w, 0.8) / 2, h]])
    roofm = Manifold.extrude(CrossSection([tri]), x1 - x0)
    roofm = roofm.transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], dtype=float))  # (a,b,w)->(w,a,b)
    return union([c, roofm.translate((x0, 0, 0))]).translate((0, 0, z))


def d_hole_x(r, flat, x0, x1, z, flat_up=True):
    c = cyl_x(r, x0, x1, 96)
    if flat_up:
        c = c ^ box(x0 - 1, x1 + 1, -r - 1, r + 1, -r - 1, flat)
    else:
        c = c ^ box(x0 - 1, x1 + 1, -r - 1, r + 1, -flat, r + 1)
    return c.translate((0, 0, z))


def frame():
    parts = [box(-WALL, INNER_W + WALL, BASE_Y0, BASE_Y1, 0, BASE_T)]
    for x0 in (-WALL, INNER_W):
        parts.append(box(x0, x0 + WALL, -WALL_Y, WALL_Y, 0, WALL_TOP))
        for ys in (-1, 1):
            tri = np.array([[0, 0], [ys * 14.0, 0], [0, 28.0]]) if ys > 0 else np.array([[0, 0], [0, 28.0], [ys * 14.0, 0]])
            g = Manifold.extrude(CrossSection([tri]), WALL)
            g = g.transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], dtype=float))
            parts.append(g.translate((x0, ys * WALL_Y, BASE_T - 0.01)))
    f = union(parts)
    cuts = [
        # left wall: bushing for the crank journal
        teardrop_x(BORE_D / 2, -WALL - 1, 1, Z_LOWER),
        # right wall: D-hole that holds the pivot pin of the logo roller (flat up)
        d_hole_x(KEY_HOLE_R, KEY_HOLE_FLAT, INNER_W - 1, INNER_W + WALL + 1, Z_LOWER, flat_up=True),
    ]
    for x0 in (-WALL, INNER_W):
        cuts.append(box(x0 - 1, x0 + WALL + 1, -WIN_Y, WIN_Y, WIN_Z0, WIN_Z1))
        cx = x0 + WALL / 2
        cuts.append(thread_solid(THREAD_D / 2, WIN_Z1 - 0.5, WALL_TOP + 0.5, THREAD_CLEAR).translate((cx, 0, 0)))
        cuts.append(Manifold.cylinder(1.2, THREAD_D / 2 + THREAD_CLEAR + 0.6, THREAD_D / 2 - 0.6, quality=64)
                    .translate((cx, 0, WALL_TOP - 1.19)))   # entry chamfer
        cuts.append(box(x0 - 1, x0 + 1.5, -0.6, 0.6, WALL_TOP - 1.0, WALL_TOP + 1))  # nip mark at y = 0
    for x in (8.0, INNER_W - 8.0):
        for y in (BASE_Y0 + 7, BASE_Y1 - 7):
            cuts.append(Manifold.cylinder(BASE_T + 2, 2.3, quality=32).translate((x, y, -1)))
    for x in (GUIDE_X0 + 1.5, GUIDE_X1 - 1.5):
        cuts.append(box(x - 1.8, x + 1.8, GUIDE_Y0 - 0.3, GUIDE_Y1 + 0.3, BASE_T - 3.0, BASE_T + 1))
    return Manifold.batch_boolean([f] + cuts, OpType.Subtract)


def infeed_guide():
    """Profile in the XZ plane, extruded along Y (print it standing on its end)."""
    top = WEB_Z - 0.05
    t = 2.5
    leg = 3.0
    rail_in = WEB_WIDTH / 2 + 0.3
    shapes = [
        box(GUIDE_X0, GUIDE_X1, GUIDE_Y0, GUIDE_Y1, top - t, top),
        box(GUIDE_X0, GUIDE_X0 + leg, GUIDE_Y0, GUIDE_Y1, BASE_T, top - t + 0.01),
        box(GUIDE_X1 - leg, GUIDE_X1, GUIDE_Y0, GUIDE_Y1, BASE_T, top - t + 0.01),
        box(GUIDE_X0, GUIDE_X0 + 3.0, GUIDE_Y0, GUIDE_Y1, BASE_T - 2.7, BASE_T + 0.01),
        box(GUIDE_X1 - 3.0, GUIDE_X1, GUIDE_Y0, GUIDE_Y1, BASE_T - 2.7, BASE_T + 0.01),
        box(max(GUIDE_X0, X_WEB - rail_in - 3), X_WEB - rail_in, GUIDE_Y0, GUIDE_Y1, top - 0.01, top + 4),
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
        prof = prof.transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0]], dtype=float))
        braces.append(prof.translate((0, GUIDE_Y1, 0)))
    g = union([g] + braces)
    y_mark = -LABEL_PITCH / 2   # gap between two labels when a label is centred in the nip
    notch = box(X_WEB - rail_in - 4, X_WEB + rail_in + 4, y_mark - 0.5, y_mark + 0.5, top + 3.0, top + 5)
    return g - notch


# ============================================================ printed small parts
def pivot_pin():
    """Head | D-shaped key (pushed into the wall / block) | round journal the
    roller turns on | split snap end that clicks into the groove in the roller.
    Printed standing on its head."""
    hz = PIN_HEAD[1]
    kz = hz + PIN_KEY_LEN
    tip = PIN_LEN
    p = union([zcyl(PIN_HEAD[0], 0, hz),
               d_section(PIN_D / 2, KEY_FLAT, hz - 0.01, kz + END_GAP / 2 + 0.01),
               zcyl(PIN_D / 2, kz + END_GAP / 2, tip - 0.8)])
    p = union([p, Manifold.cylinder(0.8, PIN_D / 2, PIN_D / 2 - 0.6, quality=96).translate((0, 0, tip - 0.8))])
    z_catch = kz + END_GAP + PIN_GROOVE[0] + 0.4
    lugs, slit = snap_lugs(PIN_D / 2, PIN_LUG_R, z_catch, tip, SNAP_SLIT, lug_axis="y")
    return union([p, lugs]) - slit


CRANK_ARM_T = 8.0
CRANK_BOSS = (9.0, 3.0)
CRANK_JOURNAL = WALL + END_GAP


def crank():
    """Arm on the print bed; journal + hex point up.  The hex snaps into the
    logo roller, the journal turns in the left wall."""
    R = CRANK_RADIUS
    t = CRANK_ARM_T
    z_b = t + CRANK_BOSS[1]
    z_h = z_b + CRANK_JOURNAL
    tip = z_h + HEX_DEPTH - 1.0
    arm = union([zcyl(11.0, 0, t), box(0, R, -7, 7, 0, t), zcyl(9.0, 0, t).translate((R, 0, 0)),
                 zcyl(CRANK_BOSS[0], t - 0.01, z_b),
                 zcyl(PIN_D / 2, z_b - 0.01, z_h)])
    r = HEX_AF / math.sqrt(3)
    hexpts = np.array([(r * math.cos(math.radians(30 + 60 * i)), r * math.sin(math.radians(30 + 60 * i))) for i in range(6)])
    hexm = Manifold.extrude(CrossSection([hexpts]), tip - z_h + 0.01).translate((0, 0, z_h - 0.01))
    hexm = hexm - (zcyl(10, tip - 0.8, tip + 1) - Manifold.cylinder(0.8, HEX_AF / 2, HEX_AF / 2 - 0.6, quality=64).translate((0, 0, tip - 0.8)))
    z_catch = z_h + HEX_GROOVE[0] + 0.4
    lugs, slit = snap_lugs(HEX_AF / 2, HEX_LUG_R, z_catch, tip, SNAP_SLIT, lug_axis="x", lug_width=4.0)
    c = union([arm, hexm, lugs]) - slit
    c = c - zcyl(3.15, -1, t + 1, 32).translate((R, 0, 0))   # handle peg hole
    return c


def crank_handle():
    """Grip on the bed, split peg on top that snaps through the crank arm."""
    grip_h = 30.0
    g = union([zcyl(9.0, 0, grip_h - 2), Manifold.cylinder(2, 9.0, 7.0, quality=96).translate((0, 0, grip_h - 2.01))])
    peg_top = grip_h + CRANK_ARM_T + 1.6
    peg = zcyl(3.0, grip_h - 0.01, peg_top - 0.5, 48)
    peg = union([peg, Manifold.cylinder(0.5, 3.0, 2.6, quality=48).translate((0, 0, peg_top - 0.5))])
    lugs, slit = snap_lugs(3.0, 3.5, grip_h + CRANK_ARM_T + 0.5, peg_top, 1.3, lug_axis="x", lug_width=2.4)
    slit = slit ^ box(-5, 5, -5, 5, grip_h + 1.0, peg_top + 1)
    return union([g, peg, lugs]) - slit


def bearing_block():
    """Slides in the wall window; holds the female roller's pivot pin (flat down)."""
    w, h = 2 * WIN_Y - 0.4, BLOCK_H
    b = box(0, WALL, -w / 2, w / 2, -h / 2, h / 2)
    b = b - d_hole_x(KEY_HOLE_R, KEY_HOLE_FLAT, -1, WALL + 1, 0, flat_up=False)
    b = b - Manifold.cylinder(1.0, 3.5, quality=32).translate((WALL / 2, 0, h / 2 - 0.99))
    return b


def pressure_screw():
    """Knurled head on the bed, printed rounded thread on top."""
    head = zcyl(12.0, 0, 8.0)
    for i in range(16):
        a = 2 * math.pi * i / 16
        head = head - zcyl(1.6, -1, 9, 24).translate((12.0 * math.cos(a), 12.0 * math.sin(a), 0))
    shank = thread_solid(THREAD_D / 2, 8.0 - 0.01, 8.0 + SCREW_LEN)
    shank = shank ^ union([zcyl(10, 0, 8.0 + SCREW_LEN - 1.0),
                           Manifold.cylinder(1.0, THREAD_D / 2, THREAD_D / 2 - 1.0, quality=64).translate((0, 0, 8.0 + SCREW_LEN - 1.0))])
    return union([head, shank])


# ============================================================ export
def to_print_z(m: Manifold):
    """Rotate a roller (axis along +X, gear at high X) so the gear end is on the bed."""
    return m.rotate((0, 90, 0))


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
    print(f"  {path.name:38s} {len(tm.faces):7d} tris  {bb[3]-bb[0]:6.1f} x {bb[4]-bb[1]:6.1f} x {bb[5]-bb[2]:6.1f} mm  {m.volume()/1000:6.1f} cm3")


def summary():
    print(f"label pitch           {LABEL_PITCH:.3f} mm  (x{PITCH_CORRECTION})")
    print(f"logos per turn        {LOGOS_PER_TURN}")
    print(f"web / gear pitch dia  {2*R_EFF:.3f} mm  (circumference {2*math.pi*R_EFF:.3f})")
    print(f"roller surface dia    {2*R_BASE:.3f} mm")
    print(f"gear                  {GEAR_TEETH} teeth, module {GEAR_MODULE:.4f}, OD {2*(R_EFF+GEAR_MODULE):.2f}")
    print(f"centre distance       {CENTER_DIST:.3f} mm")


def print_parts(include_text=True, frame_parts=True):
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
            "pivot_pin_x3.stl": pivot_pin(),
            "crank.stl": crank(),
            "crank_handle.stl": crank_handle(),
            "pressure_screw_x2.stl": pressure_screw(),
        })
    return parts


def build_all(outdir: Path, include_text=True, frame_parts=True):
    summary()
    for name, m in print_parts(include_text, frame_parts).items():
        bb = m.bounding_box()
        m = m.translate((-(bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2]))
        export(m, outdir / name)


# ============================================================ assembly (previews / checks)
def star_label(r_in=LABEL_INNER_D / 2, r_out=LABEL_INNER_D / 2 + 3.0, n=36):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / n
        pts.append((r * math.cos(a), r * math.sin(a)))
    return np.array(pts)


def _M(rows):
    return np.array(rows, dtype=float)


CRANK_ANGLE = 210.0  # must be 30 + k*60 so the hex lines up with the roller's socket


def assembly(include_text=True):
    """All parts placed in frame coordinates. Returns {name: (Manifold, colour)}."""
    P = {}
    P["frame"] = (frame(), "#3d7ea6")
    P["infeed_guide"] = (infeed_guide(), "#5aa0c8")
    P["male"] = (male_roller(include_text).translate((X0, 0, Z_LOWER)), "#d9d9d9")
    P["female"] = (female_roller(include_text).translate((X0, 0, Z_UPPER)), "#e8c46a")
    bb = bearing_block()
    P["block_l"] = (bb.translate((-WALL, 0, Z_UPPER)), "#f08a4b")
    P["block_r"] = (bb.translate((INNER_W, 0, Z_UPPER)), "#f08a4b")
    pin = pivot_pin()
    # right wall pin: z -> -X, x (flat) -> +Z
    P["pin_male"] = (pin.transform(_M([[0, 0, -1, INNER_W + WALL + PIN_HEAD[1]], [0, 1, 0, 0], [1, 0, 0, Z_LOWER]])), "#f08a4b")
    # female pins: flat down
    P["pin_fem_l"] = (pin.transform(_M([[0, 0, 1, -WALL - PIN_HEAD[1]], [0, 1, 0, 0], [-1, 0, 0, Z_UPPER]])), "#f08a4b")
    P["pin_fem_r"] = (pin.transform(_M([[0, 0, -1, INNER_W + WALL + PIN_HEAD[1]], [0, -1, 0, 0], [-1, 0, 0, Z_UPPER]])), "#f08a4b")
    # crank: crank z -> +X, crank x,y -> Y,Z rotated by CRANK_ANGLE
    zc = CRANK_ARM_T + CRANK_BOSS[1]
    rot = crank().rotate((0, 0, CRANK_ANGLE))
    P["crank"] = (rot.transform(_M([[0, 0, 1, -WALL - zc], [1, 0, 0, 0], [0, 1, 0, Z_LOWER]])), "#f08a4b")
    a = math.radians(CRANK_ANGLE)
    hy, hz = CRANK_RADIUS * math.cos(a), CRANK_RADIUS * math.sin(a)
    P["handle"] = (crank_handle().transform(_M([[0, 0, 1, -WALL - zc - 30.0], [1, 0, 0, hy], [0, 1, 0, Z_LOWER + hz]])), "#f08a4b")
    # pressure screws: head up, tip on the block, thread phase searched
    P["screw_l"] = (place_screw(-WALL / 2), "#f08a4b")
    P["screw_r"] = (place_screw(INNER_W + WALL / 2), "#f08a4b")
    web = box(X_WEB - WEB_WIDTH / 2, X_WEB + WEB_WIDTH / 2, GUIDE_Y0 - 30, 95, WEB_Z, WEB_Z + 0.12)
    P["web"] = (web, "#f4f4f0")
    lab = Manifold.extrude(CrossSection([star_label()]), 0.1)
    P["labels"] = (union([lab.translate((X_WEB, k * LABEL_PITCH, WEB_Z + 0.12)) for k in range(-1, 2)]), "#c9a227")
    return P


_screw_cache = {}


def place_screw(cx):
    """Screw with its tip on the block top, turned so its thread sits in the frame's thread."""
    if cx in _screw_cache:
        return _screw_cache[cx]
    s = pressure_screw().rotate((180, 0, 0))          # head up, tip at z = -(8+SCREW_LEN)
    tip_z = Z_UPPER + BLOCK_H / 2
    s = s.translate((0, 0, tip_z + 8.0 + SCREW_LEN))
    beam = box(-8, 8, -8, 8, WIN_Z1, WALL_TOP) - thread_solid(THREAD_D / 2, WIN_Z1 - 0.5, WALL_TOP + 0.5, THREAD_CLEAR)
    best = None
    for ang in np.arange(0, 360, 3.0):
        v = (beam ^ s.rotate((0, 0, ang))).volume()
        if best is None or v < best[0]:
            best = (v, ang)
    m = s.rotate((0, 0, best[1])).translate((cx, 0, 0))
    _screw_cache[cx] = m
    return m


def check_mesh(include_text=True, step_deg=2.0, span_deg=180.0):
    """Turn both rollers through the nip and report any overlap volume."""
    male = male_roller(include_text)
    female = female_roller(include_text)
    worst = 0.0
    for a in np.arange(-span_deg, span_deg + 1e-9, step_deg):
        m = male.rotate((-a, 0, 0)).translate((0, 0, Z_LOWER))
        f = female.rotate((a, 0, 0)).translate((0, 0, Z_UPPER))
        v = (m ^ f).volume()
        worst = max(worst, v)
        if v > 1e-3:
            print(f"  overlap at {a:+.1f} deg: {v:.4f} mm3")
    print(f"rollers: max overlap over +/-{span_deg} deg: {worst:.5f} mm3")
    return worst


def check_assembly(include_text=True):
    import itertools
    P = assembly(include_text)
    names = [n for n in P if n not in ("web", "labels")]
    bad = 0
    for a, b in itertools.combinations(names, 2):
        v = (P[a][0] ^ P[b][0]).volume()
        if v > 0.01:
            print(f"  collision {a} x {b}: {v:.3f} mm3")
            bad += 1
    print(f"assembly: {bad} collisions")
    return bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-text", action="store_true")
    ap.add_argument("--rollers-only", action="store_true")
    ap.add_argument("--out", default=str(ROOT / "stl"))
    a = ap.parse_args()
    build_all(Path(a.out), include_text=not a.no_text, frame_parts=not a.rollers_only)
