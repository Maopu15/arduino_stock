# GG12 V3 · Face-up lid and locking side clips

![Assembled case with two raised keys](preview.jpg)

V3 prints the lid and both icons **face-up**. The smooth faceplate hides the springs, and the two keycaps stay captive underneath it. The tray has two flexible clips with windows. Each lid tab slides past a ramp and seats under a flat shoulder with 0.9 mm nominal overlap. The earlier sloped catches had only 0.3 mm of overlap and released too easily.

**Print a matching V3 set.** The V2 tray and lid are incompatible with this design. No glue, screws, magnets or firmware changes are needed. Colors in the render are optional.

## Check the latch first

[Latch-test.3mf](Latch-test.3mf) contains a short section of both clips and a matching bar with the actual lid tabs. Print this small pair at 100% in the same PLA and printer settings you intend to use. It also lets you test the surface finish. The fit sample omits the key holes and most of the base.

1. Clear any threads from the rectangular windows. Lay the sample flat. Keep the rounded side of the bar up and its tabs at the bottom.
2. Center the bar between the clips. Press straight down near both ends. Each clip should flex out and return with the tab **visible in the window under the solid crossbar**. Check both sides even if you hear a click.
3. Lift the bar gently over the desk. The base should stay attached. To release it, ease one clip outward with a fingernail or plastic pick while lifting that edge, then free the other side. Only about 1 mm of outward motion is needed.
4. Stop if a clip turns white, the bar binds or it still comes off with a light pull. Inspect the window roofs for sag and the bar's lower edge for first-layer flare before printing the full case. Keep the slot edges clear and the flat retaining shoulders intact.

## A1 mini print settings

Open [GG12-A1-mini.3mf](GG12-A1-mini.3mf) as geometry in Bambu Studio and select your printer and PLA. The plate has five independent objects, with no machine profile or G-code. Use **Download raw file** on GitHub. All STL files use millimeters.

| Object | Print orientation | Suggested infill |
| --- | --- | --- |
| [Tray](Tray.stl) | Wide foot down, clips up | 45% gyroid for weight |
| [Carrier](Carrier.stl) | Flat side down, two pushers and six stops up | 20% |
| [Lid](Lid.stl) | Rounded face up, side tabs on the plate | 20% |
| [Chart](Chart.stl) and [Dollar](Dollar.stl) | Both engraved icons up | 20% |

- Keep the supplied orientations. Use regular PLA, a 0.4 mm nozzle, 0.20 mm layers, 3 walls, 5 top layers, 4 bottom layers and no supports. Keep Fuzzy Skin off. Do not resize individual parts.
- For a smoother visible surface, choose **Monotonic line** for the top surface. Try **Ironing → Topmost surface** on the test bar first. Start with 30 mm/s, 10% flow and 0.15 mm line spacing. Check for ridges or gaps before using the same settings on the lid. Ironing the small keys is optional. Leave the clips and carrier un-ironed.
- Check the first layer for separation between parts and around the spring slots. Let parts cool before removal. Clear the side windows and the key openings. The latch windows have a short bridge.

## Assembly

<img src="assembly.jpg" alt="Exploded view from bottom to top showing the tray, GG12 board, carrier, two keys and lid" width="420">

1. Disconnect power. Point the single MCU USB opening away from you. Seat the bare board component side up, with debug USB and the power selector toward you. Set power to MCU USB.
2. Flip the printed carrier over. Its stops and two small pushers face **down**. Put the paddles over the switches, with their long flexible arms extending toward MCU USB. The outer frame should rest flat on the tray ledges.
3. Center the keycaps on the paddles with the icons up. The chart goes on the left for NAS100 and the dollar sign on the right for MNB. Lower the lid over the keys with the rounded face up. The key flanges stay below the lid.
4. Guide both keys through the openings before engaging the clips. Press the lid edges beside the clips. Verify both tabs through the windows and check the seam all around. Each key should click and spring back independently. If a key sticks, remove the lid and check alignment before connecting USB.
5. For removal, unplug both cables. Ease the clips outward in turn as for the test bar. Keep hold of the loose keys when lifting the lid.

## Geometry and verification

The assembled case measures 56 × 72 × 25.4 mm including the keys. The key faces stand 1.8 mm above the lid. The PCB seat, switch centers, nominal 0.40 mm pusher gap and port widths carry over from V2. The board in the exploded view is illustrative. The design is for a bare SLTB009A / BRD2207A without soldered headers.

[GG12.step](GG12.step) contains all five assembled solids. Run [case.py](case.py) from this directory with CadQuery 2.7.0 and trimesh 5.2.5 to regenerate the files. It checks mesh integrity, clearance against a simplified board, key travel in the lid and contact at both latches during insertion. Both plates were sliced without supports in PrusaSlicer 2.9.2. Those checks do not measure printed retention force, surface finish or PLA fatigue. Test the sample on your printer before committing to the full build.
