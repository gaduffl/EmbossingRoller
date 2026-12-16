# EmbossingRoller

Logo rollers for the MakerWorld **Business Card Embosser**, so it presses the
*Prägestempel* logo into the gold star labels while they are still on their
roll. Feed the label strip through the card slot, turn the knob, and every
label gets a raised logo in the middle.

The embosser itself is the original design, scaled to **113.77 % in X and Y**
(height unchanged). The new parts are the logo roller, a TPU counter roller and
two PLA bushings the TPU roller turns on.

![Exploded view](images/assembly_exploded.png)

| Logo roller (raised logo) | TPU counter roller on its two bushings (cut open) |
|---|---|
| ![logo roller](images/male_roller_logo.png) | ![TPU counter roller](images/counter_on_bushings.png) |

![Rollers at the nip](images/rollers_nip.png)

## Credit and licence

Base design: [Business Card Embosser – Level up your cards](https://makerworld.com/models/148536)
by **Makerspace.Online**, licensed
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The files in `stl/makerworld_113.8/` are a remix of it: scaled 113.77 % in X/Y,
the gear keys have chamfered corners, and `body_bigger_counter_room.stl` has
more room for the counter roller. They are under the same licence: keep the
credit, share alike, and **do not sell the files or printed embossers**.

## Why the embosser is scaled

| | Original | Scaled |
|---|---|---|
| Roller diameter | 30.00 mm | **34.13 mm** |
| Strip moved per turn | 94.25 mm = 1.76 labels | **107.22 mm = 2 labels** |
| Logos per roller | – | 2 |

The labels sit 53.61 mm apart (label 1 to label 10 = 482.5 mm, 9 gaps). For the
logo to land on every label, the roller circumference must be a whole number of
labels. At the original size a logo would shift about 6.5 mm on each label. At
113.77 % the logo roller carries exactly two labels per turn.

The height is not scaled, so the card slot is still 56 mm tall and takes the
54 mm liner.

## What to print

| File | Qty | Notes |
|---|---|---|
| `stl/roller_male_logo.stl` | 1 | Logo roller, raised logo |
| `stl/roller_counter_TPU_D37.0.stl` | 1 | Counter roller, **TPU 98A**, see [Counter roller](#counter-roller) |
| `stl/counter_bushing.stl` | 2 | PLA. One on the pin in the floor, one on the peg in the lid. The TPU roller turns on them |
| `stl/makerworld_113.8/body.stl` | 1 | |
| `stl/makerworld_113.8/lid.stl` | 1 | |
| `stl/makerworld_113.8/gear2_bottom_stripe.stl` | 1 | Under the logo roller |
| `stl/makerworld_113.8/gear4_top_knob.stl` | 1 | On top of the logo roller, takes the knob |
| `stl/makerworld_113.8/knob.stl` or `extended_handle.stl` | 1 | |

**Bigger TPU roller (option B):** print `stl/roller_counter_TPU_D39.0_bigger_body.stl`
and `stl/makerworld_113.8/body_bigger_counter_room.stl` instead of the D37.0
roller and `body.stl`. The Ø39 roller doesn't fit the normal body.

Not needed any more: `gear1_bottom_dot.stl` and `gear3_top_dot.stl` (the
bushings take their place).

* All files are already at the right size. **Do not scale them again** in the slicer.
* Use these gears, not the original ones scaled: the logo roller only fits
  the chamfered keys.
* `roller_male_logo_no_text.stl`: the logo roller without the two text lines.
  Use it if the small text doesn't come out cleanly.

## Counter roller

Measured on the first builds: the strip (label and liner) is **0.12 mm** thick,
and the rollers could be pushed about **0.5 mm** apart. That is the play of the
original design: each gear has 0.23 mm of play on its pin and each key 0.11 mm
in its socket.

* A counter roller driven by the gears has to be exactly as big as the logo
  roller, or it runs faster than the strip and the logo drifts along the
  labels. So it can't take up the play: the first TPU roller pressed nothing.
* The second version turned freely on two hubs on the gear keys, up to Ø36.
  It still pressed far too little: its axis had the play of the gear on the
  pin, of the hub on the key and of the roller on the hub. And Ø36 is about
  as big as the body allows (the room around each roller is about Ø38).

**Now** the TPU roller turns on two PLA **bushings** that sit straight on the
pin in the floor and on the peg in the lid, with tight bores (0.08 mm). Gears
1 and 3 are gone, the gears don't mesh any more, and the logo roller moves to
the knob side: the knob turns it through gear 4, and the TPU roller rolls
along with the strip. That takes about a third of the play out, and the
bushings hold the TPU roller in the middle of its room, so it can be bigger.

| Option | TPU roller | Body | Presses into the strip, between the logos / on the logo |
|---|---|---|---|
| **A** | `roller_counter_TPU_D37.0.stl`, Ø37.0 | normal `body.stl` | 0.9–1.1 mm / 1.5–1.7 mm |
| **B** | `roller_counter_TPU_D39.0_bigger_body.stl`, Ø39.0 | `body_bigger_counter_room.stl` | 1.9–2.1 mm / 2.5–2.7 mm |

The lower number counts all the play of the design, the higher one the smaller
play you measured. The Ø36 hub version pressed about 0.1–0.4 mm. In the model
the TPU roller overlaps the logo roller by 1.32 mm (A) or 2.32 mm (B): that is
the squeeze.

`body_bigger_counter_room.stl` is the normal body with the room on the TPU
side widened from about Ø38 to Ø41.0, between 12.8 and 73 mm height. The wall there
gets thinner, 1.8 mm instead of 3.2 mm. Everything else is unchanged.

The logo roller presses every stroke into the TPU, the letters included. This
is how labels are embossed with a single die against a urethane counter roll.
Expect raised letters with soft edges.

## Print settings (Bambu P1S, 0.2 mm nozzle)

**Logo roller.** Print it standing, as exported, with the end that has the
arrows on top.
* Layer height 0.08 mm, 3 walls, 25 % gyroid infill, PLA or PETG, no supports.
* Outer wall at about 50 mm/s for crisp text.
* Seam: the roller has two shallow vertical grooves halfway between the
  logos. Paint the seam into one of them (seam painting), or use *Aligned* and
  check the preview. A seam on the logo side would press a line into the labels.

**TPU counter roller.** Use **TPU 98A** and the 0.4 mm nozzle. Bambu doesn't
recommend the 0.2 mm nozzle for any TPU, and for its TPU 85A on the P series it
lists only 0.6 and 0.8 mm nozzles.
* Dry the spool first (as the label says; Bambu gives 70 °C for 8 h for its
  TPU). Feed it from the external spool holder, not the AMS.
* Preset *Generic TPU* or *Bambu TPU 95A*. Nozzle temperature as on the spool
  (usually 220–240 °C). Bed 35 °C on the textured PEI plate without glue; on a
  smooth plate use glue stick so the part comes off.
* Max volumetric speed 4 mm³/s to start, up to 6 mm³/s if it prints cleanly.
* Print it standing, either end up, 0.2 mm layers, **3 walls, 10 % gyroid**,
  5 top and bottom layers. That is softer than before (4 walls, 15 %). Put the
  seam into one of the two grooves.
* Measure the print with calipers. It should be within 0.2 mm of its size.

Then adjust the softness on the first strips:
* The logo is too faint, or the strip slips: 4 walls and 15 % gyroid. If that
  is still too little, option B.
* The knob turns very hard, the lid lifts, or the gold cracks at the letter
  edges: 2 walls and 8 % gyroid.
* The infill pattern shows on the labels: one more wall.

**Bushings** (2×). PLA, as exported (wide end down), 0.2 mm layers, 4 walls,
40 % infill, no supports, any nozzle.
* They have to go onto the pin and the peg snugly, without wobble. If one
  doesn't go on, sand the bore lightly. Don't force it, or it cracks.

**Embosser parts.** Print them in the orientation of the files, the same way as
the original. They don't need the fine nozzle: if you have a 0.4 mm nozzle,
use it for these to save time. Grease the gears, as the original instructions
say.

## Assembly

![Keyed gears and sockets](images/keyed_gears_and_sockets.png)

The logo roller goes on the side of the knob (gear 2 below, gear 4 above). The
TPU roller goes on the other side, under the peg of the lid. If you built the
earlier version: the two rollers swap sides.

1. Put **gear 2** (stripe) on the pin in the floor on the knob side (the pin
   under the knob hole of the lid), key up. Gears 1 and 3 aren't used.
2. Put a **bushing**, wide end down, on the other pin in the floor. It sits on
   the pin without wobble.
3. Slide the **logo roller** onto gear 2. The end with the **arrows goes up**.
   It fits its gear only one way: the filled corner in the socket has to meet
   the chamfered corner of the key. Upside down it doesn't fit at all.
4. Turn the logo roller so its arrows point sideways, not at the bushing (so
   no logo faces the TPU roller).
5. Grease the narrow part of the bushing, with the same grease as the gears.
   Push the **TPU roller** down over it, either end up. On the last centimetre
   it rubs hard on the logo roller: push it all the way down. That pressure is
   intended.
6. Grease the narrow part of the second **bushing** and push it, narrow end
   first, into the top of the TPU roller.
7. Put **gear 4** (knob) on top of the logo roller, key down.
8. Lid on: its peg goes into the top bushing, the knob hole over gear 4. Knob
   in, as in the original.
9. Turn the knob a few times without a strip. The TPU roller should roll along.

**Option B:** with `body_bigger_counter_room.stl`, the TPU roller has to go into
the wider room (the side with the thinner wall). The logo roller goes on the
other side as above.

The fit was checked in the model (`python3 build.py --orig ... --check`), for
option A and option B:
* No parts overlap, except the TPU roller and the logo roller (the squeeze).
* The logo roller and its gears turn without touching the bushings, the body,
  the lid or the ends of the TPU roller, checked in 5° steps.
* The logo roller is blocked on gear 2 in the 3 wrong turns and upside down in
  all 4.
* The TPU roller touches nothing but the logo roller, also when it is pushed
  0.4 mm away from it or 0.5 mm sideways.

## Embossing

* **Gold labels face the TPU roller** (green in the pictures), on the side
  away from the knob. The liner side faces the logo roller.
* Let the bottom edge of the liner run on the bottom of the slot. The logo is
  centred on the strip for that (29.15 mm above the bottom of the roller).
* **First strip:** use a short test piece. Note where the knob's grip points,
  push the strip in until it stops, and turn through three labels.
  * If the logos are off-centre, they are all off by the same amount. Turn the
    knob backwards to take the strip out.
  * Before you push it in again, turn the knob further, or less far. A quarter
    turn of the knob moves the strip by 26.8 mm, half a label.
  * When the logos are centred, mark that knob position on the lid with a pen.
    Start every strip from there.
* With the strip at the right start position, keep turning: every label gets its logo.

## Calibration

The logo roller moves the strip exactly 2 labels per turn only if it prints at
exactly 34.13 mm. A 0.1 mm error shifts the logo by about 0.16 mm per label.
The size of the TPU roller doesn't matter for this.

1. Run 21 labels.
2. Measure from the 1st to the 21st **label** centre (L_label) and from the
   1st to the 21st **logo** centre (L_logo).
3. If they differ by more than a millimetre or two, reprint **the logo roller**
   scaled in X and Y by `L_label / L_logo`, Z 100 %.

   Example: L_label = 1072.2 mm and L_logo = 1075.0 mm gives 99.74 %.

## Dimensions used

| Value | mm | Note |
|---|---|---|
| Label pitch (centre to centre) | **53.61** | Label 1 to label 10 = 482.5 mm |
| Label inner diameter (base of teeth) | 46.0 | |
| Liner width | 54.0 | |
| Strip thickness (measured) | 0.12 | Label + adhesive + liner |
| Gap between the rollers pushed apart (measured, earlier version) | about 0.5 | Play of gears and keys |
| Logo roller | Ø34.13 | 2 labels per turn |
| Logo diameter (outer ring) | 42.0 | 2 mm margin to the 46 mm inner edge |
| Logo relief | 0.60 high | 0.12 mm draft at the base |
| Roller axes | 34.24 apart | |
| TPU roller | Ø37.0 (A) / Ø39.0 (B) × 59.4 | Bores Ø22.7 × 10.4 at both ends |
| Bushing | Ø26 base × 10.2, journal Ø22.4 × 10 | Bore Ø15.63 for the Ø15.47 pin and peg |
| Room for the TPU roller | about Ø38 (body) / Ø41.0 (bigger body) | |

Measured from the original files: rollers Ø30 × 60 mm, 12 mm square sockets
11 mm deep, gears with 24 teeth (module 1.24), roller axes 30.10 mm apart,
pins and pegs Ø13.6, card slot from 15.15 mm to 71.1 mm above the floor of the
body.

## Rebuilding

Python 3 with `manifold3d`, `shapely`, `trimesh`, `svgelements`, `fonttools`
and `uharfbuzz`. The logo text uses Liberation Sans, which has Arial's metrics.

```sh
cd src
python3 build.py                               # logo roller, TPU rollers, bushings
python3 build.py --orig "path/to/original STLs" # + scaled embosser parts
python3 build.py --orig "path/to/original STLs" --check
python3 build.py --no-text                     # logo roller without the text lines
python3 render_previews.py --orig "path/to/original STLs"   # images (needs tools/: npm install)
```

The original STLs come from the MakerWorld download, unzipped.

Settings at the top of `src/build.py`:
* `LOGO_DIAMETER`, `LOGO_ROTATION` and `RELIEF_HEIGHT` for the logo.
* `COUNTER_D`, `BIG_COUNTER_D` and `BIG_CAVITY_R` for the TPU roller and the
  bigger body; `BUSH_FIT` and `JOURNAL_CLEAR` for the bushing fits.
* `PITCH_CORRECTION` scales the logo roller only, as an alternative to the
  slicer scaling in Calibration.
