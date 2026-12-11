"""Pure safety-filter logic, free of any ROS imports so it can be unit tested."""

import math
from typing import Sequence


def closest_front_distance(
        ranges: Sequence[float], angle_increment: float, front_angle: float) -> float:
    """
    Return the closest valid laser range within +-front_angle around the front.

    Index 0 of a TurtleBot3 scan points straight ahead, so the front sector
    consists of the last n and the first n beams.

    :param ranges: Laser ranges in meters, as in sensor_msgs/LaserScan.
    :param angle_increment: Angle between two beams in radians.
    :param front_angle: Half width of the front sector in radians.
    :return: Closest valid distance in meters, or inf if nothing is in range.
    """
    # At least one beam on each side, otherwise ranges[-0:] would return all beams.
    n = max(1, int(front_angle / angle_increment))
    front = list(ranges[-n:]) + list(ranges[:n])

    # Drop invalid readings: 0 = no echo, inf/nan = nothing in range.
    valid = [r for r in front if r > 0.0 and math.isfinite(r)]
    return min(valid) if valid else math.inf


def limit_linear_velocity(linear_x: float, closest: float, stop_distance: float) -> float:
    """
    Block forward motion if an obstacle in front is closer than stop_distance.

    Reversing and turning stay allowed, so the robot can always move away
    from the obstacle.

    :param linear_x: Requested forward velocity in m/s.
    :param closest: Closest obstacle distance in front in meters.
    :param stop_distance: Distance below which forward motion is blocked.
    :return: The allowed forward velocity in m/s.
    """
    if linear_x > 0.0 and closest < stop_distance:
        return 0.0
    return linear_x
