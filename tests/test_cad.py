import numpy as np
import pytest

ezdxf = pytest.importorskip("ezdxf")

from litho_sim.cad import dxf_to_wafer  # noqa: E402


def _write_dxf(path, circles=(), lines=()):
    doc = ezdxf.new()
    msp = doc.modelspace()
    for (x, y), r in circles:
        msp.add_circle((x, y), r)
    for start, end in lines:
        msp.add_line(start, end)
    doc.saveas(path)
    return path


def test_circle_lands_where_the_drawing_says(tmp_path):
    # x = 70 (column), y = 20 (row): must NOT be transposed
    path = _write_dxf(tmp_path / "c.dxf", circles=[((70, 20), 5)])
    wafer = dxf_to_wafer(path, wafer_size=100)
    rows, cols = np.nonzero(wafer)
    assert cols.mean() == pytest.approx(70, abs=0.5)
    assert rows.mean() == pytest.approx(20, abs=0.5)


def test_drawing_is_scaled_to_the_wafer_size(tmp_path):
    path = _write_dxf(tmp_path / "c.dxf", circles=[((50, 50), 20)])
    small = dxf_to_wafer(path, wafer_size=50)
    big = dxf_to_wafer(path, wafer_size=200)
    assert small.shape == (50, 50)
    assert big.shape == (200, 200)
    # same drawing -> same fraction of the wafer is printed
    assert small.mean() == pytest.approx(big.mean(), rel=0.1)


def test_extent_changes_the_scale(tmp_path):
    path = _write_dxf(tmp_path / "c.dxf", circles=[((5, 5), 2)])
    wafer = dxf_to_wafer(path, wafer_size=100, extent=10)
    rows, cols = np.nonzero(wafer)
    assert cols.mean() == pytest.approx(50, abs=1)
    assert rows.mean() == pytest.approx(50, abs=1)


def test_unsupported_entities_are_reported_not_silently_dropped(tmp_path):
    path = _write_dxf(tmp_path / "l.dxf", circles=[((50, 50), 10)],
                      lines=[((0, 0), (10, 10))])
    with pytest.warns(UserWarning, match="1 x LINE"):
        wafer = dxf_to_wafer(path)
    assert wafer.sum() > 0


def test_invalid_extent(tmp_path):
    path = _write_dxf(tmp_path / "c.dxf", circles=[((50, 50), 10)])
    with pytest.raises(ValueError):
        dxf_to_wafer(path, extent=0)
