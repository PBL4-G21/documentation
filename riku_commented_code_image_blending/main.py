"""!
@file main.py
@brief Entry point of the two-projector blending program.

Commands: prepare, pattern, tune and show. See README.md for how to run them in
the room.
"""
import argparse
import os
import sys

import cv2
import numpy as np

from mask_generator import MaskGenerator
from image_splitter import ImageSplitter, ScreenSimulator, apply_mask
from configurator import Configurator
from output import ImageOutput, PatternOutput, TunerOutput

## Default source picture.
ORIGINAL = "images/original/panorama_lake.jpg"

def save_mask(path, mask):
    """!
    @brief Save a mask as a grey-scale PNG (0..1 becomes 0..255).

    @param[in] path File to write.
    @param[in] mask Mask (float) [0..1].
    """
    cv2.imwrite(path, (np.clip(mask, 0, 1) * 255 + 0.5).astype(np.uint8))


class BlendingApp:
    """!
    @brief The application: one method per command.
    """
    def __init__(self, config_path="config.json", output_dir="images"):
        """!
        @brief Load the settings and build the projectors.

        @param[in] config_path Path of the settings file.
        @param[in] output_dir  Folder for generated pictures.
        """
        ## Settings manager (Configurator).
        self.config = Configurator(config_path)
        ## Folder for generated pictures.
        self.output_dir = output_dir
        ## Projectors built from the settings.
        self.projectors = self.config.projectors()

    def make_folders(self):
        """!
        @brief Create the left/, right/, masks/ and preview/ output folders.

        @return Dict folder name -> path.
        """
        folders = {k: os.path.join(self.output_dir, k) for k in ("left", "right", "masks", "preview")}
        for path in folders.values():
            os.makedirs(path, exist_ok=True)
        return folders

    @staticmethod
    def read_image(path):
        """!
        @brief Read a picture file.

        @param[in] path Picture file.
        @return The picture, or None if it cannot be read (a message is printed).
        """
        image = cv2.imread(path)
        if image is None:
            print(f"cannot read image {path}", file=sys.stderr)
        return image

    def prepare(self, image_path=ORIGINAL, overlap_px=0, geometry=False):
        """!
        @brief Command "prepare": masks, blended pictures and previews.

        Uses measured mode when an overlap is known (argument or config.json), otherwise
        geometry mode.

        @param[in] image_path Source picture.
        @param[in] overlap_px Overlap [px]; 0 uses the value in config.json.
        @param[in] geometry   True to ignore the overlap and use the geometry model.
        @return Exit code: 0 ok, 1 if the picture cannot be read.
        """
        source = self.read_image(image_path)
        if source is None:
            return 1
        folders = self.make_folders()
        gamma = self.config.gamma()
        overlap = 0 if geometry else (overlap_px or self.config.overlap_px())

        if overlap:
            print(f"measured mode: overlap {overlap} px, gamma {gamma}")
            w, h = self.config.resolution()
            masks = MaskGenerator.from_overlap_pixels(w, h, overlap, gamma)
            parts = ImageSplitter.split_by_overlap(source, w, h, overlap)
        else:
            print("geometry mode:")
            for p in self.projectors:
                print(" ", p)
            gen = MaskGenerator(self.projectors, gamma)
            masks = gen.generate(MaskGenerator.TYPE_SMOOTH)
            for name, m in gen.generate(MaskGenerator.TYPE_STEP).items():
                save_mask(os.path.join(folders["masks"], f"{name}_mask_typeA_step.png"), m)
            parts = ImageSplitter(self.projectors).split(source)

        outputs = {}
        for name, mask in masks.items():
            save_mask(os.path.join(folders["masks"], f"{name}_mask.png"), mask)
            outputs[name] = apply_mask(parts[name], mask)
            cv2.imwrite(os.path.join(folders[name], f"{name}_1_original.png"), parts[name])
            cv2.imwrite(os.path.join(folders[name], f"{name}_2_blended.png"), outputs[name])

        if overlap:
            before = ScreenSimulator.render_measured(parts, overlap, gamma)
            after = ScreenSimulator.render_measured(outputs, overlap, gamma)
        else:
            sim = ScreenSimulator(self.projectors, gamma)
            before, after = sim.render(parts), sim.render(outputs)
        cv2.imwrite(os.path.join(folders["preview"], "preview_1_no_blending.png"), before)
        cv2.imwrite(os.path.join(folders["preview"], "preview_2_blended.png"), after)
        print(f"wrote results to {self.output_dir}/  (left/, right/, masks/, preview/)")
        return 0

    def pattern(self, side, offset_x=0, save_path=None):
        """!
        @brief Command "pattern": show the ruler pattern, or save it to a file.

        @param[in] side      "left" or "right".
        @param[in] offset_x  X of the projector display on the desktop [px].
        @param[in] save_path File to write the pattern to; None shows it on the projector.
        @return Exit code 0.
        """
        w, h = self.config.resolution()
        out = PatternOutput(side, w, h, offset_x)
        if save_path:
            cv2.imwrite(save_path, out.make())
            print(f"wrote {save_path}")
        else:
            out.run()
        return 0

    def tune(self, side, image_path=ORIGINAL, offset_x=0):
        """!
        @brief Command "tune": change the overlap and gamma live on the projector.

        Saves the chosen values to config.json when S is pressed.

        @param[in] side       "left" or "right".
        @param[in] image_path Source picture.
        @param[in] offset_x   X of the projector display on the desktop [px].
        @return Exit code: 0 when saved or cancelled, 1 if the picture cannot be read.
        @attention Enter the same values in config.json on the other laptop too.
        """
        source = self.read_image(image_path)
        if source is None:
            return 1
        w, h = self.config.resolution()
        overlap = self.config.overlap_px() or w // 6
        part = ImageSplitter.split_by_overlap(source, w, h, overlap)[side]
        result = TunerOutput(side, part, overlap, self.config.gamma(), offset_x).run()
        if result is None:
            print("cancelled, nothing saved")
            return 0
        self.config.save_tuning(*result)
        print(f"saved overlap_px={result[0]}, gamma={result[1]:.1f} to {self.config.path}")
        print("Use the SAME values on the other laptop, then run 'prepare'.")
        return 0

    def show(self, side, offset_x=0, what="blended", image_path=None):
        """!
        @brief Command "show": show one side full-screen.

        @param[in] side       "left" or "right".
        @param[in] offset_x   X of the projector display on the desktop [px].
        @param[in] what       "original", "blended" or "pattern".
        @param[in] image_path Picture to show instead of the generated one.
        @return Exit code: 0 ok, 1 if the picture is not found.
        """
        w, h = self.config.resolution()
        if what == "pattern" and not image_path:
            PatternOutput(side, w, h, offset_x).run()
            return 0
        if not image_path:
            number = "1_original" if what == "original" else "2_blended"
            image_path = os.path.join(self.output_dir, side, f"{side}_{number}.png")
        image = self.read_image(image_path)
        if image is None:
            print(f"{image_path} not found - run 'prepare' first", file=sys.stderr)
            return 1
        image = cv2.resize(image, (w, h), interpolation=cv2.INTER_AREA)
        print(f"showing {image_path} (any key closes)")
        ImageOutput(side, image, offset_x).run()
        return 0

def build_parser():
    """!
    @brief Build the command-line parser.

    @return argparse.ArgumentParser with the commands prepare, pattern, tune and show.
    """
    parser = argparse.ArgumentParser(description="PBL4 two-projector blending")
    parser.add_argument("--config", default="config.json")
    parser.add_argument("--out", default="images",
                        help="folder for generated images (default: images)")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_side(p):
        """!
        @brief Add the --side and --offset-x options to a command.

        @param[in] p Sub-parser of the command.
        """
        p.add_argument("--side", required=True, choices=["left", "right"])
        p.add_argument("--offset-x", type=int, default=0,
                       help="x of the projector display, e.g. 1440 for an extended screen")

    p = sub.add_parser("prepare", help="build masks and blended images")
    p.add_argument("--image", default=ORIGINAL)
    p.add_argument("--overlap-px", type=int, default=0,
                   help="measured overlap in pixels (overrides config.json)")
    p.add_argument("--geometry", action="store_true",
                   help="ignore measured overlap and use the geometry model")

    pt = sub.add_parser("pattern", help="show a ruler pattern to measure the overlap")
    add_side(pt)
    pt.add_argument("--save", help="write the pattern to this file instead of showing it")

    t = sub.add_parser("tune", help="live sliders for overlap and gamma")
    add_side(t)
    t.add_argument("--image", default=ORIGINAL)

    s = sub.add_parser("show", help="show one side full screen")
    add_side(s)
    s.add_argument("--what", choices=["original", "blended", "pattern"], default="blended",
                   help="original = without blending (shows the bright band), blended = final")
    s.add_argument("--image", help="show this image file instead")
    return parser


def main(argv=None):
    """!
    @brief Parse the command line and run the command.

    @param[in] argv Command-line arguments; None uses sys.argv.
    @return Exit code of the command.
    """
    a = build_parser().parse_args(argv)
    app = BlendingApp(a.config, a.out)
    if a.command == "prepare":
        return app.prepare(a.image, a.overlap_px, a.geometry)
    if a.command == "pattern":
        return app.pattern(a.side, a.offset_x, a.save)
    if a.command == "tune":
        return app.tune(a.side, a.image, a.offset_x)
    if a.command == "show":
        return app.show(a.side, a.offset_x, a.what, a.image)


if __name__ == "__main__":
    sys.exit(main())
