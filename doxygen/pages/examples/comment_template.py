"""!
@file comment_template.py
@brief One line: what this module is for.

A few lines on how it works or why it is done this way. Plain sentences.
Formulas and small ASCII drawings are fine; they are shown as written.

@todo JIRA-KEY: what is still missing (shows up on the To-do list page).
"""
import numpy as np

## What this constant means, with its unit [px].
DEFAULT_WIDTH = 1280


class ExampleClass:
    """!
    @brief One line: what one object of this class is.

    Longer description if needed: what it owns, who creates it.

    @attention Anything a caller must not get wrong.
    """

    def __init__(self, width, gamma=2.2):
        """!
        @brief Build the object.

        @param[in] width Width of one projector frame [px].
        @param[in] gamma Projector display gamma (about 2.2).
        @exception ValueError If width is not positive.
        """
        if width <= 0:
            raise ValueError("width must be > 0")
        ## Width of one projector frame [px].
        self.width = width
        ## Projector display gamma.
        self.gamma = gamma

    def apply(self, frame):
        """!
        @brief One line: what the method does.

        @param[in] frame Picture (H x W x 3, uint8).
        @return New uint8 picture; the input is not changed.
        @see stitcher::blend_mask::BlendMask::apply for a real example.
        """
        return np.clip(frame.astype(np.float32), 0, 255).astype(np.uint8)
