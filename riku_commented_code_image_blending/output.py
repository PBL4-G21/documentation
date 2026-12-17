"""!
@file output.py
@brief Full-screen windows that show pictures on a projector.
"""
import cv2
import numpy as np

from mask_generator import MaskGenerator

class ProjectorOutput:
    """!
    @brief Parent class: one full-screen OpenCV window on one projector.

    Each child class decides what is shown by implementing run().
    """
    def __init__(self, side, offset_x=0, offset_y=0):
        """!
        @brief Store the window settings; the window is opened later.

        @param[in] side     "left" or "right".
        @param[in] offset_x X of the projector display on the desktop [px]
                            (the laptop screen width for an extended display).
        @param[in] offset_y Y of the projector display on the desktop [px].
        @exception ValueError If side is not "left" or "right".
        """
        if side not in ("left", "right"):
            raise ValueError("side must be 'left' or 'right'")
        ## "left" or "right".
        self.side = side
        ## X of the window on the desktop [px].
        self.offset_x = int(offset_x)
        ## Y of the window on the desktop [px].
        self.offset_y = int(offset_y)
        ## Window title, e.g. "ImageOutput-left".
        self.window_name = f"{type(self).__name__}-{side}"

    def open_window(self):
        """!
        @brief Open the window on the projector and make it full-screen.
        """
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.moveWindow(self.window_name, self.offset_x, self.offset_y)
        cv2.setWindowProperty(self.window_name, cv2.WND_PROP_FULLSCREEN,
                              cv2.WINDOW_FULLSCREEN)

    def show_frame(self, image):
        """!
        @brief Show one picture in the window.

        @param[in] image Picture (H x W x 3, uint8).
        """
        cv2.imshow(self.window_name, image)

    def wait_key(self, ms=0):
        """!
        @brief Wait for a key.

        @param[in] ms Time to wait [ms]; 0 waits until a key is pressed.
        @return Key code 0..255; 255 if no key was pressed.
        """
        return cv2.waitKey(ms) & 0xFF

    def close_window(self):
        """!
        @brief Close the window.
        """
        cv2.destroyWindow(self.window_name)

    def run(self):
        """!
        @brief Show the output. Each child class implements this.

        @exception NotImplementedError Always, in this parent class.
        """
        raise NotImplementedError("child classes implement run()")


class ImageOutput(ProjectorOutput):
    """!
    @brief Shows one still picture full-screen until a key is pressed.
    """

    def __init__(self, side, image, offset_x=0):
        """!
        @brief Build the output.

        @param[in] side     "left" or "right".
        @param[in] image    Picture to show (H x W x 3, uint8).
        @param[in] offset_x X of the projector display on the desktop [px].
        """
        super().__init__(side, offset_x)
        ## Picture to show.
        self.image = image

    def run(self):
        """!
        @brief Show the picture and wait for a key.

        @return Code of the key that closed the window.
        """
        self.open_window()
        self.show_frame(self.image)
        key = self.wait_key(0)
        self.close_window()
        return key

class PatternOutput(ProjectorOutput):
    """!
    @brief Shows a ruler pattern used to measure the overlap.

    Left is red, right is blue. Both rulers count pixels from the inner edge (the edge
    facing the other projector).
    """

    ## Tells pytest not to collect this class as a test.
    __test__ = False

    def __init__(self, side, width, height, offset_x=0):
        """!
        @brief Build the pattern output.

        @param[in] side     "left" or "right".
        @param[in] width    Projector image width [px].
        @param[in] height   Projector image height [px].
        @param[in] offset_x X of the projector display on the desktop [px].
        """
        super().__init__(side, offset_x)
        ## Pattern width [px].
        self.width = int(width)
        ## Pattern height [px].
        self.height = int(height)

    def make(self):
        """!
        @brief Draw the ruler pattern.

        A tick every 10 px, longer ticks every 50 px and 100 px, a number every 100 px.

        @return Pattern picture (height x width x 3, uint8).
        """
        img = np.zeros((self.height, self.width, 3), np.uint8)
        colour = (0, 0, 255) if self.side == "left" else (255, 128, 0)
        mid = self.height // 2
        for d in range(0, self.width, 10):
            x = self.width - 1 - d if self.side == "left" else d
            length = 60 if d % 100 == 0 else 35 if d % 50 == 0 else 15
            cv2.line(img, (x, mid - length), (x, mid + length), colour, 1)
            if d % 100 == 0 and 0 < d < self.width - 40:
                text = str(d)
                (tw, _), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
                cv2.putText(img, text, (x - tw // 2, mid + 100), cv2.FONT_HERSHEY_SIMPLEX,
                            0.8, colour, 2, cv2.LINE_AA)
        cv2.rectangle(img, (0, 0), (self.width - 1, self.height - 1), (255, 255, 255), 2)
        cv2.putText(img, self.side.upper(), (40, 80), cv2.FONT_HERSHEY_SIMPLEX, 2.0,
                    (255, 255, 255), 3, cv2.LINE_AA)
        cv2.putText(img, "numbers = px from the inner edge", (40, self.height - 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (200, 200, 200), 2, cv2.LINE_AA)
        return img

    def run(self):
        """!
        @brief Show the pattern and wait for a key.

        @return Code of the key that closed the window.
        """
        self.open_window()
        self.show_frame(self.make())
        key = self.wait_key(0)
        self.close_window()
        return key


class TunerOutput(ProjectorOutput):
    """!
    @brief Live tuner on the projector: change the overlap and gamma with keys.
    """
    def __init__(self, side, part, overlap_px, gamma, offset_x=0):
        """!
        @brief Build the tuner.

        @param[in] side       "left" or "right".
        @param[in] part       This side's part of the source picture, not blended.
        @param[in] overlap_px Starting overlap [px].
        @param[in] gamma      Starting projector display gamma.
        @param[in] offset_x   X of the projector display on the desktop [px].
        """
        super().__init__(side, offset_x)
        ## This side's part of the source picture.
        self.part = part
        ## Current overlap [px].
        self.overlap_px = int(overlap_px)
        ## Current projector display gamma.
        self.gamma = float(gamma)

    def frame(self):
        """!
        @brief Blended picture for the current overlap and gamma.

        @return Picture (uint8).
        """
        h, w = self.part.shape[:2]
        ov = min(max(self.overlap_px, 1), w - 1)
        mask = MaskGenerator.from_overlap_pixels(w, h, ov, self.gamma)[self.side]
        out = self.part.astype(np.float32) * mask[..., None]
        return np.clip(out + 0.5, 0, 255).astype(np.uint8)

    def run(self):
        """!
        @brief Run the tuner until S or Esc.

        Keys: a/d overlap -1/+1 px, A/D -10/+10 px, g/h gamma -0.1/+0.1 (0.1 .. 4.0),
        t shows the values on the picture, S saves, Esc cancels. The values are also printed.

        @return (overlap_px, gamma) after S; None after Esc.
        """
        self.open_window()
        w = self.part.shape[1]
        steps = {ord("a"): (-1, 0.0),  ord("d"): (1, 0.0),
                 ord("A"): (-10, 0.0), ord("D"): (10, 0.0),
                 ord("g"): (0, -0.1),  ord("h"): (0, 0.1)}
        show_values = False
        result = None
        print("a/d overlap -1/+1, A/D -10/+10, g/h gamma -0.1/+0.1, "
              "t values on image, S save, Esc cancel")
        print(f"overlap px = {self.overlap_px}, gamma = {self.gamma:.1f}")

        while True:
            image = self.frame()
            if show_values:
                text = f"overlap {self.overlap_px}  gamma {self.gamma:.1f}"
                cv2.putText(image, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                            1.0, (0, 255, 255), 2, cv2.LINE_AA)
            self.show_frame(image)

            key = self.wait_key(30)
            if key in steps:
                d_overlap, d_gamma = steps[key]
                self.overlap_px = min(max(self.overlap_px + d_overlap, 1), w - 1)
                self.gamma = round(min(max(self.gamma + d_gamma, 0.1), 4.0), 1)
                print(f"overlap px = {self.overlap_px}, gamma = {self.gamma:.1f}")
            elif key == ord("t"):
                show_values = not show_values
            elif key in (ord("s"), ord("S")):
                result = (self.overlap_px, self.gamma)
                break
            elif key == 27:
                break

        self.close_window()
        cv2.waitKey(1)                 # lets macOS actually close the window
        return result
