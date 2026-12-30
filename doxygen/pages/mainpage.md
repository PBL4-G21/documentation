Two-Projector Alpha Blending {#mainpage}
============================

OverLap shows one picture across two projectors. The strip where the two pictures overlap
is lit twice, so it is brighter than the rest. The program builds a mask for each projector
that fades its picture out across the strip, so the light of both adds up to normal
brightness. One laptop drives each projector; the laptops are not connected.

This documentation is made by Doxygen from the comments in the code
(`image_blending_pbl4`) and from the pages in `documentation/doxygen/pages`.
PBL4 Group G2-1, 2026.

The @ref setup page gets you started. To check the result without projectors, compare the two images under @ref testing.

| Page | What it covers |
|---|---|
| @ref setup | Install on each laptop, try it without projectors, set up the room |
| @ref running | The commands `prepare`, `pattern`, `tune` and `show` |
| @ref settings_ref | Every field of `config.json` |
| @ref design | The UML diagrams, the geometry and the mask formulas |
| @ref testing | What has been checked and what is still open |
| @ref coverage | Check Python documentation coverage and get the PDF from the full build |
| @ref writing_docs | How to comment code and rebuild these pages |
| @ref team | Members and roles |

# How it works

`prepare` takes one picture through five steps; `show` then puts one side on its projector:

<table class="ol-steps"><tr>
<td><b class="n">1</b><code>Configurator</code>Read config.json and build the two projectors.</td>
<td><b class="n">2</b><code>MaskGenerator</code>Build a fade mask for each projector.</td>
<td><b class="n">3</b><code>ImageSplitter</code>Cut the source picture into a left and a right part.</td>
<td><b class="n">4</b><code>apply_mask()</code>Multiply each part by its mask and save it.</td>
<td><b class="n">5</b><code>ImageOutput</code>Show one side full-screen on the projector.</td>
</tr></table>

pbl4_g2::blending_app::BlendingApp runs these steps, one method per command.

<div class="ol-eq">
light_left + light_right = 1 &nbsp;<span>everywhere in the overlap</span><br/>
mask = light<sup>1/γ</sup> &nbsp;<span>γ: projector gamma, from config.json</span>
</div>

The @ref design page explains how the weights change across the image. With the supplied settings, two 1280-pixel frames share 587 columns, giving a combined width of 1973 pixels.

\image html Class_Overview.png "Class overview: the main classes and how they are connected" width=100%

# Code map

| File | Role |
|---|---|
| main.py | Entry point: build_parser() and main() |
| pbl4_g2/blending_app.py | BlendingApp: one method per command; save_mask() |
| pbl4_g2/configurator.py | Read and write `config.json`, build the Projector objects |
| pbl4_g2/projector.py | Pinhole model of one projector; intersect_ray_plane() |
| pbl4_g2/mask_generator.py | Blending masks: step, smooth, from a measured overlap |
| pbl4_g2/image_splitter.py | Cut the picture for each projector; apply_mask() |
| pbl4_g2/screen_simulator.py | Before/after preview of the screen |
| pbl4_g2/projector_output.py | Abstract full-screen window on one projector |
| pbl4_g2/image_output.py | Shows the final picture |
| pbl4_g2/pattern_output.py | Shows the ruler for measuring the overlap |
| pbl4_g2/tuner_output.py | Changes overlap and gamma with keys |

The **Classes** and **Files** tabs list every class and file.
