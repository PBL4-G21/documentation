Testing {#testing}
=======

[TOC]

The first table records checks reported by the team. The reproducible simulation below runs separately and needs no display hardware.

# Checks

| Check | Where | Result |
|---|---|---|
| `prepare` in measured and geometry mode, `pattern --save` for both sides | One Mac, no projector | <span class="ol-ok">Passed</span>: files identical before and after adding the comments (2026-12-24) |
| Geometry mode on the projectors | Room | <span class="ol-ok">Used</span>: reported in the README of `image_blending_pbl4` |
| Gamma chosen with `tune` | Room | <span class="ol-ok">Used</span>: 1.8, chosen by eye (same README) |

# Simulated screen

@image html preview_1_no_blending.png "Before blending, both frames contribute full brightness in the overlap." width=100%

@image html preview_2_blended.png "After blending, the masks divide the light between the projectors." width=100%

# Reproduce the simulation

Install the application dependencies as described in @ref setup. In the same Python environment, from the `documentation` directory run

```bash
python3 tools/check_example.py
```

This uses a temporary configuration, runs both preparation modes and exports both rulers. In measured mode the test compares the simulation with the input resized to 1973 × 800 pixels. These results cover the 587 shared columns and all three colour channels on a scale of 0–255.

| Lake panorama, gamma 1.8 | Mean absolute error | Maximum error |
|---|---:|---:|
| Before blending | 43.2549 | 81 |
| After blending | 0.0866 | 1 |

The simulation uses the same gamma for rendering and blending. A physical check is still needed for alignment and brightness. Compare the top, centre and bottom of the seam on a uniform grey background.

# Recording a room test

Record the test, location, result and date in the table. To include a photo, save it in `documentation/doxygen/figures/` and add this line.

```
\image html wall-test.jpg "Blended picture, gamma 1.8" width=80%
```
