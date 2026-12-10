# CLAUDE.md — Portfolio Project Rules

## Context
This is Kevin's personal ROS 2 portfolio project (M.Sc. Automotive Engineering, TUM; focus: AI, autonomous driving, robotics).
The repo is public and will be shown to recruiters and hiring managers in robotics / autonomous driving.
Two goals, in this order:
1. Kevin must understand and be able to defend every design decision and every line in an interview.
2. A reviewer must grasp what the project does and why it is good within 30 seconds of opening the repo.

## How we work together
- Kevin is new to ROS 2. Before writing code for a new concept (QoS, TF2, actions, lifecycle nodes, ros2_control, ...), explain it in 3–5 sentences and why we use it here. Then implement.
- Work in small, reviewable steps: one feature or fix per change. Do not generate large parts of the project in one go.
- After each step, summarize in max. 5 bullets: what changed, why, and how to verify it (exact command).
- Before any architecture decision (new package, new node, message type, library choice), propose 2 options with trade-offs and wait for Kevin's choice. Record the decision in `docs/decisions.md` (date, decision, alternatives, reason).
- Prefer simple, readable code over clever code. No feature Kevin did not ask for. If you think something is missing, suggest it instead of building it.
- If something is unclear, ask instead of guessing.

## Git
- No AI attribution: never add `Co-Authored-By`, "Generated with Claude Code" or similar lines to commits or PRs.
- Conventional Commits: `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `ci:`, `chore:`. Imperative, ≤ 72 chars subject, body explains *why* if non-obvious.
- One logical change per commit. Never commit build artifacts (`build/`, `install/`, `log/`), secrets, `.env`, rosbags > 50 MB, or `.claude/settings.local.json`.
- Work on feature branches, merge into `main` via PR. `main` must always build and pass tests.
- Never force-push to `main`, never rewrite published history.

## Tech stack
- ROS 2 Jazzy (Ubuntu 24.04), unless Kevin decides otherwise in `docs/decisions.md`.
- Python (`ament_python`) by default; C++ (`ament_cmake`) only where performance matters, and say why.
- Simulation: Gazebo (gz) + RViz2. Visualization config is committed (`.rviz`).
- Build: `colcon`. Dependencies declared completely in `package.xml` so `rosdep install` works from a clean checkout.

## Repository structure
```
.
├── README.md
├── LICENSE                      # MIT or Apache-2.0
├── .gitignore
├── .github/workflows/ci.yml     # build + test on every push/PR
├── docker/ (or .devcontainer/)  # reproducible environment
├── docs/
│   ├── architecture.md          # node/topic graph + explanation
│   ├── decisions.md             # architecture decision log
│   └── media/                   # GIFs, screenshots, diagrams
└── src/
    ├── <project>_bringup/       # launch files, configs, rviz
    ├── <project>_<feature>/     # one package per responsibility
    └── <project>_interfaces/    # custom msg/srv/action (only if needed)
```
- One package = one responsibility. Package and node names in `snake_case`, descriptive.
- Parameters live in YAML files under `config/`, never hard-coded magic numbers.
- Every node: logging via `self.get_logger()`, sensible QoS (explained in a comment), parameters declared with defaults.

## Code quality
- Python: type hints, docstrings for public classes/functions, `ruff` (or flake8) + `ament_lint` clean.
- C++: `ament_clang_format`, `ament_cpplint`.
- Tests: unit tests for core logic (pytest / gtest) that run without simulation; at least one `launch_testing` integration test for the main pipeline. `colcon test` must pass locally and in CI.
- Core algorithm logic stays separate from ROS plumbing (plain Python/C++ modules wrapped by thin nodes) so it is testable and readable.

## CI
GitHub Actions with `ros-tooling/setup-ros` + `ros-tooling/action-ros-ci`: build, lint, `colcon test`. Add the CI status badge to the README. Keep CI green; if it breaks, fixing it is the next task.

## README (most important file)
Order and content:
1. Title + one-sentence pitch (what problem, which robot/scenario).
2. Demo GIF or short video right at the top (RViz/Gazebo recording, < 10 MB).
3. Badges: CI, ROS 2 distro, license.
4. Features: 3–6 bullets, concrete and technical.
5. Architecture: diagram of nodes/topics/TF (Mermaid or image) + 2–3 sentences.
6. Quickstart: copy-paste commands from clean clone to running demo (Docker preferred). Must actually work — verify it.
7. Results / evaluation: numbers where possible (latency, accuracy, success rate, Hz) with how they were measured.
8. Design decisions & challenges: what was hard, what was tried, what worked (link `docs/decisions.md`).
9. Roadmap / limitations: honest list of what's missing.
10. Author: Kevin, link to LinkedIn / CV.
Write in clear English, no marketing fluff, no emojis spam. Keep the README in sync with the code after every feature.

## Definition of done (per feature)
- [ ] Builds from a clean workspace (`colcon build`), no warnings ignored silently
- [ ] Tests added/updated and passing
- [ ] Linters clean
- [ ] README / docs updated
- [ ] Kevin can explain it: give a 3-sentence "interview explanation" of the feature at the end
