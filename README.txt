Pulse 1.1 - Click Connect Azoth for direct 2.4 GHz control. G-Helper can stay installed. Aura is only a fallback when no Azoth receiver is detected. Stop Preview motion to use idle lighting. The earlier Aura instructions below apply only to fallback mode.
PULSE   /   ROG AZOTH      Windows 11 x64 • experimental build

1   Extract the whole ZIP to a writable folder. Open Start.cmd. The first
    run uses Python 3.12 x64, offers installation via winget if needed,
    creates a private .venv folder and downloads packages from PyPI.
    Keep the console open. If setup fails, check Python, Microsoft Edge
    WebView2 Runtime and Microsoft Visual C++ 2015–2022 x64 runtime.
    You can run Start.cmd again. No admin mode is needed for Pulse.

2   Try Preview motion with the game closed. Click a hero, change the two
    color swatches, and stop the preview to edit the idle keys. Each hero
    has a starter layout based on common PC controls. Match it to your
    bindings manually. Brightness, speed and idle mode are global.
    Preview motion overrides idle until stopped. In game, movement and
    selected keys or mouse button presses start motion. Q, E, Shift, R and
    Space trigger extra effects if selected. These react to presses even
    when abilities are unavailable. No cooldown or combat data is used.

3   Connect Aura requests ASUS Aura SDK control. It needs the ASUS Aura
    service and Azoth device support, usually installed via Armoury Crate.
    G-Helper alone does not provide this COM interface. Pulse does not change
    laptop power settings. Avoid simultaneous lighting controllers. ASUS
    software may also control laptop profiles or other synced lighting.
    Keep the laptop out of your Aura Sync group if possible.
    First try your 2.4 GHz receiver, then a USB data cable in wired mode.
    If no device appears, check that ASUS recognizes it under Aura Sync
    and allows SDK control. Close competing effects and reconnect.
    Pulse writes only to a device with AZOTH in its name. Firmware, wireless
    mode and SDK support affect speed and key availability. Fn is reserved.
    If lighting looks wrong, disconnect and restore the ASUS lighting preset.

4   Recognition is optional. No third-party app can promise account safety.
    This is unofficial, with no Blizzard approval. If you require zero
    third-party risk, close Pulse before starting Overwatch.
    Manual mode reads no screen pixels unless you request Learn portrait.
    Pulse checks the foreground window title and polls key states while
    Overwatch is active. It never sends input or reads game memory.

    For recognition use borderless mode with an unobscured HUD. Auto-detect
    starts off each launch. Hold Tab for a few seconds with auto on for
    local recognition of an English hero name in the right scoreboard panel.
    Two agreeing reads are needed. Layout or OCR differences can prevent it.
    For automatic switching without Tab, teach each desired hero once.
    In Practice Range spawn as the hero, switch to Pulse, select that hero,
    click Learn portrait and return within six seconds. Keep Tab released.
    Check the thumbnail under Recognition setup. Center it on a distinctive
    portion of the portrait, avoiding background, health bars and text.
    X and Y are percentages from the left and top of the game client.
    Size is a percentage of client height. Apply and relearn if needed.
    One sample per hero is kept. Changing skins, HUD or resolution may
    require relearning. Uncertain matches retain the previous profile.
    A wrong match is possible. Disable Auto-detect to override manually.

5   Settings and grayscale 32 x 32 portrait vectors stay under
    %LOCALAPPDATA%\PulseAzoth\profiles.json. The last crop is shown in
    memory for alignment. Pulse sends no screenshots or key history.
    Close the app and rename profiles.json for a full reset. To remove
    Pulse delete the extracted folder and saved settings.

Test scope
    test.py checks 55 profiles, idle layouts, distinct motion, name matching
    and simulated portrait vectors. Windows setup, Aura hardware, real game
    capture, OCR accuracy and WebView2 rendering still need device tests.
    The separate browser preview is a simulation and saves no changes.

References
    https://www.asus.com/microsite/aurareadydevportal/tutorial_python.html
    https://overwatch.blizzard.com/en-us/heroes/
    https://us.forums.blizzard.com/en/overwatch/t/unauthorized-third-party-software/213220/

