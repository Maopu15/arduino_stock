# GG12 market buttons

A two-button USB keyboard for Windows, built around the Silicon Labs Thunderboard GG12 (SLTB009A / BRD2207A). Each tap opens a page in the default browser. No PC software runs in the background.

![PLA enclosure with a chart button on the left and a dollar sign on the right](gg12/enclosure/preview.jpg)

With the MCU USB cable pointing away from you, the buttons work as follows.

| Button | Destination |
| --- | --- |
| Left · chart · BTN1 | [Portfolio Terminál NAS100](https://terminal.portfolio.hu/tozsde-arfolyamok/nas100) |
| Right · $ · BTN0 | [MNB official exchange rates](https://www.mnb.hu/arfolyamok) |

## Files

- **Firmware** · Choose the active Windows input layout, [Hungarian QWERTZ](gg12/firmware/mnb-nas100-hu.hex) or [US English](gg12/firmware/mnb-nas100-us.hex). Use **Download raw file** on GitHub.
- **V3 enclosure** · [Small latch test](gg12/enclosure/Latch-test.3mf) · [A1 mini plate with all five parts](gg12/enclosure/GG12-A1-mini.3mf) · [Exploded view](gg12/enclosure/assembly.jpg) · [STEP assembly](gg12/enclosure/GG12.step)
- **Guides** · [Flash and test the board](gg12/README.md) · [Print and assemble the case](gg12/enclosure/README.md)

The keyboard sends Win+R, the page address and Enter. Test first on an unlocked desktop, with Caps Lock off and the correct input layout. Keep the Windows Run dialog in focus until the browser opens.
