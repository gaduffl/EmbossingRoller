"""Render preview images of the assembly (needs node + playwright + three.js).

cd tools && npm install && cd ../src && python3 render_previews.py ../tools/render.mjs
"""
import json
import subprocess
import sys
from pathlib import Path

import build

ROOT = Path(__file__).resolve().parent.parent
TMP = Path("/tmp/emboss_render")


def main(renderer):
    TMP.mkdir(exist_ok=True)
    parts = build.assembly()
    files = {}
    for name, (m, col) in parts.items():
        f = TMP / f"{name}.stl"
        build.export(m, f)
        files[name] = (str(f), col)

    def P(names, **kw):
        out = []
        for n in names:
            f, c = files[n]
            d = {"file": f, "color": c}
            if n == "labels":
                d.update(metal=0.6, rough=0.35)
            d.update(kw.get(n, {}))
            out.append(d)
        return out

    allp = list(files)
    xc = build.X_WEB
    zc = (build.Z_LOWER + build.Z_UPPER) / 2
    img = ROOT / "images"
    img.mkdir(exist_ok=True)
    views = [
        dict(out=str(img / "assembly.png"), width=1400, height=1050, parts=P(allp),
             eye=[xc - 260, -300, zc + 190], target=[xc - 5, -5, zc - 15], fov=30),
        dict(out=str(img / "rollers_nip.png"), width=1400, height=1050,
             parts=P(["male", "female", "web", "labels", "pin_male", "pin_fem_l", "pin_fem_r", "crank", "handle"]),
             eye=[xc + 120, -150, zc + 60], target=[xc, 0, zc], fov=28),
        dict(out=str(img / "gears_timing_marks.png"), width=1000, height=1000,
             parts=P(["male", "female", "web", "labels"]),
             eye=[400, 60, zc + 40], target=[build.X0 + build.ROLLER_LEN, 0, zc], fov=10, light=[1, 0.6, 2.5]),
    ]
    # single rollers, close-up on the logo
    male = build.male_roller()
    fem = build.female_roller()
    build.export(male.translate((0, 0, 0)), TMP / "male_alone.stl")
    build.export(fem.translate((0, 0, 0)), TMP / "female_alone.stl")
    views += [
        dict(out=str(img / "male_roller_logo.png"), width=1200, height=900,
             parts=[{"file": str(TMP / "male_alone.stl"), "color": "#d0d0d0", "rough": 0.4}],
             eye=[build.FACE_CENTER, -12, 140], target=[build.FACE_CENTER, 0, 0], fov=24, up=[-1, 0, 0], light=[0.4, -1, 3]),
        dict(out=str(img / "female_roller_logo.png"), width=1200, height=900,
             parts=[{"file": str(TMP / "female_alone.stl"), "color": "#e8c46a", "rough": 0.45}],
             eye=[build.FACE_CENTER, -12, -140], target=[build.FACE_CENTER, 0, 0], fov=24, up=[-1, 0, 0], light=[0.4, -1, -3]),
    ]
    scene = TMP / "scene.json"
    scene.write_text(json.dumps({"views": views}))
    subprocess.run(["node", renderer, str(scene)], check=True, cwd=str(Path(renderer).parent))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "tools" / "render.mjs"))
