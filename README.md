# EmbossingRoller

A hand-cranked rotary embossing tool that presses the *Prägestempel* logo into
round gold star labels while they are still on their roll. Feed the label strip
in, turn the crank, and every label gets a raised logo in the middle.

![Assembly](images/assembly.png)

| Logo roller (male, bottom) | Counter roller (female, top) |
|---|---|
| ![male](images/male_roller_logo.png) | ![female](images/female_roller_logo.png) |

![Rollers at the nip](images/rollers_nip.png)

## How it works

* The **male roller** (bottom) carries the logo raised by 0.6 mm. The **female
  roller** (top) has the matching recess, 0.8 mm deep and 0.37 mm wider all round.
  The strip runs between them with the **gold side up**, so the logo stands up
  on the gold face and reads correctly.
* Each roller has **two logos** around it, so one turn embosses two labels. The
  web circumference of the rollers is exactly 2 × label pitch = **107.0 mm**,
  which works out to a 34.06 mm pitch diameter.
* Both rollers have the same **24-tooth gear** (module 1.419) on the right-hand
  end. The gear pitch circle is the same as the web circle, so the logo and the
  recess always meet. A test turned both rollers through a full revolution in
  2° steps and found zero overlap. The same test fails as soon as the gears are
  one tooth off, so it does catch a wrong phase.
* The **upper roller** sits in sliding blocks. Two knobs on top of the frame set
  the embossing pressure. The blocks can rise only 1.5 mm, so the gears can't
  jump a tooth when you lift the roller to thread the strip.
* An **infeed guide** with rails 54.6 mm apart keeps the 54 mm carrier centred
  on the logo. A notch across the rails shows where the gap between two labels
  must be when you start.
* The logo is 42 mm across the outer ring, which leaves 2 mm to the 46 mm inner
  edge of the label teeth on each side. The top of the logo points upstream,
  towards the supply roll.

## Label dimensions used

| Value | mm | Note |
|---|---|---|
| Label pitch (centre to centre) | **53.5** | Read from "26.75 mm" as half the pitch. The photo shows the labels almost touching, so the pitch must be about 2 × 26.75. **Please check this.** |
| Label inner diameter (base of teeth) | 46.0 | |
| Carrier width | 54.0 | |
| Web thickness (label + liner) | 0.20 | Estimate |

**Before you print the rollers, check the pitch:** measure from the centre of
label 1 to the centre of label 11 and divide by 10. If the result isn't 53.5,
change `LABEL_PITCH` in `src/build.py` and rebuild. Only the two rollers change.

## Printed parts (`stl/`)

| File | Qty | Notes |
|---|---|---|
| `roller_male_logo.stl` | 1 | Gear end down. Needs the 0.2 mm nozzle |
| `roller_female_counter.stl` | 1 | Gear end down. Needs the 0.2 mm nozzle |
| `frame.stl` | 1 | Base plate down |
| `infeed_guide.stl` | 1 | Exported standing on its end (profile on the bed), no supports |
| `bearing_block_x2.stl` | 2 | |
| `lower_spacer_x2.stl` | 2 | Wide end (nut pocket) down |
| `upper_spacer_x2.stl` | 2 | |
| `crank_arm.stl` | 1 | Nut pocket down |
| `crank_handle.stl` | 1 | |
| `pressure_knob_x2.stl` | 2 | Hex socket down |
| `*_no_text.stl` | | Optional pair without the two text lines (ring + monogram only) |

Male and female rollers are a matched pair. Always print and use them together,
either both with text or both without.

### Bambu Lab P1S, 0.2 mm nozzle

**Rollers** (these need the fine nozzle):

* Material: **PLA** or PLA+ (stiffer than PETG, so the edges stay crisp)
* Bambu Studio profile "0.08mm High Quality @BBL P1S 0.2 nozzle" (0.06 mm is fine too)
* Wall loops **6**, top/bottom shells 6, sparse infill 30 % gyroid
* **Seam position: Aligned.** Each roller has a shallow lengthwise groove placed
  between the two logos, which matches the gap between two labels. The aligned
  seam goes into that groove, so it never presses a line into a label. If the
  seam ends up somewhere else, paint it into the groove with seam painting.
* No supports, no brim (the gear gives a wide, flat base)
* Print orientation as exported: gear end on the plate, standing upright. This
  gives the roundest roller and puts the logo detail in the XY plane.
* In "Preview", check that the text lines show up as two separate wall lines.
  The text strokes are thickened slightly (`TEXT_BOOST = 0.05`) to about
  0.39 mm, which is two lines with the 0.2 mm nozzle.

**Everything else:** PLA or PETG, 0.12–0.16 mm layers, 3 walls, 15–20 %
infill, no supports. These parts print fine with the 0.2 mm nozzle but take a
long time (the frame especially). If you have a 0.4 mm nozzle, use it for
everything except the rollers.

## Hardware

* 4 × **608** bearing (608ZZ or 608-2RS, skateboard bearings)
* **M8 threaded rod**: 1 × 140 mm (lower) and 1 × 130 mm (upper)
* 6 × M8 nut, 3 × M8 washer
* 2 × M5 × 20 hex bolt + 2 × M5 nut (pressure screws)
* 1 × M5 × 40 bolt + 1 × M5 nut (crank handle)
* Optional: 4 × wood screws (Ø 4 mm) to fix the base to a board

## Assembly

1. **Frame:** press a 608 bearing into the round pocket on the *outside* of each
   wall (the lower hole). Push an M5 nut up into the hex pocket in the roof of
   each rectangular window.
2. **Lower (male) roller:** put an M8 nut into the hex pocket of the roller
   (the end without the gear). Screw the 140 mm rod through it. Screw a second
   nut onto the gear end and tighten it against the roller face, so the roller
   is locked to the rod.
3. Slide a `lower_spacer` onto each side, wide end towards the roller. Put the
   roller between the walls with the gear on the side **opposite the crank**,
   and push the rod through both bearings.
4. **Crank:** put an M8 nut into the crank's hex pocket and slide the crank on
   on the crank side, with the small boss towards the bearing. On the gear side,
   add a washer and nut, then tighten until there is no end play and the roller
   still turns freely. Fit the handle with the M5 × 40 bolt and nut. The bolt
   head goes into the recess at the end of the handle.
5. **Upper (female) roller:** press a 608 bearing into each end of the female
   roller. Turn the crank until the **triangle on the lower gear points straight
   up**. Turn the female roller until its **triangle points straight down**,
   then set it on top so the two triangles meet tip to tip.

   ![Timing marks](images/gears_timing_marks.png)
6. Slide the two bearing blocks into the windows from outside. Push the 130 mm
   rod through block, `upper_spacer`, roller, `upper_spacer`, block. Add a washer
   and nut on each end and snug them up. The rod does not turn; the roller turns
   on its bearings.
7. **Pressure screws:** press each M5 × 20 bolt head into a knob (a drop of glue
   helps), then screw it down through the nut until it just touches the block.
8. Set the **infeed guide** into the two grooves in the base plate, rails up.
   Looking at the crank, the guide is on the right: that is where the strip
   goes in.

## Use

1. Loosen both knobs and lift the upper rod ends a little (1.5 mm max).
2. Turn the crank until the triangles point at each other. A logo is now at the
   nip.
3. Thread the strip **gold side up** through the guide and the nip. Position it
   so that the **gap between two labels sits at the notch** on the guide rails.
   The next label is then exactly centred under the logo.
4. Tighten both knobs evenly until the rollers grip the strip, then a little
   more. Crank one label and check it. Add pressure a quarter turn at a time
   until the logo is crisp. Too much pressure can cut the foil.
5. Turn the crank **counter-clockwise** (looking at the crank). That pulls the
   strip in from the guide.

## Calibration (if the logo drifts)

The rollers move the strip by friction. If the real pitch of your labels
differs even slightly from 53.5 mm, the logo will creep a little further on
every label. To fix it:

1. Emboss 20 labels and measure how far the logo has moved by label 20,
   compared with label 1. Call that `d` (mm, positive if the logo moved towards
   the supply roll).
2. Set `PITCH_CORRECTION = old_value × (1 − d / (20 × 53.5))` in `src/build.py`.
3. Rebuild and reprint **only the two rollers**. The frame has enough
   adjustment for the small change in centre distance.

For short runs you can also just lift the upper roller every few dozen labels
and set the gap back on the notch.

## Changing the design

All dimensions are at the top of `src/build.py` (pitch, logo size, relief
height, clearances, gear, bearings, frame). To rebuild:

```bash
pip install manifold3d shapely svgelements fonttools uharfbuzz trimesh numpy
cd src
python3 build.py              # all parts with text
python3 build.py --no-text --rollers-only
python3 -c "import build; build.check_mesh()"   # interference check of the rollers
```

The text in the logo SVG is stored as live Arial text. The build script
converts it to outlines with Liberation Sans, which has the same character
widths as Arial, and uses HarfBuzz for kerning so the layout matches the file.
`render_previews.py` makes the images in `images/` (needs Node, Playwright and
three.js).
