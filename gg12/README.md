# GG12 release diagnostic · Notepad only

For SLTB009A / BRD2207A. This diagnostic branch has no Win+R or Enter action. It replaces the version that could leave a key held. If keys repeat, unplug the MCU USB cable immediately. Close Run with Esc and release any stuck modifier by tapping that key on a regular keyboard.

## Flash and test

1. Leave MCU USB disconnected. Select DBG USB power, connect only the DBG USB port and flash the matching [US](firmware/stock-us.hex) or [Hungarian QWERTZ](firmware/stock-hu.hex) image with the onboard J-Link using Simplicity Commander. Disconnect DBG USB. Choose the active Windows input layout, regardless of the HU button label.
2. Open an empty Notepad document. Turn Caps Lock off. Set power to MCU USB and connect the MCU USB data port directly to the PC. Keep the cable accessible. Wait for Windows to detect the keyboard.
3. With the MCU USB cable at the top, tap **right HU (BTN0)** once. Expect exactly `wwwttt`. If it stalls, repeats, or disconnects, unplug and stop. Record the text and LED0 color.
4. Only if step 3 passes, tap **left T (BTN1)** once on a blank line. Expect exactly `https://www.portfolio.hu/arfolyam/TSLA.CUS/Tesla` without a newline. No webpage should open. If a key repeats, unplug immediately.

The USB completion callback queues an all-zero keyboard report immediately after each successful press. A separate 1 ms SysTick timeout requests a software USB disconnect and lights LED0 red if an active transfer stays pending for 120 ms, fails or cannot be queued. Restart by power cycling. This safeguard needs a running MCU and timer. It cannot cover a complete CPU lockup. Physical testing is pending.

## Build and verification

On a development machine with Python 3, curl, Make, a host C compiler, and Arm GNU Toolchain (tested with 12.2.Rel1 including Newlib), run these commands from gg12.

```sh
make test
python3 fetch.py
make -j2
```

The test decodes the reports for both layouts. It covers startup with a button held, bounce, simultaneous presses, long holds, lost completion events, rejected releases, repeated characters and both buttons. The builds go to build/. The source uses the [Silicon Labs Gecko SDK](https://github.com/SiliconLabs/gecko_sdk/tree/59d2160fe448b13730a91c0f019a8b4c53c43eb2) at a pinned revision. The fetch script checks Git blob hashes. This starter uses the legacy Gecko USB stack, marked deprecated by Silicon Labs. GCC may warn about unused bare-metal system calls and the SDK linker's RWX segment. The prototype VID/PID is for bench testing only. Use assigned identifiers for distribution.

The USB stack uses the internal 48 MHz USHFRCO. SysTick drives debounce and transfer timeouts. See [UG371](https://www.silabs.com/documents/public/user-guides/ug371-sltb009a-user-guide.pdf), sections 3.2–3.4 and 3.8. The images are cross-compiled and host-tested. These images have not been tested on hardware.
