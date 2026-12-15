# Stock button

Press the Nano Matter user button to open one saved watchlist in your Windows default browser. A running Windows PowerShell listener translates a fixed USB serial message into a browser launch. The board receives no credentials and needs no network. Each press can open another tab.

## Windows shortcuts

Extract the ZIP first. Review the scripts before running them. Double-click **Test watchlist.cmd** to check your link, then **Start button.cmd** after uploading the sketch and closing Serial Monitor. Enter the port shown by Arduino IDE. Both shortcuts prompt for your URL unless you save it in watchlist.txt. The terminal commands below do the same thing.

## Test in three steps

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

## After the bench test

With USB disconnected, connect a normally open momentary switch between D2 and GND. Change the sketch's buttonPin to D2 and upload again. The internal pull-up handles the idle state. Repeat the test before measuring the switch and board for the A1 mini enclosure.

## Developer checks

```sh
arduino-cli compile -b SiliconLabs:silabs:nano_matter:protocol_stack=none StockButton
g++ -std=c++11 tests/button.cpp -o /tmp/button-test && /tmp/button-test
pwsh -NoProfile -File tests/listener.ps1
```

The tests simulate pin changes and replace the browser launcher. The Windows COM port and real browser require the bench test above.
