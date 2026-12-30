Design {#design}
======

[TOC]

The UML diagrams are in the `uml_diagrams` repository: `PBL4_G2_UMLDiagram.asta` and one PNG
per diagram. The Python files in `pbl4_g2/` were generated from the class diagrams with M+ and
then filled with our code. Doxygen copies the PNGs from `uml_diagrams`, so rebuild these pages
after a diagram changes.

# Use cases

\image html UseCase.png "Use cases: what the operator does with the system" width=90%

# Classes

\image html Class_Overview.png "Class overview: the whole program" width=100%

pbl4_g2::blending_app::BlendingApp creates every other object. The two detailed views split
the classes by job.

\image html Class_Geometry.png "Geometry: the calculation classes" width=100%

\image html Class_AppOutput.png "Application and projector output" width=100%

pbl4_g2::projector_output::ProjectorOutput is the abstract parent of the three windows
pbl4_g2::image_output::ImageOutput, pbl4_g2::pattern_output::PatternOutput and
pbl4_g2::tuner_output::TunerOutput. Each child implements `run()`.

# From the picture file to the projectors

\image html Activity_ShowBlendedImage.png "Activity: show a blended image" width=70%

\image html Communication_PrepareAndShow.png "Communication: objects working together in prepare and show" width=100%

\image html Deployment.png "Deployment: one laptop per projector" width=90%

# Overlap

`prepare` can get the overlap in two ways. They do not update each other.

| | Geometry mode | Measured mode |
|---|---|---|
| Input | Tape-measure values in the `measured` block | `overlap_px` in `config.json`, or `--overlap-px` |
| Command | `prepare --geometry` | `prepare` when an overlap is set |
| Masks | pbl4_g2::mask_generator::MaskGenerator::generate() | pbl4_g2::mask_generator::MaskGenerator::from_overlap_pixels() |
| Cutting | pbl4_g2::image_splitter::ImageSplitter::split() | pbl4_g2::image_splitter::ImageSplitter::split_by_overlap() |

In measured mode the two pictures lie side by side at the same height:

For the supplied example, the left frame spans columns 0–1279 and the right frame spans 693–1972. Both projectors display columns 693–1279.

@image html overlap.svg "Shared columns and ideal light contributions in the measured example." width=100%

<div class="ol-eq">
screen width [px] = 2 · width − overlap_px
</div>

# Geometry

The screen is the plane z = 0, x points right, y points down, and the projectors sit at
z < 0 facing +z. All lengths are in metres. Each projector is a pinhole model: a pixel is a ray
from the lens.

- **Forward ray tracing** finds the screen point each pixel lights
  (pbl4_g2::projector::Projector::screen_points()).
- **Inverse ray tracing** finds the pixel that lights a given screen point
  (pbl4_g2::projector::Projector::screen_to_pixel()).

<div class="ol-eq">
throw ratio = distance to screen / width of the projected picture<br/>
overlap [px] ≈ (picture width − lens distance) / picture width · resolution width
</div>

The model assumes both projectors are level, at the same height and pointing straight at the
screen, with no lens shift or keystone.

# Masks

A mask is a number from 0 to 1 for each projector pixel. Outside the overlap it is 1.

- **Type A (step):** 1 / number of projectors lighting the point. The hard step stays
  visible, so it is only saved for comparison.
- **Type B (smooth):** own distance to the image edge, divided by the sum of the distances
  of both projectors. Used for the blended pictures in geometry mode.
- **Measured:** a straight ramp over `overlap_px` columns, mirrored for the right side.

<div class="ol-eq">
type A = 1 / n<br/>
type B = d<sub>own</sub> / (d<sub>left</sub> + d<sub>right</sub>)<br/>
measured (left) = 1 − (i + 0.5) / overlap_px &nbsp;<span>i: column inside the overlap</span>
</div>

# Gamma

A projector turns pixel value v (0..1) into light v<sup>γ</sup>. The **light** of both
projectors has to add up to 1, so the mask is corrected last:

<div class="ol-eq">
mask = share of the light<sup>1/γ</sup>
</div>

See pbl4_g2::mask_generator::MaskGenerator::apply_gamma().

# Preview

pbl4_g2::screen_simulator::ScreenSimulator turns both pictures into light, adds them and
turns the sum back into pixel values. It uses the same gamma as the masks, so the preview
looks right for any gamma. A wrong gamma only shows on the real screen.


# Python imports

@image html dependencies.svg "Each arrow follows an import from one Python module to another." width=100%

The checked build updates this figure with Graphviz when available. The UML diagrams above show the intended design. The import diagram shows static dependencies in the Python source.
