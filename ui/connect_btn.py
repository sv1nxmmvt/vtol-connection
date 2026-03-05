from PyQt6.QtWidgets import QPushButton
import json
import os
import subprocess

from modules.start_ardupilot import start_ardupilot, stop_ardupilot
from modules.start_mavproxy import start_mavproxy, stop_mavproxy


def is_mavproxy_running():
    result = subprocess.run(["pgrep", "-f", "mavproxy.py"], capture_output=True, text=True)
    return bool(result.stdout.strip())


def is_ardupilot_running():
    result = subprocess.run(["pgrep", "-f", "sim_vehicle.py"], capture_output=True, text=True)
    return bool(result.stdout.strip())


class ConnectButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__("Connect", parent)
        self.setFixedSize(70, 70)
        self.setFocus()
        self.clicked.connect(self._on_click)
        self.connected = False
        self._update_state()

    def _update_state(self):
        config_path = os.path.join(os.path.dirname(__file__), "..", "connection_config.json")
        config_path = os.path.normpath(config_path)

        try:
            with open(config_path, "r") as f:
                config = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            config = {}

        simulation = config.get("simulation", False)

        if simulation:
            self.connected = is_ardupilot_running() or is_mavproxy_running()
        else:
            self.connected = is_mavproxy_running()

        self.setText("Disconnect" if self.connected else "Connect")

    def _on_click(self):
        config_path = os.path.join(os.path.dirname(__file__), "..", "connection_config.json")
        config_path = os.path.normpath(config_path)

        try:
            with open(config_path, "r") as f:
                config = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            config = {}

        simulation = config.get("simulation", False)
        uav_ip = config.get("uav_ip", "192.168.1.3")

        if self.connected:
            if simulation:
                stop_ardupilot()
            stop_mavproxy()
            self.setText("Connect")
            self.connected = False
        else:
            if simulation:
                start_ardupilot(uav_ip)
            start_mavproxy(uav_ip, simulation=simulation)
            self.setText("Disconnect")
            self.connected = True
