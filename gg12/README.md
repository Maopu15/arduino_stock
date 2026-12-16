# GG12 keyboard diagnostic

For the SLTB009A / BRD2207A Thunderboard. Both buttons type plain text into the focused window. This branch sends neither Win+R nor Enter. The tester also works with the previous text-only firmware that typed `wwwttt` on the right.

**If a key repeats, unplug MCU USB immediately.** If Shift seems stuck after you unplug, tap and release Shift on the normal keyboard.

## Run on Windows

1. For the new firmware, disconnect MCU USB, select DBG USB power, and connect only DBG USB. Flash [Hungarian QWERTZ](firmware/stock-hu.hex) or [US](firmware/stock-us.hex) with the onboard J-Link using Simplicity Commander. Match the Windows keyboard layout, regardless of the HU button label. Disconnect DBG USB.
2. With Python 3 and Tkinter available, save [gg12_test.py](gg12_test.py) using GitHub’s **Download raw file** button. In that folder run `py gg12_test.py` or `python gg12_test.py`. No pip packages are needed. An empty Notepad document also works for a text-only check.
3. Turn Caps Lock off. Set power to MCU USB, plug the MCU USB data port directly into the PC and wait for Windows to detect the keyboard. Orient the board with that port at the top.
4. Click **Right HU** in the tester. Tap the physical **right button (BTN0)** once within 15 seconds. Wait for the result. Expect `wwwttt` with six presses and six releases.
5. Only after a pass, click **Left T** and tap the physical **left button (BTN1)** once. Expect `https://www.portfolio.hu/arfolyam/TSLA.CUS/Tesla` with 48 presses and 48 releases. No page should open.

If the test fails, stop and use **Copy result**. Include LED0 color, which firmware you used and whether Windows played a USB disconnect sound. After a fault the firmware requests a USB disconnect and requires a power cycle.

The tester compares text and key events from any keyboard while its test panel has focus and a test is armed. Leave your regular keyboard alone during the test. It stops on focus loss, a repeated key-down, excessive input, or one second of inactivity after input begins. Shift is tracked separately. Times measure delivery to the application. Windows can synthesize releases on disconnect, so a balanced count alone cannot prove USB delivery. The script has no global hooks, file logging or network access. Only **Copy result** writes to the clipboard.

## LED0 on the new firmware

| Color | Meaning |
| --- | --- |
| Red | A key-down report did not complete within 120 ms |
| Purple | An all-keys-up report did not complete within 120 ms, including the initial neutral report |
| Blue | The USB stack refused a report |
| Yellow | Transfer error, unexpected byte count or unsupported character |
| White | USB initialization failed |

The previous build used red for all transfer faults. No LED signal is conclusive if power drops or the CPU stops running.

## What changed

The [SLTB009A keyboard demo in a Gecko SDK mirror](https://github.com/tomyqg/gecko_sdk_suite/tree/095c36313756a5954964785851d576bd81f35c02/v2.6/app/mcu_example/SLTB009A_EFM32GG12/usbdhidkbd) advances a character on each physical press. This build follows its regulator initialization, external CPU crystal and 64-byte interrupt endpoint. The CPU runs from the 50 MHz crystal using the [board tuning value](https://github.com/SiliconLabs/gecko_sdk/blob/59d2160fe448b13730a91c0f019a8b4c53c43eb2/hardware/kit/SLTB009A_EFM32GG12/config/bspconfig.h). USB still uses the recovered 48 MHz USHFRCO, also used in [TinyUSB’s SLTB009A board support](https://github.com/hathach/tinyusb/blob/0.19.0/hw/bsp/sltb009a/sltb009a.c).

Each button sends a sequence of eight-byte keyboard reports, with an 8 ms requested poll interval. A successful key-down completion marks a release due. The next 1 ms timer tick submits the all-zero report outside the USB callback. The next character waits for that release to complete. The CPU stays awake during this diagnostic. See [UG371](https://www.silabs.com/documents/public/user-guides/ug371-sltb009a-user-guide.pdf), sections 3.2–3.4 and 3.8.

## Build and verification

On a development machine with Python 3, curl, Make, a host C compiler, and Arm GNU Toolchain (tested with 12.2.Rel1 including Newlib), run these commands from gg12.

```sh
make test
python3 fetch.py
make -j2
```

The tests cover both layouts, held buttons, bounce, simultaneous presses, repeated characters, simulated transfer times of 1, 8 and 16 ms, missing completions, refused releases and errors. The tester’s own checks can run separately with `py gg12_test.py --self-test`. The builds go to build/. The fetch script checks Git blob hashes against a pinned [Gecko SDK](https://github.com/SiliconLabs/gecko_sdk/tree/59d2160fe448b13730a91c0f019a8b4c53c43eb2) revision. Silicon Labs has deprecated this USB stack. The linker warns about unused bare-metal system calls and the SDK linker's RWX segment. The prototype VID/PID is for bench testing only. Use assigned identifiers for distribution.

The images have been cross-compiled and the logic tested on a host. Physical confirmation on the GG12 and Windows is still needed.
