# GG12 · MNB and Portfolio Terminál NAS100

The Thunderboard GG12 (SLTB009A / BRD2207A) acts as a USB keyboard. No background software or Python is required. With MCU USB at the top, each button opens one page in the default Windows browser.

| Button | Page |
| --- | --- |
| Right HU · BTN0 | [MNB latest official exchange rates](https://www.mnb.hu/arfolyamok) |
| Left T · BTN1 | [Portfolio Terminál NAS100](https://terminal.portfolio.hu/tozsde-arfolyamok/nas100) |

## Flash and use

1. Download [mnb-nas100-hu.hex](firmware/mnb-nas100-hu.hex) for the Hungarian QWERTZ layout. Use [mnb-nas100-us.hex](firmware/mnb-nas100-us.hex) only for US English. On GitHub choose **Download raw file**.
2. With MCU USB unplugged, select DBG USB power, connect DBG USB and flash the HEX image with the onboard J-Link using Simplicity Commander. Disconnect DBG USB.
3. Switch power to MCU USB. Plug the MCU USB data port into the PC and wait for Windows to detect the keyboard. Use the matching Windows input layout, turn Caps Lock off and release all modifier keys.
4. Start on the unlocked Windows desktop with no sensitive application focused. Tap once and allow about two seconds before using the keyboard or switching windows. A held button launches only once. If a key repeats, unplug MCU USB immediately.

The device presses Win+R, waits one second for Run, types the HTTPS address, waits 100 ms and presses Enter. It sends a release report for every key. A transfer fault aborts the sequence. The device cannot tell which window has focus. If Run is disabled or too slow to open, the URL and Enter can go to the active application. Verify Win+R works on the PC before testing.

## Optional text-only diagnostics

The original [stock-hu.hex](firmware/stock-hu.hex) and [stock-us.hex](firmware/stock-us.hex) remain available for use with [gg12_test.py](gg12_test.py). These are the earlier text-only images from the [diagnostic build](https://github.com/Maopu15/arduino_stock/tree/9a9aa6848923eb2b3fe28758f04b37b013152c8e/gg12). The tester expects wwwttt and the Tesla URL. Use it only with those diagnostic images.

## LED0 fault codes

| Color | Meaning |
| --- | --- |
| Red | A key-down report did not complete within 120 ms |
| Purple | An all-keys-up report did not complete within 120 ms, including the initial neutral report |
| Blue | The USB stack refused a report |
| Yellow | Transfer error, unexpected byte count or unsupported character |
| White | USB initialization failed |

The previous build used red for all transfer faults. No LED signal is conclusive if power drops or the CPU stops running.

## USB implementation

The [SLTB009A keyboard demo in a Gecko SDK mirror](https://github.com/tomyqg/gecko_sdk_suite/tree/095c36313756a5954964785851d576bd81f35c02/v2.6/app/mcu_example/SLTB009A_EFM32GG12/usbdhidkbd) advances a character on each physical press. This build follows its regulator initialization, external CPU crystal and 64-byte interrupt endpoint. The CPU runs from the 50 MHz crystal using the [board tuning value](https://github.com/SiliconLabs/gecko_sdk/blob/59d2160fe448b13730a91c0f019a8b4c53c43eb2/hardware/kit/SLTB009A_EFM32GG12/config/bspconfig.h). USB still uses the recovered 48 MHz USHFRCO, also used in [TinyUSB’s SLTB009A board support](https://github.com/hathach/tinyusb/blob/0.19.0/hw/bsp/sltb009a/sltb009a.c).

Each button sends a sequence of eight-byte keyboard reports, with an 8 ms requested poll interval. A successful key-down completion marks a release due. The next 1 ms timer tick submits the all-zero report outside the USB callback. The next character waits for that release to complete. The CPU stays awake as in the passing keyboard diagnostic. See [UG371](https://www.silabs.com/documents/public/user-guides/ug371-sltb009a-user-guide.pdf), sections 3.2–3.4 and 3.8.

## Build and verification

On a development machine with Python 3, curl, Make, a host C compiler, and Arm GNU Toolchain (tested with 12.2.Rel1 including Newlib), run these commands from gg12.

```sh
make test
python3 fetch.py
make -j2
```

The tests check Win+R, both complete URLs, Enter, the delays and cancellation if the final character release fails. They cover both layouts, held buttons, bounce, simultaneous presses, repeated characters, simulated transfer times of 1, 8 and 16 ms, missing completions, refused releases and errors. The tester’s own checks can run separately with `py gg12_test.py --self-test`. The builds go to build/. The fetch script checks Git blob hashes against a pinned [Gecko SDK](https://github.com/SiliconLabs/gecko_sdk/tree/59d2160fe448b13730a91c0f019a8b4c53c43eb2) revision. Silicon Labs has deprecated this USB stack. The linker warns about unused bare-metal system calls and the SDK linker's RWX segment. The prototype VID/PID is for bench testing only. Use assigned identifiers for distribution.

The Hungarian text-only diagnostic passed on a physical board. The browser builds were cross-compiled and tested in simulation. The two browser launches still need physical verification.
