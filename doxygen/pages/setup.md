Setup guide {#setup}
===========

[TOC]

# What you need

| Item | Notes |
|---|---|
| 2 projectors | Room projectors run at 1280 × 800 |
| 1 or 2 Macs | One Mac per projector for video; one Mac with two outputs also works for pictures |
| Python 3.10 or newer | `python3 --version` |
| Cable or hotspot | Only for video on two Macs: university Wi-Fi often blocks traffic between devices |
| Tape measure | To measure **w** and **d** on the wall |

# 1. Install (each Mac)

Get the repository, then from its folder:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pytest                             # 66 tests, all should pass
```

Install the pinned versions from `requirements.txt` on **both** Macs (numpy 2.5.5,
opencv-python 5.1.0.95). Different versions can give a different settings fingerprint.

# 2. Try it without projectors

```bash
python main.py settings.json --preview                       # picture, simulated wall
python main.py settings.video.json --preview --start-in 0    # video, simulated wall
python main.py settings.json --save out                      # writes left.png, right.png, wall.png
```

`--preview` shows both halves blended on one simulated wall, so you can check the program
before going to the room.

# 3. Set up the room

1. Set each Mac's display mode to **Extend** (not Mirror). The program puts the window on
   the external screen by itself; `window_positions` in the settings overrides this.
2. Show the grid on each projector:
   ```bash
   python tools/show_test_pattern.py
   ```
3. Measure **w** (width of one projected picture) and **d** (left edge of the left
   picture to left edge of the right picture) in cm. Write them into **both** settings
   files (see @ref settings_ref).
4. Run `main.py` on both Macs and press <kbd>t</kbd> for the grid. Lines must continue
   through the overlap. Move the projectors, or change w and d, until they do.
5. If a projector is tilted, fix its shape on that Mac:
   ```bash
   python tools/adjust_keystone.py settings.json --side left
   ```
   Drag the corners (or <kbd>1</kbd>–<kbd>4</kbd> and the arrow keys) until the grid is a
   rectangle lined up with the other projector, then press <kbd>Enter</kbd> to save. Copy the
   `keystone` value into the video settings file too.
6. Press <kbd>t</kbd> until **white** and then **gray**: no bright or dark band should be
   visible. If there is one, try <kbd>g</kbd> / <kbd>h</kbd> (gamma) and write the best
   gamma into the settings files.

\note The w and d values in the settings files are placeholders until the room is
      measured (RES-3).

# 4. Network for video on two Macs

1. Connect the Macs with an Ethernet/Thunderbolt cable or a phone hotspot.
2. Find the follower's IP: *System Settings → Network*, or `ipconfig getifaddr en0`.
3. The first time the follower runs, macOS asks *"Allow incoming network connections?"*
   for Python. Click **Allow**, otherwise no packets arrive.

The commands for leader and follower are on the @ref running page.

# Problems

| What you see | What to do |
|---|---|
| `sync:` never says the follower connected | Use a cable or hotspot; check the IP; allow incoming connections on the follower |
| Follower warns the fingerprint differs | Settings (w, d, gamma, curve) or video differ between the Macs: copy the same files |
| A video does not open | Re-encode it as H.264 `.mp4` |
| Bright or dark band in the overlap | Change gamma with <kbd>g</kbd> / <kbd>h</kbd>; check w and d |
| Window opens on the laptop screen | Set display mode to Extend, or set `window_positions` |
