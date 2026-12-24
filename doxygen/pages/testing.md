Testing {#testing}
=======

[TOC]

There are no automated tests in `image_blending_pbl4`. The checks below were done by hand.

# Checks

| Check | Where | Result |
|---|---|---|
| `prepare` in measured and geometry mode, `pattern --save` for both sides | One Mac, no projector | <span class="ol-ok">Passed</span>: files identical before and after adding the comments (2026-12-24) |
| Geometry mode on the projectors | Room | <span class="ol-ok">Used</span>: reported in the README of `image_blending_pbl4` |
| Gamma chosen with `tune` | Room | <span class="ol-ok">Used</span>: 1.8, chosen by eye (same README) |

# Recording a room test

Add a row to the table: what was tested, where, the result and the date. To show a photo, put it
in `documentation/doxygen/photos`, add that folder to `IMAGE_PATH` in the Doxyfile and write

```
\image html wall-test.jpg "Blended picture, gamma 1.8" width=80%
```
