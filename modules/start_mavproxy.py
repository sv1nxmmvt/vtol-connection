import subprocess
import os


def start_mavproxy(uav_ip: str = "192.168.1.3", simulation: bool = False):
    udp_port1 = 14550
    udp_port2 = 14551

    base_dir = os.path.join(os.path.dirname(__file__), "..")
    python_bin = os.path.join(base_dir, ".lenv/bin/python")

    mavproxy_dir = os.path.join(os.path.dirname(__file__), "mavproxy")
    mavproxy_script = os.path.join(mavproxy_dir, "MAVProxy", "mavproxy.py")

    result = subprocess.run(
        ["pgrep", "-f", "mavproxy.py"],
        capture_output=True,
        text=True
    )

    if result.stdout.strip():
        print("MAVProxy уже запущен.")
    else:
        print("Запуск MAVProxy...")
        if simulation:
            env = os.environ.copy()
            env["PATH"] = os.path.join(base_dir, ".lenv/bin") + os.pathsep + env.get("PATH", "")
            cmd = [
                "konsole", "--hold", "-e",
                "env", f"PYTHONPATH={mavproxy_dir}",
                python_bin, mavproxy_script,
                "--master", f"udp:0.0.0.0:{udp_port1}",
                "--out", f"{uav_ip}:{udp_port2}",
                "--console"
            ]
            subprocess.Popen(cmd, env=env)
        else:
            cmd = [
                "env", f"PYTHONPATH={mavproxy_dir}",
                python_bin, mavproxy_script,
                "--master", f"udp:0.0.0.0:{udp_port1}",
                "--out", f"{uav_ip}:{udp_port2}"
            ]
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
        print(f"MAVProxy запущен. UDP порты: {udp_port1}, {udp_port2}. Подключение к {uav_ip}")


def stop_mavproxy():
    print("Остановка mavproxy...")
    subprocess.run(
        ["pkill", "-f", "mavproxy.py"],
        capture_output=True
    )
    print("MAVProxy остановлен.")
