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

COL = {"body": "#3d7fc4", "lid": "#3d7fc4", "gear1": "#f2b134", "gear2": "#f2b134", "gear3": "#f2b134",
       "gear4": "#f2b134", "knob": "#3d7fc4", "male": "#d9d9d9", "female": "#4f9e8f",
       "liner": "#f4f1ea", "labels": "#e9bd45"}


def star(r_in, r_out, n=36):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / n
        pts.append((r * math.cos(a), r * math.sin(a)))
    return np.array(pts)


def strip():
    """Liner (in the nip plane) with gold labels on the side facing the counter roller."""
    t = B.WEB_THICKNESS
    z0 = B.SLOT_BOTTOM_Z
    liner = B.box(-t / 2, t / 2 - 0.08, -80, 80, z0, z0 + B.WEB_WIDTH)
    s = Manifold.extrude(CrossSection([star(B.LABEL_INNER_D / 2, B.LABEL_INNER_D / 2 + 2.5)]), 0.08)
    # star in the y/z plane, on the +X face
    s = s.rotate((0, 90, 0)).translate((t / 2 - 0.08, 0, z0 + B.WEB_WIDTH / 2))
    labels = B.union([s.translate((0, k * B.LABEL_PITCH, 0)) for k in (-1, 0, 1)])
    return liner, labels


def main(orig, renderer, only=None):
    TMP.mkdir(exist_ok=True)
    parts = B.remix(orig)
    male, fem = B.male_roller(), B.free_tpu_roller()   # counter roller: free TPU roller
    asm = B.assembly(parts, 0.0, male, fem)
    asm["knob"] = parts["knob"].translate((B.CENTER / 2, 0, 0))
    liner, labels = strip()
    asm["liner"], asm["labels"] = liner, labels

    files = {}

    def save(name, m):
        f = TMP / f"{name}.stl"
        B.export(m, f)
        files[name] = str(f)

    for n, m in asm.items():
        save(n, m)
    # exploded: lift the top gears, the lid and the knob
    knob_z = B.BODY_TOP_Z + B.LID_CEILING
    save("gear3_up", asm["gear3"].translate((0, 0, 30)))
    save("gear4_up", asm["gear4"].translate((0, 0, 30)))
    save("lid_up", asm["lid"].translate((0, 0, 55)))
    kb = parts["knob"].bounding_box()
    save("knob_up", parts["knob"].translate((B.CENTER / 2, 0, knob_z + 75 - kb[2])))
    save("male_alone", male)
    save("gear1_alone", parts["gear1"])
    save("gear3_alone", parts["gear3"].translate((44, 0, 0)))
    save("male_bottom", B.flip(male).translate((0, 48, 20)))
    save("male_top", male.translate((44, 48, -40)))
    # free TPU counter roller on its two hubs, exploded upwards (gear 2 below, gear 4 above)
    hub = B.tpu_hub()
    top = B.ROLLER_Z0 + B.ROLLER_LEN + B.GEAR_FACE_Z
    save("cx_gear2", parts["gear2"].translate((0, 0, B.FLOOR_Z)))
    save("cx_hub_bottom", hub.translate((0, 0, B.ROLLER_Z0 + 16)))
    save("cx_roller", B.free_tpu_roller().translate((0, 0, B.ROLLER_Z0 + 32)))
    save("cx_hub_top", hub.translate((0, 0, B.ROLLER_Z0 + B.ROLLER_LEN - B.HUB_LEN + 48)))
    save("cx_gear4", B.flip(parts["gear4"]).translate((0, 0, top + 64)))

    def P(names, **over):
        out = []
        for n in names:
            key = n.replace("_up", "")
            d = {"file": files[n], "color": COL.get(key, "#cccccc")}
            if key == "labels":
                d.update(metal=0.25, rough=0.4)
            d.update(over.get(n, {}))
            out.append(d)
        return out

    img = ROOT / "images"
    img.mkdir(exist_ok=True)
    views = [
        dict(out=str(img / "assembly_exploded.png"), width=1300, height=1300,
             parts=P(["body", "gear1", "gear2", "male", "female", "gear3_up", "gear4_up", "lid_up", "knob_up",
                      "liner", "labels"], body={"opacity": 0.35}, lid_up={"opacity": 0.55}),
             eye=[170, -260, 210], target=[0, 0, 62], fov=30),
        dict(out=str(img / "rollers_nip.png"), width=1300, height=1000,
             parts=P(["gear1", "gear2", "male", "female", "gear3", "gear4", "liner", "labels"]),
             eye=[125, -175, 115], target=[0, 0, 42], fov=30),
        dict(out=str(img / "male_roller_logo.png"), width=1100, height=1100,
             parts=[{"file": files["male_alone"], "color": "#d0d0d0", "rough": 0.4}],
             eye=[140, 0, 30], target=[0, 0, 30], fov=27, light=[1, -0.6, 1.2]),
        dict(out=str(img / "keyed_gears_and_sockets.png"), width=1300, height=1000,
             parts=[{"file": files["gear1_alone"], "color": COL["gear1"]},
                    {"file": files["gear3_alone"], "color": COL["gear3"]},
                    {"file": files["male_bottom"], "color": "#d0d0d0"},
                    {"file": files["male_top"], "color": "#d0d0d0"}],
             eye=[22, -60, 150], target=[22, 24, 10], fov=34, light=[-0.5, -1, 3]),
        dict(out=str(img / "tpu_counter_free.png"), width=900, height=1300,
             parts=[{"file": files["cx_gear2"], "color": COL["gear2"]},
                    {"file": files["cx_hub_bottom"], "color": "#f4f4f4"},
                    {"file": files["cx_roller"], "color": "#4f9e8f", "opacity": 0.55, "rough": 0.7},
                    {"file": files["cx_hub_top"], "color": "#f4f4f4"},
                    {"file": files["cx_gear4"], "color": COL["gear4"]}],
             eye=[150, -230, 150], target=[0, 0, 80], fov=34, light=[0.8, -1, 1.5]),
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
