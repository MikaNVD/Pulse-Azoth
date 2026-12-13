# Pulse Azoth

[![Windows checks](https://github.com/MikaNVD/Pulse-Azoth/actions/workflows/checks.yml/badge.svg)](https://github.com/MikaNVD/Pulse-Azoth/actions/workflows/checks.yml)
[Download the latest release](https://github.com/MikaNVD/Pulse-Azoth/releases/latest) ? [Troubleshooting](docs/SETUP.md) ? [Release history](CHANGELOG.md)

Pulse is a Windows lighting app for the ROG Azoth. Choose a hero manually or enable local HUD recognition to switch profiles. Each of the 55 included heroes has a palette, a motion pattern and three ability effects.

> [!WARNING]
> **Unofficial community project.** Pulse is independently developed. It is not affiliated with, sponsored by, endorsed by or approved by Blizzard Entertainment, the Overwatch team, ASUS or Republic of Gamers. Names and trademarks belong to their respective owners.
>
> **I cannot guarantee that you will not be banned, suspended or otherwise penalized for using Pulse.** You assume the risk of using third-party software. Review [Blizzard's legal terms](https://www.blizzard.com/legal) before playing. If you need zero risk from Pulse, close it before starting the game.

![Keyboard diagram showing a static Winston palette and a Jump Pack animation frame](docs/lighting.svg)

*Illustration generated from the lighting engine. The physical LEDs can look different.*

## Compatibility

| Connection | Status |
| --- | --- |
| Original ROG Azoth, dedicated 2.4 GHz receiver, ANSI | Tested on Windows 11 with the 81-key layout |
| Original Azoth over USB | Experimental. Try the USB setting if both cable and receiver are attached. |
| Azoth X, wired or dedicated receiver | Experimental, explicit selection required |
| ISO layout | Experimental. The extra switch follows left Shift. The preview stays ANSI. |
| ASUS Aura SDK | Experimental fallback for devices identified as AZOTH with per-key support |
| Bluetooth, shared Omni receiver via direct HID, Azoth Extreme, other keyboards | No verified direct support |

A particular laptop, GPU, G-Helper or Armoury Crate installation is **not required** for direct control. Firmware, wireless sleep and competing RGB utilities can affect output.

## Install on Windows

1. Use Windows 11 x64 with **Python 3.12 x64**, the Python launcher and [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/). If Python is missing, the launcher offers a per-user installation via WinGet.
2. Open the [latest release](https://github.com/MikaNVD/Pulse-Azoth/releases/latest), download **Pulse-Azoth-1.6.0.zip** and extract the entire folder somewhere writable. This is a source distribution. It does not contain a signed installer.
3. Double-click **Start.cmd** as your regular Windows user. The first launch needs internet access to install the packages in requirements.txt into a local virtual environment. Leave the console open.
4. Wake the keyboard, close competing RGB effects and choose **Connect Azoth**. The first test can be done without opening Overwatch. Choose a hero and click **Preview motion**.
5. Stop preview to return to the selected lighting mode. Open **Connection and layout** for manual device selection. Reconnect after changing the setting.

## Customize lighting

Open **Profiles** after choosing a hero. Mode, brightness, speed, vibrance and the four input switches save separately for each hero. Manual and automatic hero switches load these settings and stop any previous preview or effect. On first upgrade each hero inherits your previous global settings.

- **Static theme** uses Movement for WASD, Ctrl and Space, Abilities for assigned ability keys, relevant reload keys and **left Alt** for perk selection, and Rest for the remaining keys. Left Alt is an indicator. It does not select perks or send input.
- **Selected keys** lights only highlighted keys between effects. **Continuous** runs the animation across the keyboard. For steady keys without reactions, choose Static theme or Selected keys and click **Turn all off**.
- **Copy settings** copies the selected source hero's mode, sliders and effect switches to the active hero. **Restore profile defaults** resets those settings only. Palettes, highlights, bindings and recognition samples remain independent. Device and HUD settings are shared.
- **Keybinds** stores multiple inputs per hero. Click a chip to remove an input or select Add input. Pulse changes its lighting triggers only. A key press can trigger an effect even if the ability is unavailable.
- **Harmonize** suggests a contrasting background color. Resetting the palette keeps your bindings.

| Effect | Initial inputs |
| --- | --- |
| Ability 1 / 2 | Left Shift or Mouse 4 / E or Mouse 5 |
| Ultimate | Q |
| Melee | V or middle click |
| Primary / alternate | Left / right mouse button |

## Optional recognition and privacy

Auto-detect starts off each launch. In borderless mode, enter Practice Range with the HUD visible. Enable Auto-detect and wait for two consistent matches. Ability silhouettes work across many skins. The reference setup is 1920 ? 1200. Some skins, modes, HUD scales and cooldown states can prevent a match. The previous profile remains active when detection is uncertain.

Pulse checks the foreground window title and polls assigned buttons while Overwatch is active. With recognition enabled it captures small on-screen regions for the portrait, ability icons and, while Tab is held, the scoreboard. Learn portrait explicitly requests a timed capture even if auto-detect is off. Other overlays can appear in those regions. Processing stays local. The app does not read game memory, inject code or send game inputs.

Settings and grayscale recognition vectors are kept in **%LOCALAPPDATA%\\PulseAzoth**. Treat these files as personal data. Use Forget to clear a hero's samples. Read [setup and privacy details](docs/SETUP.md) for removal instructions.

## Development

Run `python test.py` and `python test_release.py -v` in the project environment. See [Contributing](CONTRIBUTING.md) and [third-party references](NOTICE.md). Hardware coverage is limited to the configurations listed above.
