# -*- coding: utf-8 -*-
"""
Geometric patterns on a simulated wafer.

Conventions
-----------
* A wafer is a 2D numpy array of shape (size, size), indexed as
  ``wafer[row, col]``. ``0`` means "nothing printed", ``1`` means "printed".
* ``row`` plays the role of the y axis and ``col`` the role of the x axis.
  When plotting, use ``origin="lower"`` so the picture matches a normal
  (CAD-like) coordinate system, with y growing upwards.
* ``center`` is always ``(row, col)``. If it is not given, the middle of the
  wafer is used.
* Every shape must fit completely inside the wafer, otherwise a
  ``ValueError`` explaining the problem is raised.
"""

import numpy as np

DEFAULT_WAFER_SIZE = 100


def create_wafer(size=DEFAULT_WAFER_SIZE):
    """Return an empty (all zeros) wafer of ``size`` x ``size`` pixels."""
    if int(size) != size or size < 1:
        raise ValueError(f"Wafer size must be a positive integer, got {size!r}.")
    return np.zeros((int(size), int(size)))


def _resolve_center(size, center):
    if center is None:
        return size // 2, size // 2
    return center


def _check_positive(name, value):
    if value <= 0:
        raise ValueError(f"{name} must be greater than 0, got {value!r}.")


def _check_fits(shape_name, size, row_min, row_max, col_min, col_max):
    """Raise ValueError if the bounding box (inclusive) leaves the wafer."""
    if row_min < 0 or col_min < 0 or row_max > size - 1 or col_max > size - 1:
        raise ValueError(
            f"The {shape_name} does not fit in a {size}x{size} wafer: it would "
            f"cover rows {row_min}..{row_max} and columns {col_min}..{col_max}."
        )


def circle_mask(size, radius, center=None):
    """Boolean mask of a filled circle."""
    _check_positive("radius", radius)
    cr, cc = _resolve_center(size, center)
    _check_fits("circle", size, cr - radius, cr + radius, cc - radius, cc + radius)
    rows, cols = np.ogrid[:size, :size]
    return np.hypot(rows - cr, cols - cc) <= radius


def square_mask(size, side_length, center=None):
    """Boolean mask of a filled square covering exactly ``side_length`` pixels per side."""
    _check_positive("side_length", side_length)
    side = int(side_length)
    cr, cc = _resolve_center(size, center)
    r0, c0 = cr - side // 2, cc - side // 2
    _check_fits("square", size, r0, r0 + side - 1, c0, c0 + side - 1)
    mask = np.zeros((size, size), dtype=bool)
    mask[r0:r0 + side, c0:c0 + side] = True
    return mask


def triangle_mask(size, height, center=None):
    """
    Boolean mask of a filled isosceles triangle.

    The base is at the bottom (lowest row numbers, when plotted with
    ``origin="lower"``), the apex points up, and the base width equals
    ``height``. ``center`` is the center of the triangle's bounding box.
    """
    _check_positive("height", height)
    h = int(height)
    cr, cc = _resolve_center(size, center)
    r0 = cr - h // 2
    r1 = r0 + h  # exclusive
    half = (h - 1) // 2  # widest half-width in pixels
    _check_fits("triangle", size, r0, r1 - 1, cc - half, cc + half)
    rows, cols = np.ogrid[:size, :size]
    in_rows = (rows >= r0) & (rows < r1)
    half_width = (r1 - rows - 0.5) / 2  # shrinks from base (r0) to apex (r1 - 1)
    return in_rows & (np.abs(cols - cc) <= half_width)


# Name -> (function, name of its size parameter)
PATTERNS = {
    "circle": (circle_mask, "radius"),
    "square": (square_mask, "side_length"),
    "triangle": (triangle_mask, "height"),
}


def make_pattern(pattern, size_param, wafer_size=DEFAULT_WAFER_SIZE, center=None):
    """
    Create a wafer with one pattern printed on it.

    Parameters
    ----------
    pattern : str
        One of ``"circle"``, ``"square"``, ``"triangle"`` (case-insensitive).
    size_param : float
        Radius (circle), side length (square) or height (triangle), in pixels.
    wafer_size : int
        Wafer width/height in pixels.
    center : (row, col), optional
        Center of the shape. Defaults to the middle of the wafer.
    """
    name = str(pattern).strip().lower()
    if name not in PATTERNS:
        raise ValueError(
            f"Unknown pattern {pattern!r}. Choose one of: {', '.join(PATTERNS)}."
        )
    wafer = create_wafer(wafer_size)
    func, _ = PATTERNS[name]
    wafer[func(wafer.shape[0], size_param, center)] = 1
    return wafer
