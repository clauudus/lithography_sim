# -*- coding: utf-8 -*-
"""
Import patterns designed in a CAD tool (DXF files).

Right now only CIRCLE entities are supported. Other entities (LINE,
LWPOLYLINE, ...) are skipped, and ``dxf_to_wafer`` reports how many were
ignored so nothing silently disappears.

DXF x maps to the wafer column and DXF y to the wafer row, so a drawing looks
the same when the wafer is plotted with ``origin="lower"``.
"""

import warnings
from collections import Counter

import numpy as np

from .patterns import DEFAULT_WAFER_SIZE, create_wafer


def dxf_to_wafer(dxf_file, wafer_size=DEFAULT_WAFER_SIZE, extent=100.0):
    """
    Convert a DXF drawing into a wafer grid.

    Parameters
    ----------
    dxf_file : str or Path
        Path to the .dxf file.
    wafer_size : int
        Wafer width/height in pixels.
    extent : float
        Size of the drawing area in DXF units. The square from (0, 0) to
        (extent, extent) is mapped onto the whole wafer.
    """
    try:
        import ezdxf
    except ImportError as exc:
        raise ImportError(
            "Reading DXF files needs the 'ezdxf' package: pip install ezdxf"
        ) from exc

    if extent <= 0:
        raise ValueError(f"extent must be greater than 0, got {extent!r}.")

    wafer = create_wafer(wafer_size)
    rows, cols = np.ogrid[:wafer_size, :wafer_size]
    scale = wafer_size / extent

    doc = ezdxf.readfile(str(dxf_file))
    skipped = Counter()

    for entity in doc.modelspace():
        kind = entity.dxftype()
        if kind == "CIRCLE":
            cx, cy, _ = entity.dxf.center
            radius = entity.dxf.radius * scale
            wafer[np.hypot(rows - cy * scale, cols - cx * scale) <= radius] = 1
        else:
            skipped[kind] += 1

    if skipped:
        summary = ", ".join(f"{n} x {kind}" for kind, n in sorted(skipped.items()))
        warnings.warn(f"Unsupported DXF entities ignored: {summary}.", stacklevel=2)

    return wafer
