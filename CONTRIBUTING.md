# Working on Pulse

Start with the [manual installation](docs/SETUP.md). Keep gameplay automation, input injection and memory inspection out of this project.

- app.py owns the window bridge, input polling, recognition and lighting thread.
- ui.html contains the local interface. Keep its script scoped so it cannot collide with the WebView bridge.
- engine.py renders RGB frames. kit.py maps heroes to abilities in roster order. Update them together and check every mapping if reordering.
- wireless.py handles HID reports. Only add model identifiers after confirming the control interface. Test disconnects and retries. Never send firmware or profile-save commands.
- icons.py compares on-screen shapes and grayscale descriptors. icons.npz is the bundled reference bank. The optional build utility expects reference-data/roster.json, reference-data/assets/<hero-key>/abilityN.png, portrait.png and refs/<collection>/<hero>.png. The source images are excluded.

Run both test commands from the README. Hardware tests are separate. Report the exact keyboard model, connection, layout, Windows version, firmware if known, and steps to reproduce. Describe whether the preview also fails. Remove identifying information from screenshots. Never attach credentials, full game captures, personal profiles or skin caches.
