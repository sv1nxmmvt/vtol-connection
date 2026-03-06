import subprocess
import os


def start_mavproxy(uav_ip: str = "192.168.1.3", simulation: bool = False):
    udp_master_port = 14550
    udp_out_port1 = 14551
    udp_out_port2 = 14552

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
            if "DISPLAY" not in env:
                env["DISPLAY"] = ":0"
            cmd = [
                "konsole", "--hold", "-e",
                "env", f"PYTHONPATH={mavproxy_dir}",
                python_bin, mavproxy_script,
                "--master", f"127.0.0.1:{udp_master_port}",
                "--out", f"0.0.0.0:{udp_out_port1}",
                "--out", f"0.0.0.0:{udp_out_port2}",
                "--console"
            ]
            subprocess.Popen(cmd, env=env, start_new_session=True)
        else:
            env = os.environ.copy()
            env["PATH"] = os.path.join(base_dir, ".lenv/bin") + os.pathsep + env.get("PATH", "")
            cmd = [
                "env", f"PYTHONPATH={mavproxy_dir}",
                python_bin, mavproxy_script,
                "--master", f"udpclient:{uav_ip}:{udp_master_port}",
                "--out", f"0.0.0.0:{udp_out_port1}",
                "--out", f"0.0.0.0:{udp_out_port2}"
            ]
            subprocess.Popen(cmd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
        print(f"MAVProxy запущен. Master: 127.0.0.1:{udp_master_port}, Out: {udp_out_port1}, {udp_out_port2}")


def stop_mavproxy():
    print("Остановка mavproxy...")
    subprocess.run(
        ["pkill", "-f", "mavproxy.py"],
        capture_output=True
    )
    print("MAVProxy остановлен.")
