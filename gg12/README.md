# GG12 diagnostic build — slower typing and swapped buttons

[Two-piece printable enclosure for the Bambu Lab A1 mini](enclosure/README.md)

For **SLTB009A / BRD2207A**, EFM32GG12B810F1024GM64. The GG12 appears as a wired USB HID keyboard. No background software, desktop shortcut, Bluetooth pairing or CMD window is needed on the Windows PC.

| Button | Diagnostic firmware behavior |
|---|---|
| BTN0 (PD5, right HU) | Type the URL into the focused text field. No Run dialog or Enter. |
| BTN1 (PD8, left T) | Press Win+R, wait 1700 ms, type the URL, then press Enter. |

Target: [Tesla on Portfolio.hu](https://www.portfolio.hu/arfolyam/TSLA.CUS/Tesla). Wait for a sequence to finish before pressing again. The firmware ignores presses while typing and requires a stable release after connection. Both buttons are on the board.

This branch swaps the two functions relative to the original test version on main. The right button still previews the Tesla URL. Hungarian stocks are not enabled. The layout suffix in the filename refers to the active Windows keyboard layout, independent of the HU button label.

Keys are held for 40 ms with 35 ms between characters. Timing pauses while the USB endpoint is busy. Enter follows a 350 ms pause. This is a diagnostic build pending a hardware test. If characters are missing in Notepad, record the exact output from two separate presses and your Windows layout. If Notepad is correct but Run fails, record the contents of Run before dismissing it.

## First test

1. Confirm the kit number. Choose **one** HEX file based on the active Windows input layout, [US English](firmware/stock-us.hex) or [Hungarian QWERTZ](firmware/stock-hu.hex). Download the raw file. Turn Caps Lock off.
2. Flashing replaces the existing application. Save any firmware you need first. With the board unplugged, set PWR to **DBG USB**. Connect a Micro-USB data cable to **DBG USB** on a development computer. Use Simplicity Commander or Simplicity Studio's Flash Programmer with the onboard J-Link, select the matching device, program the HEX and verify. For example, with only this kit connected and Commander available, run `commander flash firmware/stock-us.hex --device EFM32GG12B810F1024GM64`. Do not flash the debugger itself.
3. Disconnect the cable, select **MCU USB** on the PWR switch, and connect only the **EFM USB** port to the Windows PC. This supplies power and keyboard data. Wait for Windows to finish recognizing the keyboard.
4. Open a blank Notepad document. Press and hold **right HU (BTN0)** for six seconds. Check that you see the following exactly once, with no newline.

   ```text
   https://www.portfolio.hu/arfolyam/TSLA.CUS/Tesla
   ```

5. If the text matches, test Win+R manually and close it with Esc. With the desktop unlocked, press **left T (BTN1)** once. Leave the keyboard and mouse alone for about eight seconds. Confirm a single Tesla page opens in the default browser. Release and repeat. If Run is blocked or another window steals focus, the text and Enter can land in that window. Use a test desktop with no sensitive work open.

If Windows only shows the debugger, check the USB port, power switch and cable. If punctuation or the letter y differs, check Win+Space and the selected firmware. Check Caps Lock for capitalization. If BTN0 works but BTN1 misses characters, check the Run dialog opening time and adjust the 1700 ms delay in button.h.

## Build and verification

On a development machine with Python 3, curl, Make, a host C compiler, and Arm GNU Toolchain (tested with 12.2.Rel1 including Newlib), run these commands from gg12.

```sh
make test
python3 fetch.py
make -j2
```

The test decodes the reports for both layouts. It covers startup with a button held, bounce, simultaneous presses, long holds, endpoint backpressure, a second press, and preview mode. The builds go to build/. The source uses the [Silicon Labs Gecko SDK](https://github.com/SiliconLabs/gecko_sdk/tree/59d2160fe448b13730a91c0f019a8b4c53c43eb2) at a pinned revision. The fetch script checks Git blob hashes. This starter uses the legacy Gecko USB stack, marked deprecated by Silicon Labs. GCC may warn about unused bare-metal system calls and the SDK linker's RWX segment. The prototype VID/PID is for bench testing only. Use assigned identifiers for distribution.

The USB stack uses the internal 48 MHz USHFRCO. Each full-speed USB frame drives a 1 ms state-machine tick. See [UG371](https://www.silabs.com/documents/public/user-guides/ug371-sltb009a-user-guide.pdf), sections 3.2–3.4 and 3.8. The images are cross-compiled and host-tested. Physical enumeration, power behavior and Windows launching remain unverified.
