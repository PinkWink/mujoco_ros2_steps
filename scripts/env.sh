# Environment to source. Gives the current shell the same environment as the wrapper (scripts/robotworld).
#   source scripts/env.sh      (turns on ROS 2 Jazzy and the venv if they are off)
# After that ros2 launch / ros2 run / ros2 topic ... can be run directly.
_WS="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)"
if [[ "${ROS_DISTRO:-}" != jazzy ]]; then
  if [[ -n "${ZSH_VERSION:-}" && -f /opt/ros/jazzy/setup.zsh ]]; then source /opt/ros/jazzy/setup.zsh
  elif [[ -f /opt/ros/jazzy/setup.bash ]]; then source /opt/ros/jazzy/setup.bash
  else echo "ROS 2 Jazzy (/opt/ros/jazzy) not found." >&2; return 1 2>/dev/null || exit 1; fi
fi
[[ "${VIRTUAL_ENV:-}" == "$_WS/.venv" ]] || source "$_WS/.venv/bin/activate"
if [[ -f "$_WS/install/local_setup.bash" ]]; then
  if [[ -n "${ZSH_VERSION:-}" ]]; then source "$_WS/install/local_setup.zsh"; else source "$_WS/install/local_setup.bash"; fi
fi
export ROS_DOMAIN_ID="${ROBOTWORLD_ROS_DOMAIN_ID:-44}" ROS_LOCALHOST_ONLY=1 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_STATIC_PEERS=''
if [[ -d /opt/ros/jazzy/share/rmw_cyclonedds_cpp ]]; then
  export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
  export CYCLONEDDS_URI="$(cat "$_WS/src/mobile_openarm_bringup/config/cyclonedds.xml")"
fi
export ROS_HOME="$_WS/.ros/robotworld" ROS_LOG_DIR="$_WS/.ros/robotworld/log"
export MOBILE_OPENARM_MODEL_DIR="$_WS/artifacts/mobile_generated" PYTHONNOUSERSITE=1
mkdir -p "$ROS_LOG_DIR" "$MOBILE_OPENARM_MODEL_DIR"
# warehouse.launch.py starts the simulator with the python of the active venv, so plain ros2 launch works.
# ros2launch runs the launch process itself with the venv python too (for other launch files).
ros2launch() { python "$(command -v ros2)" launch "$@"; }
echo "robotworld env: domain $ROS_DOMAIN_ID, rmw ${RMW_IMPLEMENTATION:-default}, venv $(python -c 'import sys;print(sys.prefix)')"
