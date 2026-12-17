import numpy as np
import pytest

from litho_sim import (
    circle_mask,
    create_wafer,
    make_pattern,
    square_mask,
    triangle_mask,
)


# ---------- create_wafer ----------

def test_create_wafer_is_empty_and_square():
    wafer = create_wafer(40)
    assert wafer.shape == (40, 40)
    assert wafer.sum() == 0


@pytest.mark.parametrize("bad", [0, -5, 2.5])
def test_create_wafer_rejects_bad_sizes(bad):
    with pytest.raises(ValueError):
        create_wafer(bad)


# ---------- circle ----------

def test_circle_area_is_close_to_pi_r_squared():
    mask = circle_mask(100, radius=20)
    assert mask.sum() == pytest.approx(np.pi * 20 ** 2, rel=0.02)


def test_circle_is_centered_and_symmetric():
    mask = circle_mask(101, radius=15)
    assert mask[50, 50]
    assert np.array_equal(mask, mask[::-1, :])
    assert np.array_equal(mask, mask[:, ::-1])


def test_circle_custom_center():
    mask = circle_mask(100, radius=5, center=(20, 70))
    rows, cols = np.nonzero(mask)
    assert rows.mean() == pytest.approx(20, abs=0.1)
    assert cols.mean() == pytest.approx(70, abs=0.1)


# ---------- square ----------

@pytest.mark.parametrize("side", [1, 9, 10, 25])
def test_square_has_exact_side_length(side):
    mask = square_mask(100, side_length=side)
    assert mask.sum() == side ** 2
    rows, cols = np.nonzero(mask)
    assert rows.max() - rows.min() + 1 == side
    assert cols.max() - cols.min() + 1 == side


def test_square_can_fill_whole_wafer():
    assert square_mask(20, side_length=20, center=(10, 10)).all()


# ---------- triangle ----------

def test_triangle_is_narrow_at_apex_and_wide_at_base():
    mask = triangle_mask(100, height=20)
    widths = mask.sum(axis=1)
    rows = np.nonzero(widths)[0]
    base, apex = rows.min(), rows.max()  # base = lowest row, apex = highest row
    assert widths[apex] == 1
    assert widths[base] > widths[apex]
    # width never grows towards the apex
    assert np.all(np.diff(widths[rows]) <= 0)


def test_triangle_height_in_rows():
    mask = triangle_mask(100, height=20)
    assert np.count_nonzero(mask.any(axis=1)) == 20


def test_triangle_is_left_right_symmetric():
    mask = triangle_mask(101, height=21)
    assert np.array_equal(mask, mask[:, ::-1])


def test_triangle_area_is_about_half_base_times_height():
    mask = triangle_mask(100, height=40)
    assert mask.sum() == pytest.approx(0.5 * 40 * 40, rel=0.1)


# ---------- bounds checks ----------

@pytest.mark.parametrize("func, size", [
    (circle_mask, 60),     # radius 60 > half of a 100 wafer
    (square_mask, 101),
    (triangle_mask, 101),
])
def test_shape_larger_than_wafer_is_rejected(func, size):
    with pytest.raises(ValueError, match="does not fit"):
        func(100, size)


def test_shape_touching_the_edge_is_allowed_but_not_beyond():
    circle_mask(100, radius=10, center=(10, 50))  # touches row 0
    with pytest.raises(ValueError):
        circle_mask(100, radius=10, center=(9, 50))  # sticks out


@pytest.mark.parametrize("func", [circle_mask, square_mask, triangle_mask])
@pytest.mark.parametrize("bad", [0, -3])
def test_non_positive_sizes_are_rejected(func, bad):
    with pytest.raises(ValueError, match="greater than 0"):
        func(100, bad)


# ---------- make_pattern ----------

@pytest.mark.parametrize("name", ["circle", "square", "triangle"])
def test_make_pattern_returns_binary_wafer(name):
    wafer = make_pattern(name, 10)
    assert wafer.shape == (100, 100)
    assert set(np.unique(wafer)) == {0.0, 1.0}


def test_make_pattern_is_case_insensitive_and_respects_wafer_size():
    wafer = make_pattern("  Circle ", 5, wafer_size=30)
    assert wafer.shape == (30, 30)
    assert wafer.sum() > 0


def test_make_pattern_unknown_name():
    with pytest.raises(ValueError, match="Unknown pattern"):
        make_pattern("hexagon", 10)


def test_make_pattern_does_not_share_state_between_calls():
    first = make_pattern("square", 10)
    second = make_pattern("circle", 5)
    assert first.sum() == 100
    assert second.sum() != 100
