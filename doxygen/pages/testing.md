Testing {#testing}
=======

[TOC]

# Automated tests

```bash
pytest          # 66 tests
```

| File | What it checks |
|---|---|
| `tests/test_stitcher.py` | Geometry, blend (light sums to 1), keystone, settings, no seam on the simulated wall |
| `tests/test_image_tools.py` | Single warp, live keys, test patterns, keystone editor, settings file updates, screen choice, command line, fingerprint |
| `tests/test_video.py` | Video player with fake windows; real UDP leader/follower on one computer |

The video tests include a follower that starts 1.5 s late with a clock 7 s wrong, live keys
reaching the follower, and the leader's position staying current when rendering is slow.

# Tried by hand

| Test | Where | Result |
|---|---|---|
| Leader and follower over localhost | One MacBook, windowed | <span class="ol-ok">Passed</span>: in step, no skipped frames, follower stopped with the leader |
| Pre-rendered videos, late-joining follower | One MacBook | <span class="ol-ok">Passed</span> |
| Full screen on the built-in screen, <kbd>f</kbd> toggle | One MacBook | <span class="ol-ok">Passed</span>: opens, toggles, closes cleanly |
| Full screen on the projectors (external screens) | Room | <span class="ol-open">Not yet tested</span> |
| Two separate Macs over the university network | Room | <span class="ol-open">Not yet tested</span> |
| macOS firewall prompt on the follower | Room | <span class="ol-open">Not yet tested</span> |
| Real w and d values, keystone | Room | <span class="ol-open">Not yet tested</span> |

On Wi-Fi with uneven delays the follower may correct itself more often; the count is
printed at the end. Use a cable if it is high.

# Recording a room test

Write each projector test as a row in the table above: what was tested, where, the result,
and a photo of the wall. Put photos in `assets/` and show them with

```
\image html wall-test-2026-12-18.jpg "Grid through the overlap, w = 134 cm, d = 108 cm" width=80%
```
