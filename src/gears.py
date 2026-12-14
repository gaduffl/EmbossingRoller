"""Simple involute spur gear outline (2D, centred on the origin)."""
import math
import numpy as np


def involute_gear(module, teeth, pressure_angle=20.0, backlash=0.2,
                  addendum=1.0, dedendum=1.25, phase_deg=0.0, steps=10):
    """Return an Nx2 CCW outline of a spur gear.

    phase_deg = angle of the centre of tooth 0.
    backlash  = total backlash at the pitch circle (mm), taken off the tooth.
    """
    a = math.radians(pressure_angle)
    rp = module * teeth / 2.0
    rb = rp * math.cos(a)
    ra = rp + addendum * module
    rf = rp - dedendum * module

    def inv(r):
        if r <= rb:
            return 0.0
        b = math.acos(rb / r)
        return math.tan(b) - b

    # half tooth angle at pitch circle
    half_p = (math.pi * module / 2.0 - backlash) / (2.0 * rp)

    def half(r):
        return half_p + inv(rp) - inv(max(r, rb))

    r_start = max(rb, rf)
    radii = np.linspace(r_start, ra, steps)
    pts = []
    pitch_ang = 2 * math.pi / teeth
    ph = math.radians(phase_deg)
    for k in range(teeth):
        c = ph + k * pitch_ang
        # root from previous gap (at rf) up the leading flank (angle c - half)
        if rf < rb:
            pts.append((rf, c - half(rb)))
        for r in radii:
            pts.append((r, c - half(r)))
        # tip
        h_tip = half(ra)
        for t in np.linspace(-h_tip, h_tip, 4)[1:-1]:
            pts.append((ra, c + t))
        for r in radii[::-1]:
            pts.append((r, c + half(r)))
        if rf < rb:
            pts.append((rf, c + half(rb)))
        # root arc to the next tooth
        nxt = c + pitch_ang
        a0 = c + half(r_start)
        a1 = nxt - half(r_start)
        for t in np.linspace(a0, a1, 5)[1:-1]:
            pts.append((rf, t))
    out = np.array([[r * math.cos(t), r * math.sin(t)] for r, t in pts])
    return out
