"""Unit tests for the pure safety logic (no ROS or simulation needed)."""

import math

from tb3_safety_filter.safety_logic import closest_front_distance, limit_linear_velocity

ONE_DEG = math.radians(1.0)
FRONT = math.radians(20.0)


def make_scan(default: float = 3.0) -> list:
    """Return a 360-beam scan (1 beam per degree) with the same range everywhere."""
    return [default] * 360


def test_closest_front_distance_sees_obstacle_straight_ahead():
    ranges = make_scan()
    ranges[0] = 0.3
    assert closest_front_distance(ranges, ONE_DEG, FRONT) == 0.3


def test_closest_front_distance_sees_obstacle_slightly_right():
    ranges = make_scan()
    ranges[-5] = 0.5  # 5 degrees to the right of the front
    assert closest_front_distance(ranges, ONE_DEG, FRONT) == 0.5


def test_closest_front_distance_ignores_obstacle_behind():
    ranges = make_scan()
    ranges[180] = 0.1  # directly behind the robot
    assert closest_front_distance(ranges, ONE_DEG, FRONT) == 3.0


def test_closest_front_distance_ignores_invalid_readings():
    ranges = make_scan(math.inf)
    ranges[0] = 0.0
    ranges[1] = math.nan
    assert closest_front_distance(ranges, ONE_DEG, FRONT) == math.inf


def test_limit_blocks_forward_motion_near_obstacle():
    assert limit_linear_velocity(0.2, closest=0.3, stop_distance=0.4) == 0.0


def test_limit_passes_forward_motion_when_free():
    assert limit_linear_velocity(0.2, closest=1.0, stop_distance=0.4) == 0.2


def test_limit_allows_reversing_near_obstacle():
    assert limit_linear_velocity(-0.1, closest=0.3, stop_distance=0.4) == -0.1
