#!/usr/bin/env python3
"""PinkLAB RobotWorld 2026 environment check. The result is also saved to artifacts/doctor_report.txt.

    ./scripts/robotworld doctor           # the standard check (about 10 s)

✅ passed  ⚠️ warning (the course works, but have a look)  ❌ failed (fix before the course)
Exit code: 1 if there is any ❌.
"""
import argparse
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
OK, WARN, FAIL = "✅", "⚠️ ", "❌"
results = []  # (status, name, detail)


def add(status, name, detail=""):
    results.append((status, name, detail))
    print(f"{status} {name:<26} {detail}", flush=True)


def section(title):
    print(f"\n== {title}", flush=True)


def check_system():
    section("PC / OS")
    osr = {}
    if Path("/etc/os-release").exists():
        for line in Path("/etc/os-release").read_text().splitlines():
            k, _, v = line.partition("=")
            osr[k] = v.strip('"')
    name = osr.get("PRETTY_NAME", platform.platform())
    add(OK if osr.get("VERSION_ID") == "24.04" else FAIL, "Ubuntu 24.04", name)
    add(OK if platform.machine() == "x86_64" else WARN, "CPU architecture", platform.machine())
    cores = os.cpu_count() or 0
    add(OK if cores >= 4 else WARN, "CPU cores (4+)", f"{cores}")
    try:
        kb = int(next(l for l in open("/proc/meminfo") if l.startswith("MemTotal")).split()[1])
        gb = kb / 1024 / 1024
        add(OK if gb >= 15 else WARN, "RAM (16GB+)", f"{gb:.1f} GB")
    except Exception as e:  # noqa: BLE001
        add(WARN, "RAM (16GB+)", f"could not check: {e}")
    free = shutil.disk_usage(WS).free / 1e9
    add(OK if free >= 10 else WARN, "Free disk (10GB+)", f"{free:.0f} GB")
    try:
        flags = open("/proc/cpuinfo").read()
        add(OK if " avx2" in flags else WARN, "AVX2", "yes" if " avx2" in flags else "no")
    except OSError:
        pass
    disp = os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")
    add(OK if disp else WARN, "Display", disp or "none (in a remote/SSH shell the viewer and RViz windows do not open)")


def check_ros():
    section("ROS 2")
    distro = os.environ.get("ROS_DISTRO")
    add(OK if distro == "jazzy" else FAIL, "ROS_DISTRO=jazzy", distro or "none")
    pkgs = []
    for line in (WS / "scripts/apt_packages.txt").read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            pkgs.append(line)
    missing = [p for p in pkgs if subprocess.run(["dpkg", "-s", p], capture_output=True).returncode != 0]
    add(OK if not missing else FAIL, f"{len(pkgs)} apt packages",
        "all installed" if not missing else "missing: " + " ".join(missing) + "  → ./scripts/install.sh")
    rmw = os.environ.get("RMW_IMPLEMENTATION", "default (FastDDS)")
    add(OK if rmw == "rmw_cyclonedds_cpp" else WARN, "RMW", rmw)
    add(OK if os.environ.get("ROS_DOMAIN_ID") == "44" else WARN, "ROS_DOMAIN_ID", os.environ.get("ROS_DOMAIN_ID", "none"))


def check_python():
    section("Python / venv")
    venv = WS / ".venv"
    add(OK if Path(sys.prefix) == venv else FAIL, "venv in use", sys.prefix)
    add(OK if sys.version_info[:2] == (3, 12) else FAIL, "Python 3.12", platform.python_version())
    cfg = venv / "pyvenv.cfg"
    if cfg.exists():
        home = next((l.split("=", 1)[1].strip() for l in cfg.read_text().splitlines() if l.startswith("home")), "")
        add(OK if home.rstrip("/") == "/usr/bin" else FAIL, "venv base Python", home + ("" if home.rstrip("/") == "/usr/bin" else "  → made with conda or the like: run install.sh again"))
    mods = [  # (import name, label, version condition as text, condition function)
        ("rclpy", "rclpy (ROS)", None, None),
        ("mujoco", "mujoco", "4.2.0", lambda v: v == "4.2.0"),
        ("numpy", "numpy", "<2", lambda v: int(v.split(".")[0]) < 2),
        ("cv2", "opencv-python", "<4.11", lambda v: tuple(map(int, v.split(".")[:2])) < (4, 11)),
        ("flask", "flask", None, None),
        ("scipy", "scipy", None, None),
    ]
    for mod, label, want, ok in mods:
        r = subprocess.run([sys.executable, "-c", f"import {mod}; print(getattr({mod}, '__version__', '-'))"],
                           capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            err = (r.stderr.strip().splitlines() or ["import failed"])[-1]
            add(FAIL, label, err[:110])
            continue
        v = (r.stdout.strip().splitlines() or ["-"])[-1].strip()  # drop first-import notices (ultralytics and others)
        good = ok is None or v == "-" or ok(v)
        add(OK if good else FAIL, label, v + ("" if good else f"  (needs: {want})"))
    sys.path.insert(0, str(WS / "scripts"))
    try:
        from check_pip_deps import check
        errors, warnings = check([WS / "requirements.txt"], out=lambda *a: None)
        if errors:
            add(FAIL, "pip dependencies", errors[0][:110])
        elif warnings:
            add(OK, "pip dependencies", f"{len(warnings)} apt conflicts outside the course ignored (e.g. {warnings[0][:60]})")
        else:
            add(OK, "pip dependencies", "no conflicts")
    except Exception as e:  # noqa: BLE001
        add(WARN, "pip dependencies", f"could not check: {e}")


def check_build():
    section("Build")
    setup = WS / "install/local_setup.bash"
    add(OK if setup.exists() else FAIL, "colcon build", "install/ exists" if setup.exists() else "missing → ./scripts/robotworld build")
    if not setup.exists():
        return
    for pkg in ["mobile_openarm_bringup", "warehouse_lecture", "warehouse_skills", "warehouse_interfaces", "robotworld"]:
        d = WS / "install" / pkg
        if not d.exists():
            add(FAIL, pkg, "not built → ./scripts/robotworld build")
    r = subprocess.run([sys.executable, "-c", "import warehouse_interfaces.msg, warehouse_lecture"],
                       capture_output=True, text=True, timeout=60)
    add(OK if r.returncode == 0 else FAIL, "package import",
        "warehouse_interfaces, warehouse_lecture" if r.returncode == 0 else (r.stderr.strip().splitlines() or ["?"])[-1][:110])


def check_procs():
    section("Leftover processes")
    sys.path.insert(0, str(WS / "scripts"))
    import stack_procs
    procs = [(p, c) for p, c in stack_procs.ours() if stack_procs.is_sim(c)]
    if not procs:
        add(OK, "Earlier run", "no simulator processes left")
        return
    names = sorted({stack_procs.short(c).split()[0] for _, c in procs})
    add(WARN, "Earlier run", f"{len(procs)} running ({', '.join(names[:4])}{' …' if len(names) > 4 else ''}). "
        "If you did not leave the simulator on: ./scripts/robotworld stop")


RENDER = r"""
import time, mujoco
m = mujoco.MjModel.from_xml_string('<mujoco><worldbody><light pos="0 0 3"/><geom type="plane" size="2 2 .1"/>'
                                   '<body pos="0 0 .5"><freejoint/><geom type="box" size=".1 .1 .1"/></body></worldbody></mujoco>')
d = mujoco.MjData(m); mujoco.mj_forward(m, d)
r = mujoco.Renderer(m, 240, 320)
t = time.perf_counter(); n = 0
while time.perf_counter() - t < 1.0:
    r.update_scene(d); r.render(); n += 1
print(n)
"""


def check_render():
    section("MuJoCo rendering (OpenGL)")
    try:
        r = subprocess.run([sys.executable, "-c", RENDER], capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        add(FAIL, "offscreen rendering", "did not finish in 60 s")
        return
    if r.returncode != 0:
        add(FAIL, "offscreen rendering", (r.stderr.strip().splitlines() or ["failed"])[-1][:110])
    else:
        fps = int(r.stdout.strip() or 0)
        add(OK if fps >= 30 else WARN, "offscreen rendering", f"320x240 {fps} FPS"
            + ("" if fps >= 30 else "  (slow: the simulator may run below real time)"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.parse_args()
    git = subprocess.run(["git", "-C", str(WS), "describe", "--tags", "--always", "--dirty"], capture_output=True, text=True)
    print(f"robotworld doctor  ({time.strftime('%Y-%m-%d %H:%M')}, code version {git.stdout.strip() or '?'})")
    for step in (check_system, check_ros, check_python, check_build, check_procs, check_render):
        try:
            step()
        except Exception as e:  # noqa: BLE001 - one failing check must not stop the others
            add(FAIL, step.__name__, f"error during the check: {e}")

    fails = [r for r in results if r[0] == FAIL]
    warns = [r for r in results if r[0] == WARN]
    print("\n" + "=" * 60)
    if fails:
        print(f"{FAIL} {len(fails)} failed, {len(warns)} warnings: fix the items below and run again.")
        for _, n, d in fails:
            print(f"   - {n}: {d}")
    else:
        print(f"{OK} Ready ({len(warns)} warnings)")
    report = WS / "artifacts/doctor_report.txt"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join(f"{s} {n}: {d}" for s, n, d in results) + "\n", encoding="utf-8")
    print(f"Saved: {report.relative_to(WS)}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
