# EmbossingRoller

A hand-cranked, snap-together rotary embossing tool that presses the
*Prägestempel* logo into round gold star labels while they are still on their
roll. Every part is printed: no screws, bearings or rods. Feed the label strip
in, turn the crank, and every label gets a raised logo in the middle.

The idea of a printed, hardware-free embosser comes from the
[Business Card Embosser](https://makerworld.com/models/148536) by
Makerspace.Online. This is a new design: no files from that model are used.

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
  web circumference of the rollers is exactly 2 × label pitch = **107.22 mm**,
  which works out to a 34.13 mm pitch diameter.
* Both rollers have the same **24-tooth gear** (module 1.422) at the end away
  from the crank. The gear pitch circle is the same as the web circle, so the
  logo and the recess always meet. A test turned both rollers through a full
  revolution in 3° steps and found zero overlap. The same test fails as soon as
  the gears are one tooth off, so it does catch a wrong phase.
* **No hardware:**
  * The crank's round journal turns in a printed bushing in the left wall.
    Its hex end clicks into a socket in the logo roller.
  * The other end of the logo roller turns on a printed pivot pin. The pin has
    a D-shaped section that keys it into the right wall so it can't turn.
  * The counter roller turns on two more pivot pins held in sliding bearing
    blocks.
  * All pins and the crank have split ends with small lugs that click into
    grooves inside the rollers, so nothing can slide out.
  * Two printed **pressure screws** with a coarse rounded thread push the
    bearing blocks down to set the embossing pressure.
* The bearing blocks can rise only 1.5 mm, so the gears can't jump a tooth when
  you lift the roller to thread the strip.
* An **infeed guide** with rails 54.6 mm apart keeps the 54 mm carrier centred
  on the logo. A notch across the rails shows where the gap between two labels
  must be when you start.
* The logo is 42 mm across the outer ring, which leaves 2 mm to the 46 mm inner
  edge of the label teeth on each side. The top of the logo points upstream,
  towards the supply roll.

## Label dimensions used

| Value | mm | Note |
|---|---|---|
| Label pitch (centre to centre) | **53.61** | Measured: label 1 to label 10 = 482.5 mm, which is 9 gaps |
| Label inner diameter (base of teeth) | 46.0 | |
| Carrier width | 54.0 | |
| Web thickness (label + liner) | 0.20 | Estimate |

If you use labels with a different pitch, change `LABEL_PITCH` in
`src/build.py` and rebuild. Only the two rollers change.

## Printed parts (`stl/`)

![Small parts](images/small_parts.png)

| File | Qty | Notes |
|---|---|---|
| `roller_male_logo.stl` | 1 | Gear end down. Needs the 0.2 mm nozzle |
| `roller_female_counter.stl` | 1 | Gear end down. Needs the 0.2 mm nozzle |
| `frame.stl` | 1 | Base plate down |
| `infeed_guide.stl` | 1 | Exported standing on its end (profile on the bed), no supports |
| `crank.stl` | 1 | Arm down |
| `crank_handle.stl` | 1 | Grip down |
| `pivot_pin_x3.stl` | 3 | Head down |
| `bearing_block_x2.stl` | 2 | |
| `pressure_screw_x2.stl` | 2 | Head down |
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
  gives the roundest roller, round bores and the logo detail in the XY plane.
* In "Preview", check that the text lines show up as two separate wall lines.
  The text strokes are thickened slightly (`TEXT_BOOST = 0.05`) to about
  0.39 mm, which is two lines with the 0.2 mm nozzle.

**Pins, crank, handle, pressure screws, bearing blocks** (these carry the load):

* PLA works. PETG is a bit tougher for the snap ends if you have it.
* 0.12 mm layers, **100 % infill** (or 6 walls), no supports.

**Frame and infeed guide:** PLA or PETG, 0.12–0.16 mm layers, 3 walls,
15–20 % infill, no supports. The holes in the walls have a small flat roof so
they print without support. These parts print fine with the 0.2 mm nozzle but
take a long time (the frame especially). If you have a 0.4 mm nozzle, use it
for the frame and guide.

## You also need

* A little grease (Vaseline, silicone grease or similar) for the gears, pins
  and the crank bushing. The design runs printed plastic on printed plastic, so
  grease makes a big difference to how easily it turns.
* Optional: 4 wood screws (Ø 4 mm) to fix the base to a board.

## Assembly

1. **Test the fits.** Push a pivot pin into the D-shaped hole in the right wall
   and into a bearing block. It should go in snugly by hand. If it is too tight,
   sand the flat of the pin. If it is loose, a drop of glue fixes it. Pull it
   out again for now.
2. **Grease** the bores of both rollers, the hex socket, the journals of the
   pins and crank, and the gear teeth.
3. **Logo roller (male):** put it between the walls with the gear on the side
   **opposite the crank hole**. From outside the right wall, push a pivot pin
   (flat side up, the D-hole only lets it in that way) through the wall into
   the roller until it clicks.
4. **Crank:** push the crank's hex end through the round hole in the left wall
   into the roller's hex socket until it clicks. Turn the roller a little if
   the hex doesn't line up. Snap the handle into the hole at the end of the arm.
5. **Counter roller (female):** turn the crank until the **triangle on the lower
   gear points straight up**. Set the female roller on top with **its triangle
   pointing straight down**, so the two triangles meet tip to tip.

   ![Timing marks](images/gears_timing_marks.png)
6. Slide a bearing block into each wall window from outside, with the flat of
   its D-hole at the bottom. Push a pivot pin (flat side down) through each
   block into the roller until it clicks.
7. **Pressure screws:** screw one into the top of each wall until it touches the
   block.
8. Set the **infeed guide** into the two grooves in the base plate, rails up.
   Looking at the crank, the guide is on the right: that is where the strip
   goes in.

To take it apart, pull the pins and the crank out firmly. The lugs have sloped
faces, so they let go under a strong pull.

## Use

1. Back off both pressure screws and lift the counter roller a little by
   pushing its pin heads up (1.5 mm max).
2. Turn the crank until the triangles point at each other. A logo is now at the
   nip.
3. Thread the strip **gold side up** through the guide and the nip. Position it
   so that the **gap between two labels sits at the notch** on the guide rails.
   The next label is then exactly centred under the logo.
4. Tighten both screws evenly until the rollers grip the strip, then a little
   more. Crank one label and check it. Add pressure a quarter turn at a time
   until the logo is crisp. Too much pressure can cut the foil.
5. Turn the crank **counter-clockwise** (looking at the crank). That pulls the
   strip in from the guide.

## Calibration (if the logo drifts)

The rollers move the strip by friction. If the real pitch of your labels
differs even slightly from 53.61 mm, the logo will creep a little further on
every label. To fix it:

1. Emboss 20 labels and measure how far the logo has moved by label 20,
   compared with label 1. Call that `d` (mm, positive if the logo moved towards
   the supply roll).
2. Set `PITCH_CORRECTION = old_value × (1 − d / (20 × 53.61))` in `src/build.py`.
3. Rebuild and reprint **only the two rollers**. The frame has enough
   adjustment for the small change in centre distance.

For short runs you can also just lift the upper roller every few dozen labels
and set the gap back on the notch.

## Changing the design

All dimensions are at the top of `src/build.py` (pitch, logo size, relief
height, clearances, gear, pin fits, snap lugs, thread, frame). To rebuild:

```bash
pip install manifold3d shapely svgelements fonttools uharfbuzz trimesh numpy
cd src
python3 build.py                               # all parts with text
python3 build.py --no-text --rollers-only      # roller pair without text
python3 -c "import build; build.check_mesh(); build.check_assembly()"
```

`check_mesh` turns the two rollers through the nip and reports any overlap.
`check_assembly` looks for collisions between all parts in their assembled
positions, including the screw threads and the snap lugs in their grooves.

The text in the logo SVG is stored as live Arial text. The build script
converts it to outlines with Liberation Sans, which has the same character
widths as Arial, and uses HarfBuzz for kerning so the layout matches the file.
`render_previews.py` and `render_small_parts.py` make the images in `images/`
(they need Node, Playwright and three.js: `cd tools && npm install`).
