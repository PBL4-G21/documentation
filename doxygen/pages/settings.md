Settings reference {#settings_ref}
==================

[TOC]

The program reads one JSON file: `settings.json` for pictures and `settings.video.json`
for video. Both Macs use the **same** file; only `side` differs, and `--side` overrides it.
stitcher::settings::Settings loads and checks the file; a wrong value stops the program
with exit code 2 and names the value.

# Example

```json
{
  "projector_resolution": [1280, 800],
  "image_width_cm": 134.0,
  "projector_spacing_cm": 108.0,
  "source_path": "assets/sample_whole.jpg",
  "side": "left",
  "projector_gamma": 2.2,
  "blend_curve": "smoothstep",
  "scale_mode": "cover",
  "keystone": {"left": null, "right": null},
  "window_positions": {"left": null, "right": null}
}
```

# Fields

| Field | Required | Meaning | Allowed values |
|---|---|---|---|
| `projector_resolution` | yes | One projector, `[width, height]` px | Two whole numbers > 0. Room projectors: `[1280, 800]` |
| `image_width_cm` (w) | yes | Width of ONE projected picture on the wall, cm | > 0 |
| `projector_spacing_cm` (d) | yes | Left edge of left picture → left edge of right picture, cm | > 0 and smaller than w |
| `source_path` | yes | Picture or video, relative to the settings file | Picture, or `.mp4 .mov .m4v .avi .mkv .webm` |
| `side` | no | Which projector this run drives | `left` (default), `right` |
| `projector_gamma` | no | Display gamma; makes the two halves add up in light | 1.0–3.0, default 2.2 |
| `blend_curve` | no | Shape of the fade | `smoothstep` (default), `linear` |
| `scale_mode` | no | How the source fits the canvas | `cover` (fill, cut edges, default), `contain` (black bars) |
| `keystone.left` / `.right` | no | Corners TL, TR, BR, BL in projector px | `null`, or 4 `[x, y]` points |
| `window_positions.left` / `.right` | no | Top-left of that projector's screen on the desktop | `null`, or `[x, y]` |

\note The w and d values in the repository are placeholders until the room is measured (RES-3).

# What w and d do

With the example values, w = 134 cm and d = 108 cm:

<div class="ol-eq">
overlap = (134 − 108) / 134 · 1280 = 248 px<br/>
canvas = 2 · 1280 − 248 = 2312 × 800 px
</div>

stitcher::geometry::Geometry does this calculation. If d ≥ w the pictures do not overlap
and the file is refused.

# Changing settings while running

The keys <kbd>g</kbd> / <kbd>h</kbd> and <kbd>c</kbd> change gamma and curve only for the
current run. Write the values you want to keep into the file on **both** Macs.
`tools/adjust_keystone.py` writes the keystone corners into the file for you
(stitcher::settings_file::update_settings).
