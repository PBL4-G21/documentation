Settings reference {#settings_ref}
==================

[TOC]

The program reads one JSON file, `config.json`. Both laptops must use the **same** values.
pbl4_g2::configurator::Configurator loads and saves the file.

# Example

```json
{
  "gamma": 1.8,
  "overlap_px": 587,
  "measured": {
    "resolution": "1280 x 800",
    "distance_between_lenses_m": 0.939,
    "projected_image_width_m": 1.735,
    "distance_to_screen_m": 2.176
  },
  "projectors": [{}, {}]
}
```

The two objects in `projectors` are placeholders. On startup, the application fills both from `measured`. Keep both entries in the list.

# Fields

| Field | Meaning |
|---|---|
| `measured.resolution` | Resolution of the projector, written as `"width x height"` with spaces around the `x` |
| `measured.distance_between_lenses_m` | Distance between the two lenses [m] |
| `measured.projected_image_width_m` | Width of ONE projected picture on the screen [m] |
| `measured.distance_to_screen_m` | Distance from the lenses to the screen [m] |
| `overlap_px` | Overlap [px]. Used in measured mode; `tune` writes it. With zero or no configured value, `prepare` uses geometry mode unless a positive overlap is supplied on the command line |
| `gamma` | Projector gamma, used in both modes; `tune` writes it. 2.2 if missing |
| `projectors` | Name, position, resolution and throw ratio of both projectors. Do not edit |

\attention The `projectors` block is rebuilt from `measured` and the file is saved **every time the
program starts**, so edits to that block are lost. A value that is missing or is not a
number, or a resolution written as `1280x800`, stops every command with an error.

# What the measured values do

With the example values:

<div class="ol-eq">
throw ratio = 2.176 / 1.735 = 1.254<br/>
overlap ≈ (1.735 − 0.939) / 1.735 · 1280 ≈ 587 px
</div>

pbl4_g2::configurator::Configurator::update_projectors() does the first calculation. The lenses
are placed at x = ∓ half the lens distance.
