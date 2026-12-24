Running {#running}
=======

[TOC]

Run all commands from the `image_blending_pbl4` folder, the one with main.py. One laptop drives
the left projector and one the right: run `--side left` on the left laptop and `--side right` on
the right one. Set up the room first (see @ref setup).

The examples use `--offset-x 1470`. Replace it with the value for your screens
(see [Window position](#offset_x)).

# 1. Build the pictures

```bash
python3 main.py prepare --geometry     # geometry mode: tape-measure values
python3 main.py prepare                # measured mode: overlap_px from config.json
```

Run the same command on both laptops, with the same source picture and the same `config.json`.
Plain `prepare` uses measured mode whenever `overlap_px` is set; if you measured with a tape, use
`--geometry`.

# 2. Show the result

```bash
python3 main.py show --side left --what original --offset-x 1470   # before: bright band
python3 main.py show --side left --what blended  --offset-x 1470   # after
```

Any key closes the picture.

# 3. Tune, if a band is still visible

```bash
python3 main.py tune --side left --offset-x 1470
```

| Key | Action |
|---|---|
| <kbd>a</kbd> / <kbd>d</kbd> | Overlap −1 / +1 px |
| <kbd>A</kbd> / <kbd>D</kbd> | Overlap −10 / +10 px |
| <kbd>g</kbd> / <kbd>h</kbd> | Gamma −0.1 / +0.1 |
| <kbd>t</kbd> | Show or hide the values on the picture |
| <kbd>s</kbd> or <kbd>S</kbd> | Save `overlap_px` and `gamma` to `config.json` and close |
| <kbd>Esc</kbd> | Close without saving |

A bright band means the gamma is too high or the overlap too small; a dark band means the
opposite. Copy the saved values into `config.json` on the other laptop, then run `prepare` and
`show` again.

\note `tune` always shows the measured-mode mask. In geometry mode use it for the gamma only,
and keep using `prepare --geometry`.

# Window position {#offset_x}

`--offset-x` is the x position of the projector's screen on the desktop. It only chooses where the
window opens.

| Projector is | `--offset-x` |
|---|---|
| to the right of the main display | Width of the main display, e.g. `1470` |
| to the left of the main display | Minus the projector's width, e.g. `-1280` |
| mirrored, or the only screen | `0` (default) |

# Command line options

```bash
python3 main.py [--config config.json] [--out images] <command> [options]
```

| Command | Options | What it does |
|---|---|---|
| `prepare` | `--image PATH`, `--overlap-px N`, `--geometry` | Builds masks, blended pictures and previews |
| `pattern` | `--side`, `--offset-x N`, `--save FILE` | Shows the ruler, or writes it to a file |
| `tune` | `--side`, `--offset-x N`, `--image PATH` | Changes overlap and gamma with keys |
| `show` | `--side`, `--offset-x N`, `--what original\|blended\|pattern`, `--image PATH` | Shows one side full-screen |

`--side` is `left` or `right` and is required. The default picture is
`images/original/panorama_lake.jpg`. Exit codes: 0 ok, 1 the picture could not be read, 2 wrong
options. The options are defined in build_parser() in main.py.

# Output files

`prepare` writes into `images/` (or the `--out` folder):

| File | Content |
|---|---|
| `left/left_1_original.png`, `right/right_1_original.png` | Picture for each projector, not blended |
| `left/left_2_blended.png`, `right/right_2_blended.png` | Picture for each projector, blended |
| `masks/left_mask.png`, `masks/right_mask.png` | Blending masks |
| `masks/*_mask_typeA_step.png` | Step masks (geometry mode only) |
| `preview/preview_1_no_blending.png`, `preview/preview_2_blended.png` | Simulated screen |
