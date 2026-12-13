# Setup and troubleshooting

## Install manually

Run these commands in Command Prompt from the extracted folder if you prefer to inspect each step.

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe test.py
.venv\Scripts\python.exe test_release.py -v
.venv\Scripts\python.exe app.py
```

If an import fails with a missing DLL, check the Microsoft Visual C++ 2015?2022 x64 runtime and Python architecture. For a blank window, check WebView2. Open Start.cmd, not ui.html. The HTML needs the local Python bridge.

## Connection

Direct HID only addresses known ASUS vendor control interfaces. Auto tries the original wired keyboard, its receiver, then ASUS Aura. Select a specific transport to override this order. The optional Aura path requires ASUS LightingService, Aura SDK registration and device components. It may affect lighting control of other synchronized devices.

- **Receiver rejected a command** ? wake the keyboard, confirm the switch is set to RF and reconnect. Check that the receiver is paired. Close other Pulse instances and other RGB controllers.
- **Wrong physical layout** ? select ISO only for the corresponding keyboard and reconnect. ISO and Azoth X need physical validation. Disconnect if colors land on the wrong keys.
- **Animations freeze** ? check the reported frame rate and retries. Try the original receiver close to the keyboard. Four failed attempts stop per-key output. Pulse will not substitute a generic wave.
- **Lighting remains after exit** ? disconnect in the app first. Restoration is best effort. With the original receiver Pulse may read the relevant lighting profile from G-Helper's local config. Some custom effects must be reapplied manually.
- **Missing input effects** ? enable the relevant switch, stop preview, check the selected hero and verify side buttons have not been remapped by mouse software. Test buttons work outside the game.

## Recognition

Use a visible standard HUD. If the automatic match fails, ready the abilities or hold Tab for several seconds to try English scoreboard OCR. For a custom sample, choose the hero, click Learn portrait and return to the game within six seconds. Keep the portrait visible and release Tab. X and Y are percentages of game window width and height. Size is a percentage of height. The starting values are 5.35, 88.6 and 14.4. Relearn after changing HUD scale.

## Updates and removal

Close Pulse before updating. Extract a new version into a fresh folder and start it there. Settings are shared between installations. Back up profiles.json and skins.json locally before upgrades. To uninstall, close Pulse and remove the extracted folder. Remove %LOCALAPPDATA%\\PulseAzoth only if you also want to erase settings and learned samples. Python and system runtimes may be shared with other apps.
