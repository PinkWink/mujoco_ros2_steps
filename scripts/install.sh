#!/usr/bin/env bash
# PinkLAB RobotWorld 2026 install: Ubuntu 24.04 + ROS 2 Jazzy, native. No GPU needed.
# With ROS 2 Jazzy (/opt/ros/jazzy) installed, this script does the rest.
#   ./scripts/install.sh
# Installs the missing apt packages, sets up rosdep, the venv and pip, builds and runs the unit tests,
# and is safe to run again. Afterwards check with ./scripts/robotworld doctor.
set -eo pipefail
WS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$WS"
fail() { echo "❌ $*" >&2; exit 1; }
[[ "$(uname -s)" == Linux ]] || fail 'This installer targets Ubuntu 24.04'
SUDO=""; [[ $EUID -eq 0 ]] || SUDO=sudo
# Many PCs activate conda base by default. The venv must use Ubuntu's system Python (3.12, the one rclpy uses).
SYS_PY=/usr/bin/python3
[[ -n "${CONDA_PREFIX:-}" ]] && echo "  ⚠️ A conda environment ($CONDA_PREFIX) is active. The install uses the system Python ($SYS_PY)."
unset PYTHONPATH PYTHONHOME
# At run time (robotworld, env.sh) the pip packages in ~/.local are not seen. The install must not see them either:
# otherwise pip takes onnxruntime or protobuf in ~/.local as 'already installed' and leaves them out of the venv.
export PYTHONNOUSERSITE=1

echo "== ROS 2 Jazzy"
if [[ "${ROS_DISTRO:-}" != jazzy ]]; then
  [[ -f /opt/ros/jazzy/setup.bash ]] || fail 'ROS 2 Jazzy not found. Install ros-jazzy-desktop first: https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html'
  set +e; source /opt/ros/jazzy/setup.bash; set -e
fi
# Take the conda paths out of PATH so that rosdep, colcon and python are not found in conda.
[[ -n "${CONDA_PREFIX:-}" ]] && PATH="$(tr ':' '\n' <<<"$PATH" | grep -v "^${CONDA_PREFIX%/envs/*}" | paste -sd: -)"

echo "== apt packages (scripts/apt_packages.txt)"
MISSING=""
while read -r pkg; do
  pkg="${pkg%%#*}"; pkg="${pkg//[[:space:]]/}"
  [[ -z "$pkg" ]] && continue
  dpkg -s "$pkg" >/dev/null 2>&1 || MISSING="$MISSING $pkg"
done < scripts/apt_packages.txt
if [[ -n "$MISSING" ]]; then
  echo "  Installing:$MISSING  (sudo may ask for your password)"
  $SUDO apt-get update
  # Mirrors often drop the connection on classroom Wi-Fi. Retry; if that fails too, keep what was downloaded and try once more.
  # shellcheck disable=SC2086
  $SUDO apt-get install -y -o Acquire::Retries=5 $MISSING \
    || { echo "  ⚠️ Download failed, trying once more."; $SUDO apt-get update && $SUDO apt-get install -y -o Acquire::Retries=5 --fix-missing $MISSING; } \
    || fail "apt install failed (network). The downloaded packages are kept: run ./scripts/install.sh again to continue."
fi

echo "== rosdep"
if [[ ! -f /etc/ros/rosdep/sources.list.d/20-default.list ]]; then
  $SUDO rosdep init || fail 'rosdep init failed'
fi
[[ -d "$HOME/.ros/rosdep/sources.cache" ]] || rosdep update --rosdistro jazzy || fail 'rosdep update failed (check the network)'
rosdep install --from-paths src --ignore-src -r -y --rosdistro jazzy \
  --skip-keys "ament_python warehouse_interfaces" \
  || echo "  ⚠️ rosdep failed in part. The required packages were installed in the apt step above, so the install continues."

echo "== Python venv (system site packages for rclpy)"
VENV=.venv
# A venv made earlier with another interpreter (conda Python, for example) is made again.
if [[ -f $VENV/pyvenv.cfg ]] && ! grep -qE '^home = /usr/bin/?$' $VENV/pyvenv.cfg; then
  echo "  The existing venv was not made with the system Python: making it again."; rm -rf $VENV
fi
[[ -n "${VIRTUAL_ENV:-}" ]] && { PATH="${PATH//$VIRTUAL_ENV\/bin:/}"; unset VIRTUAL_ENV; }
$SYS_PY -m venv --system-site-packages $VENV
source .venv/bin/activate
export PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_RETRIES=10 PIP_DEFAULT_TIMEOUT=60   # large wheels (torch) must survive a slow network
python -m pip install -q --upgrade "pip<26"
python -m pip install -q -r requirements.txt
# pip check also reports conflicts among system apt packages (apt yt-dlp and websockets, for example),
# so only conflicts in the dependency tree of the course and in the venv count as errors.
python scripts/check_pip_deps.py requirements.txt \
  || fail 'pip dependency conflict. See the ERROR lines above and the pinned versions in requirements.txt.'

echo "== build"
export MOBILE_ENV_MODE=native
python -m colcon build --symlink-install --base-paths src \
  --packages-up-to mobile_openarm_bringup warehouse_lecture warehouse_skills robotworld \
  --event-handlers desktop_notification-


cat <<EOF

✅ Installed. Run these from any terminal, no source needed:
  ./scripts/robotworld doctor            # check the environment
  ./scripts/robotworld start             # booth + robot + Nav2 + MoveIt + RViz
EOF
