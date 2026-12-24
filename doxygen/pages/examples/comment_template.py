#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ˅
"""!
@file example_class.py
@brief One line: what this module is for.

A few lines on how it works or why it is done this way. Plain sentences.

@todo JIRA-KEY: what is still missing (shows up on the To-do list page).
"""
import numpy as np
# ˄


class ExampleClass(object):
    # ˅
    """!
    @brief One line: what one object of this class is.

    Longer description if needed: what it owns, who creates it.

    @attention Anything a caller must not get wrong.
    """

    ## @var DEFAULT_WIDTH
    #  What this constant means, with its unit [px].

    # ˄

    DEFAULT_WIDTH = 1280

    def __init__(self, width, gamma):

        self.width = 0

        self.gamma = 1.0

        # ˅
        ## @fn __init__(self, width, gamma)
        #  @brief Build the object.
        #
        #  @param[in] width Width of the projector image [px].
        #  @param[in] gamma Projector display gamma.
        #  @exception ValueError If width is not positive.

        if width <= 0:
            raise ValueError("width must be > 0")
        ## @var width
        #  Width of the projector image [px].
        self.width = int(width)
        ## @var gamma
        #  Projector display gamma.
        self.gamma = float(gamma)
        # ˄

    def apply(self, image):
        # ˅
        """!
        @brief One line: what the method does.

        @param[in] image Picture (H x W x 3, uint8).
        @return New uint8 picture; the input is not changed.
        """
        return np.clip(image.astype(np.float32), 0, 255).astype(np.uint8)
        # ˄
