import subprocess
import os
import signal
from typing import Optional


class ProcessManager:

    _instance: Optional["ProcessManager"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True

        self.ardupilot_process = None
        self.mavproxy_process = None

    def start_ardupilot(self, uav_ip: str = "192.168.1.3"):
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
            return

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
        self.ardupilot_process = subprocess.Popen(cmd, env=env, start_new_session=True)
        print(f"Ardupilot запущен. Симуляция дрона с IP {uav_ip}. Телеметрия на 127.0.0.1:14550")

    def stop_ardupilot(self):
        print("Остановка ardupilot...")

        if self.ardupilot_process and self.ardupilot_process.poll() is None:
            try:
                self.ardupilot_process.terminate()
                self.ardupilot_process.wait(timeout=5)
            except Exception:
                self.ardupilot_process.kill()
            finally:
                self.ardupilot_process = None

        subprocess.run(["pkill", "-f", "sim_vehicle.py"], capture_output=True)
        print("Ardupilot остановлен.")

    def start_mavproxy(self, uav_ip: str = "192.168.1.3", simulation: bool = False):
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
            return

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
            self.mavproxy_process = subprocess.Popen(cmd, env=env, start_new_session=True)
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
            self.mavproxy_process = subprocess.Popen(
                cmd,
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL
            )
        print(f"MAVProxy запущен. Master: 127.0.0.1:{udp_master_port}, Out: {udp_out_port1}, {udp_out_port2}")

    def stop_mavproxy(self):
        print("Остановка mavproxy...")

        if self.mavproxy_process and self.mavproxy_process.poll() is None:
            try:
                self.mavproxy_process.terminate()
                self.mavproxy_process.wait(timeout=5)
            except Exception:
                self.mavproxy_process.kill()
            finally:
                self.mavproxy_process = None

        subprocess.run(["pkill", "-f", "mavproxy.py"], capture_output=True)
        print("MAVProxy остановлен.")

    def stop_all(self):
        self.stop_ardupilot()
        self.stop_mavproxy()


process_manager = ProcessManager()


def start_ardupilot(uav_ip: str = "192.168.1.3"):
    process_manager.start_ardupilot(uav_ip)


def stop_ardupilot():
    process_manager.stop_ardupilot()


def start_mavproxy(uav_ip: str = "192.168.1.3", simulation: bool = False):
    process_manager.start_mavproxy(uav_ip, simulation)


def stop_mavproxy():
    process_manager.stop_mavproxy()


def stop_all():
    process_manager.stop_all()
