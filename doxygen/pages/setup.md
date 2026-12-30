Setup guide {#setup}
===========

[TOC]

# What you need

| Item | Notes |
|---|---|
| 2 projectors | Same picture mode and settings on both |
| 2 laptops | One per projector, connected as an **extended** display. No network needed |
| Python 3 | `python3 --version` |
| Tape measure | For geometry mode |

# 1. Install (each laptop)

From the `image_blending_pbl4` folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip3 install -r requirements.txt
```

This installs `opencv-python` and `numpy`. Do not use `opencv-python-headless`: it cannot open
windows.

# 2. Try it without projectors

The application saves the computed projector settings when it runs. Use a copy for this example so the real calibration and images stay intact.

```bash
mkdir -p demo
cp config.json demo/room.json
python3 main.py --config demo/room.json --out demo prepare
python3 main.py --config demo/room.json pattern --side left --save demo/left_pattern.png
python3 main.py --config demo/room.json pattern --side right --save demo/right_pattern.png
```

Open the two files in `demo/preview/` and compare them with the images on the @ref testing page. The settings copy resets each time you repeat the copy command.

# 3. Set up the room

1. Put both projectors at the same height, pointing straight at the screen. Do not move them
   after measuring.
2. Turn off dynamic contrast, eco mode and automatic brightness on both projectors.
3. Set each projector's display to **Extend**, at its own resolution without scaling, with its top
   edge level with the laptop screen.
4. Get the overlap in one of two ways:
   - **Geometry mode:** measure the lens distance, the width of one picture and the distance to the
     screen, and write them into the `measured` block (see @ref settings_ref).
   - **Measured mode:** show the ruler on both projectors, read where the blue picture starts on the
     red ruler, and write that number as `overlap_px`.
     ```bash
     python3 main.py pattern --side left  --offset-x 1470   # left laptop
     python3 main.py pattern --side right --offset-x 1470   # right laptop
     ```
5. Use the same `config.json` on both laptops, then continue on the @ref running page.

# Problems

| What you see | What to do |
|---|---|
| Bright band in the overlap | Lower the gamma, or raise the overlap (measured mode) |
| Dark band in the overlap | Raise the gamma, or lower the overlap (measured mode) |
| Doubled picture in the middle | The setup does not match the numbers: measure again without moving anything |
| One picture higher, tilted or bigger | Level and match the projectors; the program does not correct this |
| Window opens on the laptop screen | Check that the displays are extended, and check `--offset-x` |
| `ValueError` or `KeyError` at the start | Fix the `measured` block (see @ref settings_ref) |
| Keys do nothing in `tune` | Click the window once |
