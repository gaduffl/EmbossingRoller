"""Render preview images (needs node + playwright + three.js, see tools/).

cd tools && npm install && cd ../src && python3 render_previews.py --orig DIR
"""
import argparse
import json
import math
import subprocess
from pathlib import Path

import numpy as np
from manifold3d import Manifold, CrossSection

import build as B

ROOT = Path(__file__).resolve().parent.parent
TMP = Path("/tmp/emboss_render")
STRIP_DRAWN = 0.2          # strip thickness in the pictures

COL = {"body": "#3d7fc4", "lid": "#3d7fc4", "gear1": "#f2b134", "gear2": "#f2b134", "gear3": "#f2b134",
       "gear4": "#f2b134", "knob": "#3d7fc4", "male": "#d9d9d9", "counter": "#4f9e8f",
       "bush_bottom": "#f4f4f4", "bush_top": "#f4f4f4", "liner": "#f4f1ea", "labels": "#e9bd45"}


def star(r_in, r_out, n=36):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / n
        pts.append((r * math.cos(a), r * math.sin(a)))
    return np.array(pts)


def strip(y0=-10.0, y1=90.0):
    """Liner (in the nip plane) with gold labels on the -X side, which faces the
    TPU counter roller.  The strip starts just past the nip (y0) so the front of
    both rollers stays visible."""
    t = STRIP_DRAWN
    z0 = B.SLOT_BOTTOM_Z
    liner = B.box(-t / 2 + 0.08, t / 2, y0, y1, z0, z0 + B.WEB_WIDTH)
    s = Manifold.extrude(CrossSection([star(B.LABEL_INNER_D / 2, B.LABEL_INNER_D / 2 + 2.5)]), 0.08)
    # star in the y/z plane, on the -X face
    s = s.rotate((0, 90, 0)).translate((-t / 2, 0, z0 + B.WEB_WIDTH / 2))
    labels = B.union([s.translate((0, y, 0)) for y in (B.LABEL_PITCH / 2, 1.5 * B.LABEL_PITCH)])
    labels = labels ^ B.box(-1, 1, y0, y1, 0, 100)
    return liner, labels


def main(orig, renderer, only=None):
    TMP.mkdir(exist_ok=True)
    parts = B.remix(orig)
    male, counter = B.male_roller(), B.counter_roller()
    # logos facing -y (towards the viewer), smooth land at the nip
    asm = B.assembly_bushings(parts, male, counter, theta=90.0)
    asm["knob"] = parts["knob"].translate((B.CENTER / 2, 0, 0))
    # the TPU roller is drawn pushed back onto the strip; in the embosser it is
    # squeezed by the logo roller instead
    t = STRIP_DRAWN
    push = -B.CENTER / 2 + B.COUNTER_D / 2 + t / 2
    asm["counter"] = asm["counter"].translate((-push, 0, 0))
    liner, labels = strip()
    asm["liner"], asm["labels"] = liner, labels

    files = {}

    def save(name, m):
        f = TMP / f"{name}.stl"
        B.export(m, f)
        files[name] = str(f)

    for n, m in asm.items():
        save(n, m)
    # exploded: lift gear 4, the top bushing, the lid and the knob
    knob_z = B.BODY_TOP_Z + B.LID_CEILING
    save("gear4_up", asm["gear4"].translate((0, 0, 30)))
    save("bush_top_up", asm["bush_top"].translate((0, 0, 30)))
    save("lid_up", asm["lid"].translate((0, 0, 55)))
    kb = parts["knob"].bounding_box()
    save("knob_up", parts["knob"].translate((B.CENTER / 2, 0, knob_z + 62 - kb[2])))
    save("male_alone", male)
    save("gear2_alone", parts["gear2"])
    save("gear4_alone", parts["gear4"].translate((44, 0, 0)))
    save("male_bottom", B.flip(male).translate((0, 48, 20)))
    save("male_top", male.translate((44, 48, -40)))
    # TPU counter roller on its two bushings, exploded upwards
    bush = B.bushing()
    h = B.GEAR_FACE_Z + B.COUNTER_LIFT
    L = B.ROLLER_LEN - 3 * B.COUNTER_LIFT
    half = B.box(-30, 30, 0, 30, -10, 200)      # cut away the front half to show the bores
    save("cx_bush_bottom", bush ^ half)
    save("cx_roller", counter.translate((0, 0, h + 18)) ^ half)
    save("cx_bush_top", B.flip(bush).translate((0, 0, h + L + 0.2 + h + 36)) ^ half)

    def P(names, **over):
        out = []
        for n in names:
            key = n.replace("_up", "")
            d = {"file": files[n], "color": COL.get(key, "#cccccc")}
            if key == "labels":
                d.update(metal=0.25, rough=0.4)
            if key == "counter":
                d.update(rough=0.7)
            d.update(over.get(n, {}))
            out.append(d)
        return out

    img = ROOT / "images"
    img.mkdir(exist_ok=True)
    views = [
        dict(out=str(img / "assembly_exploded.png"), width=1300, height=1450,
             parts=P(["body", "gear2", "bush_bottom", "male", "counter", "gear4_up", "bush_top_up", "lid_up",
                      "knob_up"], body={"opacity": 0.35}, lid_up={"opacity": 0.55}),
             eye=[-150, -270, 230], target=[0, 0, 92], fov=38),
        dict(out=str(img / "rollers_nip.png"), width=1300, height=1000,
             parts=P(["gear2", "bush_bottom", "male", "counter", "gear4", "bush_top", "liner", "labels"]),
             eye=[-160, -150, 110], target=[0, 8, 42], fov=32),
        dict(out=str(img / "male_roller_logo.png"), width=1100, height=1100,
             parts=[{"file": files["male_alone"], "color": "#d0d0d0", "rough": 0.4}],
             eye=[140, 0, 30], target=[0, 0, 30], fov=27, light=[1, -0.6, 1.2]),
        dict(out=str(img / "keyed_gears_and_sockets.png"), width=1300, height=1000,
             parts=[{"file": files["gear2_alone"], "color": COL["gear2"]},
                    {"file": files["gear4_alone"], "color": COL["gear4"]},
                    {"file": files["male_bottom"], "color": "#d0d0d0"},
                    {"file": files["male_top"], "color": "#d0d0d0"}],
             eye=[22, -60, 150], target=[22, 24, 10], fov=34, light=[-0.5, -1, 3]),
        dict(out=str(img / "counter_on_bushings.png"), width=900, height=1300,
             parts=[{"file": files["cx_bush_bottom"], "color": "#f4f4f4"},
                    {"file": files["cx_roller"], "color": COL["counter"], "rough": 0.7},
                    {"file": files["cx_bush_top"], "color": "#f4f4f4"}],
             eye=[70, -230, 120], target=[0, 0, 62], fov=34, light=[0.8, -1, 1.5]),
    ]
    if only:
        views = [v for v in views if any(o in v["out"] for o in only.split(","))]
    scene = TMP / "scene.json"
    scene.write_text(json.dumps({"views": views}))
    subprocess.run(["node", renderer, str(scene)], check=True, cwd=str(Path(renderer).parent))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--orig", type=Path, required=True)
    ap.add_argument("--renderer", default=str(ROOT / "tools" / "render.mjs"))
    ap.add_argument("--only", help="render only the views whose file name contains this")
    a = ap.parse_args()
    main(a.orig, a.renderer, a.only)
