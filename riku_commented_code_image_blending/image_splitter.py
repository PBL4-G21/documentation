"""!
@file image_splitter.py
@brief Cuts the source picture for each projector and simulates the screen.
"""
import cv2
import numpy as np

class ImageSplitter:
    """!
    @brief Cuts the source picture into one picture per projector.
    """
    def __init__(self, projectors):
        """!
        @brief Build the splitter and work out the screen rectangle.

        The rectangle is the full width covered by the projectors and the height that all
        of them light.

        @param[in] projectors List of Projector.
        """
        ## Projectors to cut pictures for.
        self.projectors = list(projectors)
        prints = [p.footprint() for p in self.projectors]
        ## Screen area the source picture is mapped to: (x0, x1, y0, y1) [m].
        self.screen_rect = (min(f[0] for f in prints), max(f[1] for f in prints),
                            max(f[2] for f in prints), min(f[3] for f in prints))

    def split(self, source):
        """!
        @brief Geometry mode: cut the source with forward ray tracing.

        The source is stretched over the screen rectangle; each projector pixel takes the
        colour of the screen point it lights.

        @param[in] source Source picture (H x W x 3, uint8).
        @return Dict projector name -> picture.
        """
        h_src, w_src = source.shape[:2]
        x0, x1, y0, y1 = self.screen_rect
        parts = {}
        for proj in self.projectors:
            pts = proj.screen_points()
            map_x = ((pts[..., 0] - x0) / (x1 - x0) * w_src - 0.5).astype(np.float32)
            map_y = ((pts[..., 1] - y0) / (y1 - y0) * h_src - 0.5).astype(np.float32)
            parts[proj.name] = cv2.remap(source, map_x, map_y, cv2.INTER_LINEAR,
                                         borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        return parts

    @staticmethod
    def split_by_overlap(source, width, height, overlap_px):
        """!
        @brief Measured mode: cut the source using an overlap in pixels.

        The source is resized to (2 * width - overlap_px) x height; left = first width
        columns, right = last width columns.

        @param[in] source     Source picture (H x W x 3, uint8).
        @param[in] width      Projector image width [px].
        @param[in] height     Projector image height [px].
        @param[in] overlap_px Overlap [px].
        @return {"left": picture, "right": picture}.
        """
        total = 2 * width - overlap_px
        wide = cv2.resize(source, (total, height), interpolation=cv2.INTER_AREA)
        return {"left": wide[:, :width].copy(), "right": wide[:, width - overlap_px:].copy()}


def apply_mask(image, mask):
    """!
    @brief Multiply a picture by a blending mask.

    @param[in] image Picture (H x W x 3, uint8).
    @param[in] mask  Mask (H x W, float) [0..1].
    @return New uint8 picture; the input is not changed.
    """
    out = image.astype(np.float32) * mask[..., None]
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)

class ScreenSimulator:
    """!
    @brief Simulates the screen when both projectors are on (for the preview).

    Pixel values are turned into light with the gamma, added, and turned back.
    """
    def __init__(self, projectors, gamma=1.0, pixels_per_m=800):
        """!
        @brief Build the simulator.

        @param[in] projectors   List of Projector.
        @param[in] gamma        Projector display gamma.
        @param[in] pixels_per_m Preview resolution [px/m].
        """
        ## Projectors on the simulated screen.
        self.projectors = list(projectors)
        ## Projector display gamma.
        self.gamma = float(gamma)
        ## Preview resolution [px/m].
        self.ppm = float(pixels_per_m)

    def render(self, outputs):
        """!
        @brief Geometry mode: render the screen with inverse ray tracing.

        @param[in] outputs Dict projector name -> picture sent to that projector.
        @return Simulated screen picture (uint8).
        """
        prints = [p.footprint() for p in self.projectors]
        x0, x1 = min(f[0] for f in prints), max(f[1] for f in prints)
        y0, y1 = min(f[2] for f in prints), max(f[3] for f in prints)
        w, h = int(round((x1 - x0) * self.ppm)), int(round((y1 - y0) * self.ppm))
        xs = x0 + (np.arange(w) + 0.5) / self.ppm
        ys = y0 + (np.arange(h) + 0.5) / self.ppm
        xx, yy = np.meshgrid(xs, ys)
        points = np.stack([xx, yy, np.zeros_like(xx)], axis=-1)

        light = np.zeros((h, w, 3), np.float32)
        for proj in self.projectors:
            u, v = proj.screen_to_pixel(points)
            img = (outputs[proj.name].astype(np.float32) / 255.0) ** self.gamma
            light += cv2.remap(img, (u - 0.5).astype(np.float32), (v - 0.5).astype(np.float32),
                               cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        shown = np.clip(light, 0, 1) ** (1.0 / self.gamma)
        return (shown * 255 + 0.5).astype(np.uint8)

    @staticmethod
    def render_measured(outputs, overlap_px, gamma):
        """!
        @brief Measured mode: put the two pictures side by side with an overlap.

        @param[in] outputs    {"left": picture, "right": picture}.
        @param[in] overlap_px Overlap [px].
        @param[in] gamma      Projector display gamma.
        @return Simulated screen picture (uint8), 2 * width - overlap_px wide [px].
        """
        left = (outputs["left"].astype(np.float32) / 255.0) ** gamma
        right = (outputs["right"].astype(np.float32) / 255.0) ** gamma
        h, w = left.shape[:2]
        screen = np.zeros((h, 2 * w - overlap_px, 3), np.float32)
        screen[:, :w] += left
        screen[:, w - overlap_px:] += right
        return (np.clip(screen, 0, 1) ** (1.0 / gamma) * 255 + 0.5).astype(np.uint8)
