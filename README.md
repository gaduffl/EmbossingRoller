# EmbossingRoller

Logo rollers for the MakerWorld **Business Card Embosser**, so it presses the
*Prägestempel* logo into the gold star labels while they are still on their
roll. Feed the label strip through the card slot, turn the knob, and every
label gets a raised logo in the middle.

The embosser itself is the original design, scaled to **113.77 % in X and Y**
(height unchanged). The new parts are the logo roller and a TPU counter roller
that turns freely on two small PLA hubs.

![Exploded view](images/assembly_exploded.png)

| Logo roller (raised logo) | TPU counter roller on its two hubs |
|---|---|
| ![logo roller](images/male_roller_logo.png) | ![TPU counter roller](images/tpu_counter_free.png) |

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
| `stl/roller_counter_TPU_free_D35.7.stl` | 1 | Counter roller, **TPU 98A**. D35.4 and D36.0 are a softer and a firmer version, see [Counter roller](#counter-roller) |
| `stl/tpu_hub.stl` | 2 | PLA. The counter roller turns on them |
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
* `roller_male_logo_no_text.stl`: the logo roller without the two text lines.
  Use it if the small text doesn't come out cleanly.

## Counter roller

Measured on the first build: the strip (label and liner) is **0.12 mm** thick,
and when the two rollers are pushed apart there is a gap of about **0.5 mm**
between them. That is the play of the original design: each gear has 0.23 mm
of play on its pin and each key 0.11 mm in its socket, on both rollers.

A counter roller that is driven by the gears has to be exactly as big as the
logo roller. If it is bigger, it runs faster than the strip and the logo drifts
along the labels. So it can't take up the play, and the strip passes without
pressure. That is why the first TPU roller pressed nothing.

The **free counter roller** isn't driven by the gears. It turns freely on two
PLA hubs that sit on the gear keys, so it rolls with the strip, and the logo
roller alone sets how fast the strip moves. That lets it be bigger than the
logo roller: it pushes the play out and still presses on the strip.

| File | Diameter | Presses into the strip, between the logos / on the logo |
|---|---|---|
| `roller_counter_TPU_free_D35.4.stl` | 35.4 mm | 0.06 / 0.66 mm (softer) |
| `roller_counter_TPU_free_D35.7.stl` | **35.7 mm** | 0.21 / 0.81 mm (start with this one) |
| `roller_counter_TPU_free_D36.0.stl` | 36.0 mm | 0.36 / 0.96 mm (firmer) |

The pressing depths assume the 0.5 mm gap you measured. Print the 35.7 first;
[Print settings](#print-settings-bambu-p1s-02-mm-nozzle) says when to switch.

The logo roller presses every stroke into the TPU, the letters included. This is
how labels are embossed with a single die against a urethane counter roll.
Expect raised letters with soft edges.

The hard PLA counter roller with the recessed logo (`roller_female_counter.stl`)
doesn't work in this frame with a 0.12 mm strip: with 0.5 mm of play, only
about 0.1 mm of the 0.6 mm logo reaches into its recess.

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
* Print it standing, either end up, 0.2 mm layers, **4 walls, 15 % gyroid**,
  5 top and bottom layers. Put the seam into one of the two grooves.
* Measure the print with calipers. If it is 0.1 mm or more under its size,
  print the next bigger one.

Then adjust it on the first strips:
* The strip slips, or the logo is too faint: D36.0, or 20 % infill.
* The knob turns very hard, the lid lifts, or the gold cracks at the letter
  edges: D35.4, or 10 % infill.
* The infill pattern shows on the labels: 5 walls.

**Hubs** (2×). PLA, standing, 0.2 mm layers, 4 walls, 40 % infill, any nozzle.
They have to slide onto the gear keys without force and turn in the TPU roller
with a little play.

**Embosser parts.** Print them in the orientation of the files, the same way as
the original. They don't need the fine nozzle: if you have a 0.4 mm nozzle,
use it for these to save time. Grease the gears, as the original instructions
say.

## Assembly

![Keyed gears and sockets](images/keyed_gears_and_sockets.png)

1. Put **gear 1** (dot) and **gear 2** (stripe) on the two pins in the floor,
   keys up. Mesh them so the dot and the stripe on their undersides face each
   other, as in the original instructions.
2. Slide the **logo roller** onto one bottom gear. The end with the **arrows
   goes up**. It fits its gear only one way: the filled corner in the socket
   has to meet the chamfered corner of the key. Upside down it doesn't fit at
   all.
3. Slide a **hub** onto the key of the other bottom gear. Grease the outside of
   both hubs, with the same grease as the gears.
4. Put the **TPU roller** over that hub, either end up, and push the second hub
   into its top end. The TPU roller presses against the logo roller: that is
   intended.
5. Put **gear 4** (knob) and **gear 3** (dot) on top, keys down: one key goes
   into the logo roller, the other into the top hub. The knob can go on either
   side.
6. Lid on, knob in, as in the original.
7. Turn the knob a few times without a strip. The TPU roller should roll along
   with the logo roller.

The fit was checked in the model (`python3 build.py --orig ... --check`):
* No parts overlap in the assembly.
* Gears and rollers turn without touching, checked in 2° steps.
* The logo roller is blocked in the 3 wrong turns and upside down in all 4.
* The hubs fit all four gear keys. The TPU roller (all three sizes) touches
  nothing but the logo roller, also when it is pushed 0.8 mm away from it.

## Embossing

* **Gold labels face the TPU counter roller** (the green one in the pictures).
  The liner side faces the logo roller.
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
The size of the free TPU roller doesn't matter for this.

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
| Gap between the rollers pushed apart (measured) | about 0.5 | Play of gears and keys |
| TPU counter roller | Ø35.7 | Ø35.4 / Ø36.0 for softer / firmer. Bores Ø22.8 for the Ø22.4 hubs |
| Logo diameter (outer ring) | 42.0 | 2 mm margin to the 46 mm inner edge |
| Logo relief | 0.60 high | 0.12 mm draft at the base |
| Counter recess (hard roller, not used) | 0.60 deep | 0.47 mm wider all round, for the strip and about ±0.14 mm of gear backlash. The floor is 0.114 mm from the top of the logo, the same as the gap between the rollers. |
| Gap between the rollers (design) | 0.114 | The original 0.10 mm, scaled |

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
* `STRIP_MEASURED`, `GAP_MEASURED` and `FREE_DIAMETERS` for the TPU counter
  roller. `WEB_THICKNESS` is only used for the hard counter roller.
* `PITCH_CORRECTION` scales the rollers only, as an alternative to the slicer
  scaling in Calibration.
