# Experimental wired USB HID on Nano Matter

**Build and simulation only. Hardware validation is pending.** This changes U1, the ATSAMD11D14A USB bridge. A normal sketch upload only programs the MGM240S. Installing bridge firmware can disable USB uploads, debugging and serial access until the bridge is restored using a separate SWD probe.

## Before changing the bridge

1. On the development computer use Silicon Labs core 5.0.0, Arduino Nano Matter, Protocol stack None. Upload [StockButton.ino](../StockButton/StockButton.ino) normally. At 115200 baud check that each press of the user button prints one STOCK_BUTTON line. Holding the button should not repeat it. The second button resets the main MCU.
2. On the Windows PC, manually press Win+R, paste `https://www.portfolio.hu/arfolyam/TSLA.CUS/Tesla` and press Enter. Verify that your default browser opens the Tesla page. No desktop shortcut or installed listener is required. The keyboard firmware types the link after a 900 ms pause. Use an unlocked desktop, Caps Lock off, and avoid changing focus during the sequence. If Run is blocked or loses focus, the text and Enter can go to the foreground application.
3. Identify the board revision and a compatible external SWD probe. [Arduino schematic, sheet 4](https://docs.arduino.cc/resources/schematics/ABX00112-schematics.pdf) identifies U1 SWCLK on TP3, SWDIO on TP4, reset on TP10, ground on TP13 and the dedicated 3.3 V rail on TP12. Verify the physical pads before connecting. The main processor's debug header targets a different chip.
4. Before any firmware write, confirm the probe identifies the SAMD11, save two matching reads of the original 16 KiB flash and record the user row/fuses separately. Keep backups private. If protected, stop without erasing or unlocking. Establish how to restore the original firmware using the probe before proceeding. No factory recovery image has been verified here.

## Build on a development machine

Use Git, Make, a host C compiler and Arm GNU Toolchain (tested with 12.2.rel1). From the repository root run `sh bridge/build.sh /tmp/nano-bridge-new` with a fresh destination. Default is US English. For standard Hungarian QWERTZ use `LAYOUT=hu sh bridge/build.sh /tmp/nano-bridge-hu`. Match the active Windows input layout, regardless of the labels on the physical keys. The script downloads the pinned [Arduino Free-DAP source](https://github.com/arduino/Free-DAP/tree/23e96c7ad4e10b0b59ce0e664fe1e0016d8c31ca/platform/samd11_vcp), applies the patch, runs the host test and builds under `upstream/platform/samd11_vcp/make/build`. It never flashes a device. This is a source reference, not a confirmed copy of your board's factory firmware. Retain the upstream copyright and license notices. The USB identifiers are inherited for a personal prototype.

## What to verify on hardware

The patch adds a fourth USB interface (HID keyboard, endpoint 0x86) alongside CMSIS-DAP and CDC. The bridge reads the internal 115200 baud UART even with the PC serial port closed. Only an exact STOCK_BUTTON line ending in CRLF triggers Win+R, the fixed Tesla URL and Enter. Additional presses during the sequence are ignored. The serial port cannot supply a different URL. Avoid running the serial listener simultaneously.

After a supervised bridge update, check Windows recognizes the keyboard, COM port and debugger. Confirm no launch at plug-in, one launch on a three-second hold, and a second after releasing and pressing again. Check reconnect and normal sketch upload. If enumeration or upload fails, restore the verified original bridge image using the external probe.
