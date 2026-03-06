import subprocess
import os


def start_ardupilot(uav_ip: str = "192.168.1.3"):
    base_dir = os.path.join(os.path.dirname(__file__), "..")
    python_bin = os.path.join(base_dir, ".lenv/bin/python")

    ardupilot_dir = os.path.join(os.path.dirname(__file__), "ardupilot")
    sim_script = os.path.join(ardupilot_dir, "Tools/autotest/sim_vehicle.py")

    result = subprocess.run(
        ["pgrep", "-f", "sim_vehicle.py"],
        capture_output=True,
        text=True
    )

    if result.stdout.strip():
        print("Ardupilot уже запущен.")
    else:
        print("Запуск Ardupilot...")
        env = os.environ.copy()
        env["PATH"] = os.path.join(base_dir, ".lenv/bin") + os.pathsep + env.get("PATH", "")
        if "DISPLAY" not in env:
            env["DISPLAY"] = ":0"

        cmd = [
            "konsole", "--hold", "-e",
            python_bin, sim_script,
            "-v", "ArduPlane",
            "-f", "quadplane",
            "--out", "127.0.0.1:14550"
        ]
        subprocess.Popen(cmd, env=env, start_new_session=True)
        print(f"Ardupilot запущен. Симуляция дрона с IP {uav_ip}. Телеметрия на 127.0.0.1:14550")


def stop_ardupilot():
    print("Останока ardupilot...")
    subprocess.run(
        ["pkill", "-f", "sim_vehicle.py"],
        capture_output=True
    )
    print("Ardupilot остановлен.")
