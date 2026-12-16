"""Logo rollers for the MakerWorld "Business Card Embosser", scaled for labels.

Base design: "Business Card Embosser - Level up your cards" by Makerspace.Online,
https://makerworld.com/models/148536, licensed CC BY-NC-SA 4.0.

The published rollers are 30 mm thick and move 94.2 mm of strip per turn,
which is 1.76 labels, so a logo would wander across the labels.  Every part of
the embosser is therefore scaled by SCALE_XY in X and Y (height unchanged).
The rollers become 34.13 mm thick = exactly two labels per turn, and the new
logo roller carries two logos.  A plain TPU counter roller presses the strip
against it.  It turns on two PLA bushings that sit on the pin in the floor and
the peg in the lid (see "TPU counter roller on bushings" below).

The gear keys get chamfered corners and the roller sockets matching filled
corners, so a logo roller only fits the right way round and never upside down.

Run:
    python3 build.py --orig DIR     DIR = folder with the original MakerWorld STLs:
                                     writes the scaled embosser parts + logo rollers
    python3 build.py                 logo rollers only
    python3 build.py --check         fit checks (needs --orig)

All dimensions in millimetres.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
from manifold3d import Manifold, CrossSection, OpType, Mesh
from shapely import affinity

from logo import load_logo, geom_to_contours

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "stl"
REMIX_DIR = OUT / "makerworld_113.8"

# ---------------------------------------------------------------- labels / strip
LABEL_PITCH = 482.5 / 9   # centre-to-centre distance of two labels (measured: label 1 -> 10 = 482.5 mm)
LABEL_INNER_D = 46.0      # label diameter at the base of the teeth
WEB_WIDTH = 54.0          # width of the carrier (liner)
LOGOS_PER_TURN = 2        # roller circumference = 2 x pitch
PITCH_CORRECTION = 1.000  # rollers only, after a test run (README "Calibration")

# ---------------------------------------------------------------- logo / relief
LOGO_SVG = ROOT / "logo" / "praegestempel.svg"
LOGO_DIAMETER = 42.0      # outer diameter of the logo ring on the label
LOGO_ROTATION = 0.0       # turn the logo on the label (deg, CCW as seen on the gold side)
TEXT_BOOST = 0.05         # thickens text strokes per side (0.29 -> ~0.39 mm, two 0.2 mm nozzle lines)
RELIEF_HEIGHT = 0.60      # height of the raised logo on the logo roller
RELIEF_TAPER = 0.12       # relief is this much wider at its base (draft)

# ---------------------------------------------------------------- TPU counter roller on bushings
# Tests on Dec 16: the strip (label + liner) is 0.12 mm, and the rollers can be
# pushed about 0.5 mm apart.
# 1. A counter roller turned by the gears must be exactly as big as the logo
#    roller (else it outruns the strip), so it can't take up that play.
# 2. A free counter roller on hubs on the gear keys (up to D36.0) still pressed
#    far too little: its axis had the play of the gear on its pin, of the hub
#    on the key and of the roller on the hub, on top of the logo roller's.
# Now the counter roller turns on two PLA bushings that sit straight on the pin
# in the floor and on the peg in the lid, with tight bores, in place of a bottom
# gear and gear 3.  The logo roller goes under the knob and is turned by gear 4
# alone; the gears no longer mesh.  The bushings sit at the cavity wall's
# centre, so the roller can be as big as the cavity allows.
STRIP_MEASURED = 0.12     # label + liner, measured
PLAY_LOGO = 0.34          # logo roller: gear on its pin 0.23 + key in its socket 0.11 (design values)
PIN_R = 6.80              # pin in the floor and peg in the lid (original, before scaling)
PIN_CYL = 4.99            # straight part of the pin, then a 30 deg cone ...
PIN_LEN = 8.55            # ... up to here (lid peg; the floor pin ends at 8.03)
BUSH_FIT = 0.08           # radial clearance of the bushing on the pin / peg
BUSH_BASE_R = 13.0        # bushing base, takes the place of the gear body
JOURNAL_R = 11.2          # bushing journal; the TPU roller turns on it
JOURNAL_LEN = 10.0
JOURNAL_CLEAR = 0.15      # radial clearance of the TPU roller on the journal
COUNTER_LIFT = 0.2        # counter roller sits this much above the gear faces (it overhangs the other gear)
COUNTER_D = 37.0          # TPU counter roller for the original body (cavity r 19.1)
BIG_CAVITY_R = 20.5       # optional body: bigger room for the counter roller (walls 1.8 mm)
BIG_COUNTER_D = 39.0      # TPU counter roller for that body

# ---------------------------------------------------------------- original embosser (measured)
ORIG_LAND_R = 15.0        # radius of the original pattern rollers
ORIG_CENTER = 30.10       # distance between the two roller axes
ORIG_SOCKET = 12.0        # square socket in each roller end
ORIG_KEY = 11.8           # square key on the gears ...
ORIG_KEY_CORNER_R = 8.0   # ... with its corners rounded to this radius
SOCKET_DEPTH = 11.0       # Z sizes are not scaled
ROLLER_LEN = 60.0
FLOOR_Z = 3.0             # body floor, the bottom gears stand on it
GEAR_FACE_Z = 10.0        # gear body height; the key starts here
ROLLER_Z0 = FLOOR_Z + GEAR_FACE_Z     # bottom of the rollers in the body
SLOT_BOTTOM_Z = 15.15     # lower edge of the card slot in the body
BODY_TOP_Z = 83.3
LID_CEILING = 4.0         # lid is printed upside down; its ceiling is 4 mm below the top face
BODY_NIP = (163.60, 158.1179)  # midpoint of the two pivot bosses in Embosser_Body.stl
LID_CENTER = (92.451, 158.1179)  # midpoint of boss and knob hole in Embosser_Body Top.stl

ORIG_FILES = {            # key: (file in the MakerWorld download, output name)
    "body": ("Embosser_Body.stl", "body.stl"),
    "lid": ("Embosser_Body Top.stl", "lid.stl"),
    "gear1": ("Embosser_Gear1.stl", "gear1_bottom_dot.stl"),
    "gear2": ("Embosser_Gear2.stl", "gear2_bottom_stripe.stl"),
    "gear3": ("Embosser_Gear3.stl", "gear3_top_dot.stl"),
    "gear4": ("Embosser_Gear 4.stl", "gear4_top_knob.stl"),
    "knob": ("Embosser_knob.stl", "knob.stl"),
    "handle": ("Embosser extended handle.stl", "extended_handle.stl"),
}
# angle of the key's faces relative to the teeth (tooth 0 points along +X);
# the dot / stripe marks on the gears' undersides sit at the same angle
GEAR_KEY_ANGLE = {"gear1": 7.5, "gear2": 0.0, "gear3": -7.5, "gear4": 0.0}

# ---------------------------------------------------------------- keying
# Bottom gears: one key corner chamfered, top gears: two opposite corners.
# Roller sockets: bottom one corner filled (45 deg), top two corners (135/315 deg).
# -> the logo roller fits its bottom gear only the right way round, and an
#    upside-down roller does not fit at all.
GEAR_CHAMFERS = {"gear1": (45.0,), "gear2": (45.0,), "gear3": (45.0, 225.0), "gear4": (45.0, 225.0)}
BOTTOM_FILL = (45.0,)
TOP_FILL = (135.0, 315.0)
KEY_CHAMFER = 7.4         # chamfered key corners are cut back to this distance from the axis
KEY_CHAMFER_CLEAR = 0.15  # filled socket corner stands this much further out

SEG = 512                 # circle resolution of the rollers

# ---------------------------------------------------------------- derived
SCALE_XY = LOGOS_PER_TURN * LABEL_PITCH / (2 * math.pi) / ORIG_LAND_R
R_LAND = ORIG_LAND_R * SCALE_XY * PITCH_CORRECTION   # roller surface = strip speed radius
CENTER = ORIG_CENTER * SCALE_XY
SOCKET = ORIG_SOCKET * SCALE_XY
KEY = ORIG_KEY * SCALE_XY
LAND_GAP = CENTER - 2 * R_LAND
LOGO_Z = SLOT_BOTTOM_Z + WEB_WIDTH / 2 - ROLLER_Z0   # logo centre on the roller (strip resting on the slot bottom)


# ============================================================ helpers
def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def union(parts):
    parts = [p for p in parts if p is not None]
    return Manifold.batch_boolean(parts, OpType.Add)


def revolve(profile, seg=SEG):
    """profile: (r, z) points, counter-clockwise -> solid around Z."""
    return Manifold.revolve(CrossSection([np.asarray(profile, dtype=float)]), seg)


def wrap(geom, r0, r1, sign=+1):
    """Wrap a 2D logo shape around the roller.

    geom is in logo coordinates (u right, v up, as seen on the gold face).
    u becomes arc length on the roller surface (sign=+1: counter-clockwise seen
    from above, -1: clockwise), v becomes height.  The shape is extruded
    radially from r0 to r1 and centred on the +X direction."""
    g = affinity.affine_transform(geom, [sign, 0, 0, 1, 0, LOGO_Z]).buffer(0)
    flat = Manifold.extrude(CrossSection(geom_to_contours(g)), r1 - r0).translate((0, 0, r0))
    flat = flat.refine_to_length(1.0)

    def f(p):
        s, z, r = p[:, 0], p[:, 1], p[:, 2]
        a = s / R_LAND
        return np.stack([r * np.cos(a), r * np.sin(a), z], axis=1)

    return flat.warp_batch(f)


def both_sides(m):
    """Second copy half a turn further: two logos per turn."""
    return union([m, m.rotate((0, 0, 180))])


# ============================================================ logo
def logo_shape(include_text=True):
    lg = load_logo(LOGO_SVG, LOGO_DIAMETER)
    g = lg.combined(text_boost=TEXT_BOOST, include_text=include_text)
    if LOGO_ROTATION:
        g = affinity.rotate(g, LOGO_ROTATION, origin=(0, 0))
    return g.buffer(0)


# ============================================================ rollers
def roller_blank():
    c = 0.6
    return revolve([(0, 0), (R_LAND - c, 0), (R_LAND, c), (R_LAND, ROLLER_LEN - c),
                    (R_LAND - c, ROLLER_LEN), (0, ROLLER_LEN)])


def corner_fill(angle, d):
    """Solid that fills the socket corner beyond distance d from the axis in
    direction `angle`, with a 1 mm lead-in at the socket mouth (z=0)."""
    L = 12.0
    pts = []
    for z, dd in ((-0.3, d + 1.0), (1.0, d), (SOCKET_DEPTH + 0.3, d)):
        pts += [(dd, -L, z), (dd, L, z), (dd + L, 0, z)]
    return Manifold.hull_points(np.array(pts)).rotate((0, 0, angle))


def socket(fills, top=False):
    """Square socket for a gear key, 45 deg lead-in, with filled corners."""
    h = SOCKET / 2
    pts = []
    for z, e in ((-0.1, 1.1), (0.0, 1.0), (1.0, 0.0), (SOCKET_DEPTH, 0.0)):
        pts += [(sx * (h + e), sy * (h + e), z) for sx in (-1, 1) for sy in (-1, 1)]
    cut = Manifold.hull_points(np.array(pts))
    d = KEY_CHAMFER + KEY_CHAMFER_CLEAR
    cut = Manifold.batch_boolean([cut] + [corner_fill(a, d) for a in fills], OpType.Subtract)
    if top:
        cut = cut.mirror((0, 0, 1)).translate((0, 0, ROLLER_LEN))
    return cut


def seam_grooves():
    """Shallow axial grooves halfway between the logos (= the gap between two
    labels).  With seam position 'aligned' the slicer hides the wall seam in
    one of them, so the seam never presses a line into a label."""
    w, d = 0.6, 0.35
    g = box(R_LAND - d, R_LAND + 1, -w / 2, w / 2, -1, ROLLER_LEN + 1)
    return union([g.rotate((0, 0, 90)), g.rotate((0, 0, 270))])


def arrows():
    """Arrows engraved in the top face, pointing at the two logos."""
    r0, r1, head, w_shaft, w_head, depth = SOCKET / 2 + 1.8, R_LAND - 1.4, 3.0, 1.2, 3.4, 0.4
    pts = np.array([(r0, -w_shaft / 2), (r1 - head, -w_shaft / 2), (r1 - head, -w_head / 2), (r1, 0),
                    (r1 - head, w_head / 2), (r1 - head, w_shaft / 2), (r0, w_shaft / 2)])
    a = Manifold.extrude(CrossSection([pts]), depth + 1).translate((0, 0, ROLLER_LEN - depth))
    return both_sides(a)


def keyed_sockets():
    return [socket(BOTTOM_FILL), socket(TOP_FILL, top=True)]


def male_roller(include_text=True):
    """Logo roller: raised logo, runs on the liner side of the strip."""
    g = logo_shape(include_text)
    h = RELIEF_HEIGHT
    steps = [(-0.5, h / 3, RELIEF_TAPER), (h / 3 - 0.01, 2 * h / 3, RELIEF_TAPER / 2), (2 * h / 3 - 0.01, h, 0.0)]
    layers = [wrap(g.buffer(off, join_style=1, quad_segs=6) if off else g, R_LAND + z0, R_LAND + z1, +1)
              for z0, z1, off in steps]
    m = union([roller_blank(), both_sides(union(layers))])
    return Manifold.batch_boolean([m] + keyed_sockets() + [seam_grooves(), arrows()], OpType.Subtract)


def counter_squeeze(d):
    """Design value: how far the TPU roller of diameter d presses into the strip
    between the logos, once all the play (logo roller, bushing, journal) is
    pushed out.  On the logo it is RELIEF_HEIGHT more."""
    play = PLAY_LOGO + BUSH_FIT + JOURNAL_CLEAR
    return d / 2 + R_LAND - CENTER - play + STRIP_MEASURED


def bushing():
    """PLA bushing for the TPU counter roller (print 2).  The base slides onto
    the pin in the floor or the peg in the lid, the roller turns on the journal.
    Base down (z=0) is the pin side."""
    s, c = SCALE_XY, 0.5
    h = GEAR_FACE_Z + COUNTER_LIFT
    base = revolve([(0, 0), (BUSH_BASE_R - c, 0), (BUSH_BASE_R, c), (BUSH_BASE_R, h), (0, h)], 256)
    z1 = h + JOURNAL_LEN
    journal = revolve([(0, h - 0.01), (JOURNAL_R, h - 0.01), (JOURNAL_R, z1 - c), (JOURNAL_R - c, z1), (0, z1)], 256)
    rp = PIN_R * s + BUSH_FIT
    slope = 0.577 * s                      # 30 deg cone, scaled in X/Y only
    top = PIN_LEN + 0.3                    # the lid peg can come 0.3 mm further in
    bore = revolve([(0, -0.1), (rp + 0.5, -0.1), (rp, 0.4), (rp, PIN_CYL + 0.2),
                    (rp - slope * (top - PIN_CYL - 0.2), top), (0, top)], 256)
    return union([base, journal]) - bore


def counter_roller(d=COUNTER_D):
    """TPU counter roller, plain surface, diameter d.  Round bores at both ends:
    it turns freely on the two bushings and rolls with the strip.  Either end up."""
    R = d / 2
    L = ROLLER_LEN - 3 * COUNTER_LIFT
    c = 0.8
    body = revolve([(0, 0), (R - c, 0), (R, c), (R, L - c), (R - c, L), (0, L)])
    rb, depth, e = JOURNAL_R + JOURNAL_CLEAR, JOURNAL_LEN + 0.4, 0.6
    bore = revolve([(0, -0.1), (rb + e + 0.1, -0.1), (rb, e), (rb, depth), (0, depth)])
    w, dg = 0.6, 0.35   # seam grooves, as on the logo roller
    g = box(R - dg, R + 1, -w / 2, w / 2, -1, L + 1)
    return Manifold.batch_boolean([body, bore, bore.mirror((0, 0, 1)).translate((0, 0, L)),
                                   g.rotate((0, 0, 90)), g.rotate((0, 0, 270))], OpType.Subtract)


def big_body(body):
    """The scaled body with a bigger room for the counter roller (left side,
    under the peg of the lid).  Walls there go from 3.2 to 1.8 mm."""
    cut = Manifold.cylinder(73.0 - 12.8, BIG_CAVITY_R, BIG_CAVITY_R, SEG).translate((-CENTER / 2, 0, 12.8))
    return body - cut


# ============================================================ MakerWorld parts
def load_stl(path: Path) -> Manifold:
    import trimesh
    t = trimesh.load(str(path), force="mesh")
    t.merge_vertices()
    m = Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32),
                      tri_verts=np.asarray(t.faces, np.uint32)))
    if m.status().name != "NoError":
        raise ValueError(f"{path.name}: not a closed mesh ({m.status()})")
    return m


def scaled_original(orig_dir: Path, key: str) -> Manifold:
    """Original part, centred on its reference point, scaled in X/Y."""
    m = load_stl(Path(orig_dir) / ORIG_FILES[key][0])
    if key == "body":
        cx, cy = BODY_NIP
    elif key == "lid":
        cx, cy = LID_CENTER
    else:
        b = m.bounding_box()
        cx, cy = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2
    z0 = m.bounding_box()[2]
    m = m.translate((-cx, -cy, -z0)).scale((SCALE_XY, SCALE_XY, 1.0))
    if key in GEAR_CHAMFERS:
        k = GEAR_KEY_ANGLE[key]
        cuts = [box(KEY_CHAMFER, KEY_CHAMFER + 20, -20, 20, GEAR_FACE_Z, 30).rotate((0, 0, k + a))
                for a in GEAR_CHAMFERS[key]]
        m = Manifold.batch_boolean([m] + cuts, OpType.Subtract)
    return m


def remix(orig_dir: Path) -> dict:
    return {k: scaled_original(orig_dir, k) for k in ORIG_FILES}


# ============================================================ assembly (body coordinates, nip at x=y=0)
def flip(m):
    """Turn a part upside down (180 deg about X)."""
    return m.rotate((180, 0, 0))


def assembly_bushings(parts: dict, male, counter, body=None, theta=0.0):
    """Layout with the counter roller on bushings.  Logo roller right (x>0) under
    the knob, on gear 2 (bottom) and gear 4 (top); counter roller left on two
    bushings, on the floor pin and the lid peg.  Gears 1 and 3 are not used.
    theta turns the logo roller with its two gears."""
    a, b = -CENTER / 2, CENTER / 2
    top = ROLLER_Z0 + ROLLER_LEN + GEAR_FACE_Z
    bush = bushing()
    return {
        "body": parts["body"] if body is None else body,
        "lid": flip(parts["lid"]).translate((0, 0, BODY_TOP_Z + LID_CEILING)),
        "gear2": parts["gear2"].rotate((0, 0, -GEAR_KEY_ANGLE["gear2"] + 180 + theta)).translate((b, 0, FLOOR_Z)),
        "gear4": flip(parts["gear4"]).rotate((0, 0, GEAR_KEY_ANGLE["gear4"] + 180 + theta)).translate((b, 0, top)),
        "male": male.rotate((0, 0, 180 + theta)).translate((b, 0, ROLLER_Z0)),
        "bush_bottom": bush.translate((a, 0, FLOOR_Z)),
        "bush_top": flip(bush).translate((a, 0, top)),
        "counter": counter.translate((a, 0, ROLLER_Z0 + COUNTER_LIFT)),
    }


def overlap(m1, m2):
    return (m1 ^ m2).volume()


def check(orig_dir: Path, include_text=True):
    print("== fit checks")
    parts = remix(orig_dir)
    male = male_roller(include_text)

    # the logo roller must fit gear 2 one way only
    g2 = assembly_bushings(parts, male, counter_roller(COUNTER_D))["gear2"]
    b = CENTER / 2
    m0 = male.rotate((0, 0, 180))                      # as placed by assembly_bushings
    for label, m in [("logo roller turned 90 deg", m0.rotate((0, 0, 90))),
                     ("logo roller turned 180 deg", m0.rotate((0, 0, 180))),
                     ("logo roller turned 270 deg", m0.rotate((0, 0, 270)))] + \
                    [(f"logo roller upside down, turned {r} deg",
                      flip(m0).translate((0, 0, ROLLER_LEN)).rotate((0, 0, r))) for r in (0, 90, 180, 270)]:
        v = overlap(g2, m.translate((b, 0, ROLLER_Z0)))
        print(f"  {label:36s} -> collides {v:7.2f} mm3 ({'blocked' if v > 1 else 'FITS!'})")

    # counter roller on bushings
    male0 = male
    for label, d, big in (("original body", COUNTER_D, False), ("bigger body", BIG_COUNTER_D, True)):
        print(f"== TPU counter roller D{d} on bushings, {label}")
        body = big_body(parts["body"]) if big else None
        A = assembly_bushings(parts, male0, counter_roller(d), body)
        names = list(A)
        hits = []
        for i, n1 in enumerate(names):
            for n2 in names[i + 1:]:
                if {n1, n2} == {"male", "counter"}:
                    continue
                v = overlap(A[n1], A[n2])
                if v > 0.01:
                    hits.append((n1, n2, round(v, 3)))
        print(f"  static: {hits if hits else 'no overlaps'}")
        print(f"  counter roller overlaps the logo roller by {d / 2 + R_LAND - CENTER:.2f} mm in the model; "
              f"pressed into the strip {counter_squeeze(d):.2f} mm between logos once the play is out "
              f"({counter_squeeze(d) + RELIEF_HEIGHT:.2f} mm on the logo)")
        worst = 0.0
        for t in np.arange(0, 90 + 1e-9, 5.0):
            T = assembly_bushings(parts, male0, counter_roller(d), body, theta=t)
            for k in ("gear2", "gear4", "male"):
                for o in ("bush_bottom", "bush_top", "body", "lid") + (("counter",) if k != "male" else ()):
                    worst = max(worst, overlap(T[k], T[o]))
        print(f"  logo roller and gears turned 0..90 deg: max overlap with bushings/body/lid/counter {worst:.4f} mm3")
        for dx, dy in ((-0.2, 0), (-0.4, 0), (0, 0.5), (0, -0.5)):
            f = A["counter"].translate((dx, dy, 0))
            hh = {k: round(overlap(f, A[k]), 4) for k in ("body", "lid", "gear2", "gear4")}
            print(f"  counter moved ({dx:+.1f}, {dy:+.1f}) mm: {'no contact' if not any(hh.values()) else hh}")


# ============================================================ output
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
    print(f"  {path.name:34s} {len(tm.faces):7d} tris  {bb[3]-bb[0]:6.1f} x {bb[4]-bb[1]:6.1f} x {bb[5]-bb[2]:5.1f} mm")


def summary():
    print(f"label pitch            {LABEL_PITCH:.3f} mm")
    print(f"scale X/Y              {SCALE_XY * 100:.2f} %  (Z 100 %)")
    print(f"roller diameter        {2 * R_LAND:.3f} mm  (circumference {2 * math.pi * R_LAND:.3f}, x{PITCH_CORRECTION})")
    print(f"roller axis distance   {CENTER:.3f} mm  (gap between rollers {LAND_GAP:.3f})")
    print(f"socket / key           {SOCKET:.3f} / {KEY:.3f} mm square")
    print(f"logo centre            {LOGO_Z:.2f} mm above the roller bottom")
    for d in (COUNTER_D, BIG_COUNTER_D):
        print(f"TPU counter D{d:.1f}       presses {counter_squeeze(d):.2f} mm into the strip between logos (design play)")


def build_all(orig_dir=None, include_text=True):
    summary()
    print("== logo rollers")
    sfx = "" if include_text else "_no_text"
    export(male_roller(include_text), OUT / f"roller_male_logo{sfx}.stl")
    if include_text:
        export(counter_roller(COUNTER_D), OUT / f"roller_counter_TPU_D{COUNTER_D:.1f}.stl")
        export(counter_roller(BIG_COUNTER_D), OUT / f"roller_counter_TPU_D{BIG_COUNTER_D:.1f}_bigger_body.stl")
        export(bushing(), OUT / "counter_bushing.stl")
    if orig_dir:
        print(f"== MakerWorld parts scaled {SCALE_XY * 100:.2f} % in X/Y")
        parts = remix(orig_dir)
        for k, m in parts.items():
            export(m, REMIX_DIR / ORIG_FILES[k][1])
        export(big_body(parts["body"]), REMIX_DIR / "body_bigger_counter_room.stl")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--orig", type=Path, help="folder with the original MakerWorld STLs")
    ap.add_argument("--no-text", action="store_true", help="logo without the two text lines")
    ap.add_argument("--check", action="store_true", help="run the fit checks (needs --orig)")
    ap.add_argument("--skip-build", action="store_true")
    args = ap.parse_args()
    if not args.skip_build:
        build_all(args.orig, include_text=not args.no_text)
    if args.check:
        check(args.orig, include_text=not args.no_text)
