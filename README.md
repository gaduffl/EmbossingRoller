# EmbossingRoller

Logo rollers for the MakerWorld **Business Card Embosser**, so it presses the
*Prägestempel* logo into the gold star labels while they are still on their
roll. Feed the label strip through the card slot, turn the knob, and every
label gets a raised logo in the middle.

The embosser itself is the original design, scaled to **113.77 % in X and Y**
(height unchanged). Only two of its parts are new: the logo roller and the
counter roller.

![Exploded view](images/assembly_exploded.png)

| Logo roller (raised logo) | Counter roller (recessed, mirrored) |
|---|---|
| ![logo roller](images/male_roller_logo.png) | ![counter roller](images/female_roller_logo.png) |

![Rollers at the nip](images/rollers_nip.png)

## Credit and licence

Base design: [Business Card Embosser – Level up your cards](https://makerworld.com/models/148536)
by **Makerspace.Online**, licensed
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The files in `stl/makerworld_113.8/` are a remix of it: scaled 113.77 % in X/Y,
and the gear keys have chamfered corners. They are under the same licence:
keep the credit, share alike, and **do not sell the files or printed embossers**.

## Why the embosser is scaled

| | Original | Scaled |
|---|---|---|
| Roller diameter | 30.00 mm | **34.13 mm** |
| Strip moved per turn | 94.25 mm = 1.76 labels | **107.22 mm = 2 labels** |
| Logos per roller | – | 2 |

The labels sit 53.61 mm apart (label 1 to label 10 = 482.5 mm, 9 gaps). For the
logo to land on every label, the roller circumference must be a whole number of
labels. At the original size a logo would shift about 6.5 mm on each label. At
113.77 % the rollers carry exactly two labels per turn.

The height is not scaled, so the card slot is still 56 mm tall and takes the
54 mm liner.

## What to print

| File | Qty | Notes |
|---|---|---|
| `stl/roller_male_logo.stl` | 1 | Logo roller, raised logo |
| `stl/roller_female_counter.stl` **or** `stl/roller_female_counter_TPU.stl` | 1 | Counter roller: hard (PLA) with recessed logo, or soft (TPU) and plain. See [About the text](#about-the-text) |
| `stl/makerworld_113.8/body.stl` | 1 | |
| `stl/makerworld_113.8/lid.stl` | 1 | |
| `stl/makerworld_113.8/gear1_bottom_dot.stl` | 1 | Bottom, 1 chamfered key corner |
| `stl/makerworld_113.8/gear2_bottom_stripe.stl` | 1 | Bottom, 1 chamfered key corner |
| `stl/makerworld_113.8/gear3_top_dot.stl` | 1 | Top, 2 chamfered key corners |
| `stl/makerworld_113.8/gear4_top_knob.stl` | 1 | Top, 2 chamfered key corners, takes the knob |
| `stl/makerworld_113.8/knob.stl` or `extended_handle.stl` | 1 | |

* All files are already at the right size. **Do not scale them again** in the slicer.
* Use these gears, not the original ones scaled: the logo rollers only fit
  the chamfered keys.
* `roller_*_no_text.stl`: the same rollers without the two text lines. Use them
  if the small text doesn't come out cleanly.

## About the text

The counter roller can't have separate letters. The strip is about 0.2 mm
thick and needs room on both sides of every stroke. The letters are only 0.3 to
0.5 mm apart, so in the hard counter roller they run together into one pocket
per text line. The ring and the monogram are big enough to get a proper
matching recess.

Two counter rollers to choose from:

* **Hard, PLA** (`roller_female_counter.stl`). The ring and the monogram come
  out crisp. Each letter presses the strip against the floor of the pocket,
  0.11 mm away, like the bumps of the original pattern rollers do. The text will
  probably show as a raised band with the letters pressed into it, rather than
  as separate raised letters.
* **Soft, TPU** (`roller_female_counter_TPU.stl`). A plain roller, no recesses.
  The logo roller presses every stroke into it, the letters included. This is
  how labels are embossed with a single die against a urethane counter roll.
  Expect separate raised letters, with softer edges on the ring and the
  monogram than the hard roller gives.

Both fit the same gears. Start with whichever you can print more easily, and
try the other if the text isn't good enough. If neither gives readable text,
use the `_no_text` rollers.

## Print settings (Bambu P1S, 0.2 mm nozzle)

**Rollers.** Print them standing, as exported, with the end that has the arrows
on top.
* Layer height 0.08 mm, 3 walls, 25 % gyroid infill, PLA or PETG, no supports.
* Outer wall at about 50 mm/s for crisp text.
* Seam: each roller has two shallow vertical grooves halfway between the
  logos. Paint the seam into one of them (seam painting), or use *Aligned* and
  check the preview. A seam on the logo side would press a line into the labels.

**TPU counter roller.** Use **TPU 98A** (of 98A and 85A, start with 98A):
* It prints with the standard 0.4 mm nozzle. Bambu doesn't recommend the
  0.2 mm nozzle for any TPU, and for its TPU 85A on the P series it lists only
  0.6 and 0.8 mm nozzles.
* The roller is held only by the two square keys. A very soft roller gives way
  and bends away from the logo roller in the middle, where the logo is, and it
  is too soft to press the strip around 0.4 mm letters.

Settings in Bambu Studio for the P1S with the 0.4 mm nozzle:
* Dry the spool first (as the label says; Bambu gives 70 °C for 8 h for its
  TPU). Feed it from the external spool holder, not the AMS.
* Preset *Generic TPU* or *Bambu TPU 95A*. Nozzle temperature as on the spool
  (usually 220–240 °C). Bed 35 °C on the textured PEI plate without glue; on a
  smooth plate use glue stick so the part comes off.
* Max volumetric speed 4 mm³/s to start, up to 6 mm³/s if it prints cleanly.
* Print it standing, arrows up, 0.2 mm layers, **4 walls, 10 % gyroid**, 5 top
  and bottom layers. Put the seam into a groove, as for the other rollers.

Walls and infill set how hard the roller is as much as the filament does:
* The knob turns very hard, the lid lifts, or the gold cracks at the letter
  edges: print it with 3 walls, then with 5 % infill.
* The logo is too faint: 5 walls, or 20 % infill.
* The infill pattern shows on the labels: more walls.

Use the TPU 85A only if 98A is still too hard with 3 walls and 5 % infill. It
needs a 0.6 mm nozzle, the spool above the toolhead, and about 2 mm³/s.

**Embosser parts.** Print them in the orientation of the files, the same way as
the original. They don't need the fine nozzle: if you have a 0.4 mm nozzle,
use it for these to save time. Grease the gears, as the original instructions
say.

## Assembly

![Keyed gears and sockets](images/keyed_gears_and_sockets.png)

1. Put **gear 1** (dot) and **gear 2** (stripe) on the two pins in the floor,
   keys up. Mesh them so the dot and the stripe on their undersides face each
   other, as in the original instructions.
2. Slide the **logo roller** onto one bottom gear and the **counter roller**
   onto the other. The end with the **arrows goes up**. Each roller fits its
   gear only one way: the filled corner in the socket has to meet the chamfered
   corner of the key. Upside down it doesn't fit at all.
3. **Check:** turn the gears until an arrow on one roller points at the other
   roller. An arrow on the other roller must point straight back. If it is off
   by a tooth, lift one roller with its gear and mesh it again.
4. Decide which side the knob goes. Put **gear 4** (knob) on that roller and
   **gear 3** (dot) on the other, keys down. Two orientations fit, and both are
   right.
5. Lid on, knob in, as in the original.

The fit was checked in the model (`python3 build.py --orig ... --check`):
* No parts overlap in the assembly.
* Gears and rollers turn without touching, checked in 2° steps.
* The logo roller is blocked in the 3 wrong turns and upside down in all 4.
* Sensitivity check: the same test does collide when the counter roller is one
  tooth (9 mm³) or 1 mm in height (6 mm³) off.

## Embossing

* **Gold labels face the counter roller** (the blue one in the pictures). The
  liner side faces the logo roller.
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

The rollers move exactly 2 labels per turn only if they print at exactly
34.13 mm. A 0.1 mm error shifts the logo by about 0.16 mm per label.

1. Run 21 labels.
2. Measure from the 1st to the 21st **label** centre (L_label) and from the
   1st to the 21st **logo** centre (L_logo).
3. If they differ by more than a millimetre or two, reprint **both rollers**
   scaled in X and Y by `L_label / L_logo`, Z 100 %.

   Example: L_label = 1072.2 mm and L_logo = 1075.0 mm gives 99.74 %.

## Dimensions used

| Value | mm | Note |
|---|---|---|
| Label pitch (centre to centre) | **53.61** | Label 1 to label 10 = 482.5 mm |
| Label inner diameter (base of teeth) | 46.0 | |
| Liner width | 54.0 | |
| Strip thickness assumed | 0.20 | Label + adhesive + liner |
| Logo diameter (outer ring) | 42.0 | 2 mm margin to the 46 mm inner edge |
| Logo relief | 0.60 high | 0.12 mm draft at the base |
| Counter recess (hard roller) | 0.60 deep | 0.47 mm wider all round, for the strip and about ±0.14 mm of gear backlash. The floor is 0.114 mm from the top of the logo, the same as the gap between the rollers. |
| Gap between the rollers | 0.114 | The original 0.10 mm, scaled |

Measured from the original files: rollers Ø30 × 60 mm, 12 mm square sockets
11 mm deep, gears with 24 teeth (module 1.24), roller axes 30.10 mm apart,
card slot from 15.15 mm to 71.1 mm above the floor of the body.

## Rebuilding

Python 3 with `manifold3d`, `shapely`, `trimesh`, `svgelements`, `fonttools`
and `uharfbuzz`. The logo text uses Liberation Sans, which has Arial's metrics.

```sh
cd src
python3 build.py                               # logo rollers only
python3 build.py --orig "path/to/original STLs" # + scaled embosser parts
python3 build.py --orig "path/to/original STLs" --check
python3 build.py --no-text                     # rollers without the text lines
python3 render_previews.py --orig "path/to/original STLs"   # images (needs tools/: npm install)
```

The original STLs come from the MakerWorld download, unzipped.

Settings at the top of `src/build.py`:
* `LOGO_DIAMETER`, `LOGO_ROTATION` and `RELIEF_HEIGHT` for the logo.
* `WEB_THICKNESS` for the strip.
* `PITCH_CORRECTION` scales the rollers only, as an alternative to the slicer
  scaling in Calibration.
