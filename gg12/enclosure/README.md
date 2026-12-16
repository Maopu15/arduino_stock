# GG12 snap-fit enclosure

![Assembled case rendered in two PLA colors](preview.jpg)

Print **both parts** for this revision. The wider tray contains the catch pockets for the new lid. The original board seat, switch centers, nominal 0.40 mm pusher gap and USB openings are unchanged. The two tabs still press the onboard switches directly.

| Part | Geometry |
| --- | --- |
| Assembled case | 56 × 72 × 20.8 mm |
| Tray | 6 mm floor, broad chamfered base and two side pockets |
| Lid | Two integral latches with 0.30 mm nominal engagement per side |
| Buttons | 11.6 × 14.8 mm each, 12.7 mm center spacing, 1.1 mm gap |
| Face | Raised 1.6 mm above the surrounding recess, level with the outer rim |
| Icons | 0.6 mm deep, 1.0–1.1 mm strokes |

## Bambu Lab A1 mini · PLA

1. Download the [3MF plate](GG12-A1-mini.3mf) using **Download raw file** and open it as geometry in Bambu Studio. Alternatively import [Tray.stl](Tray.stl) and [Lid.stl](Lid.stl) as individual objects in millimeters. The plate contains two models in print orientation. Choose your own printer and PLA settings.
2. Keep the scale at 100%. The tray prints floor down. The lid prints **icons down and pushers up**. Leave the two flat key faces and the outer rim against the bed. The tray and lid may be printed separately for different colors.
3. Start with standard PLA, a 0.4 mm nozzle, 0.20 mm layers, 3 walls, 4 top and bottom layers and no supports. Use **45% gyroid on the tray** for desk weight and **15–20% on the lid**. In Bambu Studio, use the Objects list to set infill for each part. If you prefer one setting for both, 45% gyroid was used for the test slice.
4. Clean the plate. Check the first layer for the engraved symbols and separate key outlines. Keep brim and supports out of the slots. After cooling, clear any stray filament around the keys and side catches. Small adhesive rubber feet are optional if the case slides on a smooth desk.

## Assembly

- Disconnect power. Fit the bare board component side up, with the MCU USB connector in the single opening and the debugger and power switch at the wide end. Both long edges should sit flat on the rails. Set power to MCU USB.
- Align the openings. Press **on the fixed rim** over the two side catches until both engage. Check for an even seam and pull gently on the rim to confirm retention. If a latch binds, stop and check its pocket and ramp for stray material.
- Press each icon gently until its switch clicks. Both keys should return freely. If either stays down, remove the lid before connecting power. Avoid flexing the buttons without a board underneath.
- With MCU USB pointing away from you, the **left chart** opens Portfolio NAS100 and the **right dollar sign** opens MNB exchange rates. See the [firmware guide](../README.md).
- To open, unplug the cables. Use a fingernail or thin plastic pick in the gap above the base under one slotted side tab. Ease the tab outward just enough to lift that side, then release the opposite tab. Keep tools away from the PCB. PLA can fatigue if bent too far.

## Design and checks

The [STEP assembly](GG12.step) contains both solids in their installed positions. Run `python3 case.py` from this directory with CadQuery 2.7.0 and trimesh 5.2.5 to regenerate the STEP, STL and 3MF files. The generator checks a simplified board and switch model, pusher clearance, mesh integrity and the locations of contact at several insertion heights. The seated solids have zero modeled interference. Only the latch tips enter the tray wall during insertion.

The 30 × 53 mm board outline follows [UG371](https://www.silabs.com/documents/public/user-guides/ug371-sltb009a-user-guide.pdf). The switch model uses the [BRD2207A schematic](https://www.silabs.com/documents/public/schematic-files/BRD2207A-A02-schematic.pdf) and the original enclosure dimensions. The model assumes a 1.6 mm PCB, 2.5 mm switch height and a bare board without soldered headers. The lid covers the reset button and LEDs.

The previous case fit the board. The new plate was sliced in PrusaSlicer 2.9.2 at 0.20 mm without supports. Physical latch force, button feel and durability still need a printed test.
