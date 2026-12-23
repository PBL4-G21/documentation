#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ˅
"""!
@file image_output.py
@brief Full-screen window for a still picture.
"""
from pbl4_g2.projector_output import ProjectorOutput


# ˄


class ImageOutput(ProjectorOutput):
    # ˅
    """!
    @brief Shows one still picture full-screen until a key is pressed.
    """
    
    # ˄

    def __init__(self, side, image, offset_x):
        """!
        @brief Build the output.

        @param[in] side     "left" or "right".
        @param[in] image    Picture to show (H x W x 3, uint8).
        @param[in] offset_x Desktop X of the projector display [px]; negative if left of the main one.
        """

        ## Picture to show.
        self.image = None

        # ˅
        super().__init__(side, offset_x, 0)
        self.image = image
        # ˄

    def run(self):
        # ˅
        """!
        @brief Show the picture and wait for a key.

        @return Code of the key that closed the window.
        """
        self.open_window()
        self.show_frame(self.image)
        key = self.wait_key(0)
        self.close_window()
        return key
        # ˄

    # ˅
    
    # ˄


# ˅

# ˄
