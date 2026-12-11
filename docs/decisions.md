# Architecture decision log

Each entry: date, decision, alternatives considered, reason.

## 2026-12-11: Safety filter as a Python prototype first, C++ port later

- **Decision:** Implement the safety filter in a new `ament_python` package
  `tb3_safety_filter`. The core logic lives in a plain Python module
  (`safety_logic.py`) with pytest unit tests; the ROS node is a thin wrapper.
  A C++ port follows as a separate step.
- **Alternatives:** Write the filter directly as a C++ (`ament_cmake`) node with gtest.
- **Reason:** The logic is small, and learning ROS 2 concepts and C++ at the same
  time slows down both. The Python version defines the behaviour and the tests;
  the later C++ port can be compared against it (e.g. latency).

## 2026-12-11: Wire the filter with topic remapping, not twist_mux

- **Decision:** Velocity sources publish on `cmd_vel_raw` (via remapping, e.g.
  `--ros-args -r cmd_vel:=cmd_vel_raw`). The filter subscribes to `cmd_vel_raw`
  and is the only node publishing on `cmd_vel`.
- **Alternatives:** `twist_mux` in front of the robot.
- **Reason:** `twist_mux` selects between several sources by priority but does not
  filter commands. For a single filter, remapping is simpler, needs no extra
  dependency, and works without changing the source nodes.

## 2026-12-11: Separate bringup package for launch files

- **Decision:** Launch files live in their own package `tb3_bringup`, which starts
  the Gazebo world (by including the official `turtlebot3_gazebo` launch file)
  and the safety filter with its YAML parameters.
- **Alternatives:** Put the launch file into `tb3_safety_filter`.
- **Reason:** One package = one responsibility. The filter package stays reusable
  without depending on Gazebo, and the bringup package is the single place that
  wires the system together (common ROS 2 convention).
