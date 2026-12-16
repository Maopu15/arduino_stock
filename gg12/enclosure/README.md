# GG12 two-button case · PLA edition

![The closed case and a tray with a simplified board](preview.jpg)

The **tray** holds a bare Thunderboard GG12 (SLTB009A / BRD2207A) by its long edges. The **lid** presses over the tray. Its two flexible tabs push the existing onboard switches. No extra switches, fasteners, magnets or loose plungers are needed. Both Micro-USB ports and the power selector remain accessible. The lid covers reset, LEDs and expansion pads. Remove it to reach those features.

With the single MCU USB opening pointing away from you, **T** is on the left and **HU** is on the right. The letters mark the planned functions. This table describes the slower diagnostic firmware only.

| Tab | Planned function | Current test behavior |
|---|---|---|
| T (left, BTN1) | Tesla | Opens the Tesla page using Win+R |
| HU (right, BTN0) | Hungarian stocks | Types the Tesla URL in the focused field without Enter |

The PLA lid has 23.5 mm from each slot root to the pusher center, up from 18.75 mm. This reduces bending strain for the same travel. The rounded root openings are 1.9 mm across. Recessed letters are 0.4 mm deep with 0.8–1.0 mm strokes.

The board in the rendering is a simplified illustration. Case dimensions are **38.74 × 61.74 × 14.8 mm**.

## Print on a Bambu Lab A1 mini

1. Open [GG12-A1-mini.3mf](GG12-A1-mini.3mf) as geometry in Bambu Studio and select your printer and filament. It contains two separate models in print orientation with no printer profile or G-code. Alternatively import [Tray.stl](Tray.stl) and [Lid.stl](Lid.stl) as individual objects in millimeters.
2. Keep the tray floor and the outer lid face on the plate. The two small switch pushers should point up in the slicer. Keep scale at 100%. The lid and tray can be printed separately for different colors.
3. Select standard PLA for both parts. Avoid brittle or fiber-filled blends for the moving tabs. Use a 0.4 mm nozzle, 0.20 mm layers, 3 walls, 4 top and bottom layers, and 15% infill. No supports intended. Check the first layer for separation along both U slots and the T and HU recesses. Clear stray filament before trying the tabs.
4. If you already printed the previous tray, reuse it. Otherwise, print the tray first. Verify both connectors, underside clearance and the switch opening with the actual board before printing the lid.

## Assemble and test

- With power disconnected, lower the bare board into the tray, component side up. Put the centered MCU USB connector in the single opening and the debug port and power switch in the wide opening. Both side edges should rest flat without rocking. Do not force the board or fit one with soldered headers.
- Set power to MCU USB. Align the lid openings and press down evenly along the side walls. Four small friction ribs grip the tray. Pull up evenly at both ends to remove. Lightly sand the ribs if tight.
- Each tab should give a distinct click and return freely. If a button stays pressed, remove the lid before connecting USB. Shorten that pusher slightly. If it does not reach, try a 0.2 mm shim on the pusher or decrease GAP in the model. Press over the letters and stop at the click. Avoid bending the tabs upwards or testing them without the board underneath. PLA can fatigue or deform if the switches stay preloaded.
- Start in a blank Notepad window with the right HU button. Verify one correct URL and no Enter before testing the left T button. Follow the [firmware guide](../README.md) for flashing and keyboard layouts.

## Dimensions and assumptions

[Silicon Labs UG371, fig. 1.1](https://www.silabs.com/documents/public/user-guides/ug371-sltb009a-user-guide.pdf) gives a 30 × 53 mm PCB. Button positions were scaled from the top view. [BRD2207A A02 schematic](https://www.silabs.com/documents/public/schematic-files/BRD2207A-A02-schematic.pdf) identifies the PTS810 switches. The following dimensions need checking on the actual board.

| Feature | Model value |
|---|---|
| BTN1 and BTN0 centers from left PCB edge | 9.9 and 20.4 mm |
| Both centers from debug end of PCB | 18.75 mm |
| PCB thickness and switch height above PCB | 1.6 and 2.5 mm assumed |
| Clear space below PCB between rails | 4.8 mm |
| Side clearance, each edge | 0.35 mm |
| Nominal relaxed switch gap | 0.40 mm |
| MCU cable opening | 16 × 8.4 mm |

The printed parts have been checked as closed solid meshes against a simplified PCB and switch model. Physical fit, flex life, cable clearance and button feel have yet to be verified.

[GG12.step](GG12.step) contains both assembled solids. To regenerate the print files, edit the dimensions at the top of [case.py](case.py) and run `python3 case.py` with CadQuery 2.7.0 and trimesh 5.2.5. The STEP assembly includes slight intentional overlap at the friction ribs.
