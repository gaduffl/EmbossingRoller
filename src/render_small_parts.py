"""Render the small printed parts side by side (images/small_parts.png)."""
import json
import subprocess
from pathlib import Path

import build

ROOT = Path(__file__).resolve().parent.parent
T = Path("/tmp/emboss_render")


def main():
    T.mkdir(exist_ok=True)
    parts = [("pivot_pin", build.pivot_pin(), 0), ("crank", build.crank(), 52),
             ("crank_handle", build.crank_handle(), 112), ("pressure_screw", build.pressure_screw(), 145),
             ("bearing_block", build.bearing_block().rotate((0, -90, 0)), 178)]
    plist = []
    for n, m, x in parts:
        bb = m.bounding_box()
        m = m.translate((x - (bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2]))
        f = T / f"sp_{n}.stl"
        build.export(m, f)
        plist.append({"file": str(f), "color": "#f08a4b", "rough": 0.5})
    view = dict(out=str(ROOT / "images" / "small_parts.png"), width=1600, height=700, parts=plist,
                eye=[90, -200, 110], target=[90, 0, 12], fov=30, light=[-1, -2, 3])
    (T / "sp.json").write_text(json.dumps({"views": [view]}))
    subprocess.run(["node", str(ROOT / "tools" / "render.mjs"), str(T / "sp.json")], check=True)


if __name__ == "__main__":
    main()
