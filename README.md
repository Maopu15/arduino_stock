# Arduino stock button

## Thunderboard GG12

[GG12 firmware and flashing instructions](gg12/README.md) for SLTB009A. The right HU button opens the MNB exchange rates and the left T button opens Portfolio Terminál NAS100 in the default Windows browser.

## Nano Matter

Open a saved watchlist in the Windows default browser with the Nano Matter user button.

## Wired USB HID (experimental)

The USB-C data pins connect to an onboard SAMD11. The [USB bridge project](bridge/README.md) adds a USB keyboard interface to Arduino Free-DAP. Use it with StockButton.ino on the MGM240S. This requires a separate programmer for initial bridge development. The keyboard build and simulation passed. Physical USB enumeration, uploads and browser launches remain unverified.

The wired build presses Win+R, types [Tesla on Portfolio.hu](https://www.portfolio.hu/arfolyam/TSLA.CUS/Tesla) and presses Enter. No shortcut, listener or CMD is needed. Match the build to the active Windows keyboard layout (US or Hungarian QWERTZ) and turn Caps Lock off. Bluetooth and serial below are separate alternatives.

Arduino Keyboard 1.0.7 requires HID.h, which the Silicon Labs 5.0.0 core lacks. The USB data pins connect to the SAMD11, so installing the library on the main processor cannot add this functionality.

## Alternatives with the factory bridge

| Sketch | USB cable | Windows setup |
|---|---|---|
| **StockShortcut** | Power | Pair as a Bluetooth keyboard and assign a desktop shortcut once. No running script. |
| StockButton | Power and serial data | Run the included listener using built-in Windows PowerShell. |

The Nano Matter USB connector exposes a board controller for programming and serial communication. The sketch cannot type directly as a USB keyboard through this connector. For wired keyboard input without a listener, use a native USB HID board such as an Arduino Micro.

## Bluetooth keyboard

1. On the Windows desktop, right-click and select **New > Shortcut**. In the location field enter `explorer.exe "https://finance.yahoo.com/portfolios/"`, replacing the example URL with your saved watchlist address. Name it **Stocks**. Double-click to verify the correct list opens in your default browser. Use a normal HTTPS link without access tokens. Keep this shortcut on the desktop.
2. Open **Stocks > Properties > Shortcut**. In **Shortcut key** press **Ctrl+Alt+F9**, apply and close. Test this combination on your regular keyboard before flashing. If another program intercepts it, resolve that conflict first. Windows Explorer must be running and the desktop session unlocked.
3. On the development computer use Arduino IDE 2 with the **Silicon Labs** board package (tested build with 5.0.0). Select **Arduino Nano Matter** and **Tools > Protocol stack > BLE (Silabs)**. Upload [StockShortcut.ino](StockShortcut/StockShortcut.ino) over USB.
4. Power the board over USB. On Windows choose **Settings > Bluetooth & devices > Add device > Bluetooth > Stock Button**. Pair near your PC. The LED indicates a connection. Wait for Windows to finish setting up the keyboard.
5. Press the user button, hold for three seconds, release and press again. Expect one launch per press. The board sends Ctrl+Alt+F9 followed by a key release. It sends nothing at startup. No CMD window is needed. To change the watchlist, edit the shortcut target.

For an external normally open switch, disconnect power, wire D2 to GND through the switch, and change buttonPin from BTN_BUILTIN to D2 in your chosen sketch.

The Bluetooth code adapts Hai Nguyen’s Silicon Labs BLE HID keyboard example. See [upstream licensing](StockShortcut/SiliconLabs-license.md). Run `python3 tests/shortcut.py` with g++ for a simulated button and keyboard report check. This does not test pairing or Windows.

## Wired USB alternative

Press the Nano Matter user button to open one saved watchlist in your Windows default browser. A running Windows PowerShell listener translates a fixed USB serial message into a browser launch. The board receives no credentials and needs no network. Each press can open another tab.

### Windows shortcuts

Extract the ZIP first. Review the scripts before running them. Double-click **Test watchlist.cmd** to check your link, then **Start button.cmd** after uploading the sketch and closing Serial Monitor. Enter the port shown by Arduino IDE. Both shortcuts prompt for your URL unless you save it in watchlist.txt. The terminal commands below do the same thing.

### Test in three steps

1. **Check the link.** Open your saved watchlist in Yahoo Finance, TradingView or another site. Copy its HTTPS address and confirm it returns to the right list in a fresh tab in your default browser. Some sites depend on the signed-in profile. Avoid login links, tokens and sharing links that grant access. Save the address alone in a plain text file named `watchlist.txt` beside `Watchlist.ps1`, or paste it when prompted. Git ignores this local file.

   Extract the project first. In the folder containing Watchlist.ps1, open a Windows PowerShell terminal. Review the script before running it. These commands use a process-only execution policy and leave system settings unchanged.

   ```powershell
   powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\Watchlist.ps1 -Test
   ```

   If Windows blocks the downloaded script, review its contents and use Properties > Unblock on the trusted script if allowed by your computer's policy. Expect one browser launch.

2. **Check USB.** Connect the Nano Matter with a USB-C data cable. In Arduino IDE 2, install the Silicon Labs board package from Boards Manager and select Arduino Nano Matter and its port. Choose Tools > Protocol stack > None. Open `StockButton/StockButton.ino` and upload. In Serial Monitor at 115200 baud press the user button (avoid RESET). Expect one `STOCK_BUTTON` line even if held for three seconds. Release and press again for a second line. Close Serial Monitor to free the port.

3. **Run the listener.** Replace COM4 with the port you just used.

   ```powershell
   powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\Watchlist.ps1 -Port COM4
   ```

   Wait for the listening message. Press, hold, release, and press again. Expect two launches total. Add `-DryRun` to print detections without opening the browser. Keep this terminal running while using the button. Stop with Ctrl+C before uploading or opening Serial Monitor. Restart after unplugging the board or changing the link. If the port is missing, verify the cable and check Windows Device Manager under Ports.

### After the bench test

With USB disconnected, connect a normally open momentary switch between D2 and GND. Change the sketch's buttonPin to D2 and upload again. The internal pull-up handles the idle state. Repeat the test before measuring the switch and board for the A1 mini enclosure.

### Serial developer checks

```sh
arduino-cli compile -b SiliconLabs:silabs:nano_matter:protocol_stack=none StockButton
g++ -std=c++11 tests/button.cpp -o /tmp/button-test && /tmp/button-test
pwsh -NoProfile -File tests/listener.ps1
```

The tests simulate pin changes and replace the browser launcher. The Windows COM port and real browser require the bench test above.
