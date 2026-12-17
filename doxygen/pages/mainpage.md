Two-Projector Stitching {#mainpage}
=======================

OverLap shows one picture or video across two projectors. It fades the overlap so the
join cannot be seen, and it corrects each projector's perspective (keystone). Videos play
on two Macs, one per projector, kept on the same frame over the network.

This documentation is made by Doxygen from the comments in the code and from the pages in
`docs/doxygen/pages`. PBL4 Group G2-1, 2026.

| Page | What it covers |
|---|---|
| @ref setup | Install on each Mac, try it without projectors, set up the room |
| @ref running | Commands for pictures and videos, two-Mac sync, keys while running |
| @ref settings_ref | Every field of `settings.json` and `settings.video.json` |
| @ref design | Modules, the UML diagrams, the overlap and blend formulas |
| @ref testing | Automated tests and what has been tried on real hardware |
| @ref writing_docs | How to comment code and rebuild these pages |
| @ref team | Members and roles |

# How it works

One picture goes through five steps for each projector:

<table class="ol-steps"><tr>
<td><b class="n">1</b><code>ImageSource</code>Read the picture or the current video frame.</td>
<td><b class="n">2</b><code>Geometry</code>Work out the overlap and scale the picture to the combined canvas.</td>
<td><b class="n">3</b><code>BlendMask</code>Fade this projector's half inside the overlap.</td>
<td><b class="n">4</b><code>Keystone</code>Pre-warp the half so it lands as a rectangle on the wall.</td>
<td><b class="n">5</b><code>ProjectorWindow</code>Show the result full-screen on the projector.</td>
</tr></table>

stitcher::pipeline::Pipeline ties the steps together. Scaling, cutting and keystone are
combined into one matrix, so a 1080p video frame takes about 2 ms (6 ms with keystone) on
an M-series Mac.

<div class="ol-eq">
overlap [px] = (w − d) / w · resX &nbsp;<span>w: width of one picture, d: left edge to left edge</span><br/>
canvas width [px] = 2 · resX − overlap<br/>
pixel weight = r(t)<sup>1/γ</sup>, &nbsp;r(t) + r(1 − t) = 1 &nbsp;<span>light of both projectors adds up to 1</span>
</div>

The full explanation, with the class and sequence diagrams, is on the @ref design page.

\image html Class_Overview.png "Class overview: the main objects and how they are connected" width=100%

# Code map

| Module | Role |
|---|---|
| stitcher/settings.py | Load and check the JSON settings |
| stitcher/geometry.py | Overlap, canvas, regions, source → frame matrix |
| stitcher/blend_mask.py | Gamma-aware fade across the overlap |
| stitcher/keystone.py, stitcher/keystone_editor.py | Perspective correction and its corner editor |
| stitcher/pipeline.py | Rendering, test patterns, wall simulation, settings fingerprint |
| stitcher/video_source.py | Frame-accurate video reading |
| stitcher/clock.py | Playback clock and shared start time |
| stitcher/sync.py | UDP leader/follower between the two Macs |
| stitcher/player.py | Video loop |
| stitcher/controls.py | Live keys |
| stitcher/screens.py, stitcher/display.py | Find the projector screen, full-screen windows |
| main.py | Command line entry point |
| tools/ | Test pattern, keystone adjuster, test video, export side videos |

The **Classes** and **Files** tabs list every class and file. Open items written with
`@todo` in the code are collected on the \ref todo "To-do list".
