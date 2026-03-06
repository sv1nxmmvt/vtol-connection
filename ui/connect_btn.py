from PyQt6.QtWidgets import QPushButton
from PyQt6.QtCore import QThread, pyqtSignal
import json
import os
import subprocess

from modules.process_manager import process_manager


def is_mavproxy_running():
    result = subprocess.run(["pgrep", "-f", "mavproxy.py"], capture_output=True, text=True)
    return bool(result.stdout.strip())


def is_ardupilot_running():
    result = subprocess.run(["pgrep", "-f", "sim_vehicle.py"], capture_output=True, text=True)
    return bool(result.stdout.strip())


class ConnectWorker(QThread):
    """Рабочий поток для подключения/отключения."""

    finished = pyqtSignal(bool)  # connected state

    def __init__(self, connect: bool, simulation: bool, uav_ip: str):
        super().__init__()
        self.connect = connect
        self.simulation = simulation
        self.uav_ip = uav_ip

    def run(self):
        if self.connect:
            # Отключение
            if self.simulation:
                process_manager.stop_ardupilot()
            process_manager.stop_mavproxy()
        else:
            # Подключение
            if self.simulation:
                process_manager.start_ardupilot(self.uav_ip)
            process_manager.start_mavproxy(self.uav_ip, simulation=self.simulation)
        self.finished.emit(not self.connect)


class ConnectButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__("Connect", parent)
        self.setFixedSize(70, 70)
        self.setFocus()
        self.clicked.connect(self._on_click)
        self.connected = False
        self._worker: ConnectWorker | None = None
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

        # Запуск в отдельном потоке
        self._worker = ConnectWorker(self.connected, simulation, uav_ip)
        self._worker.finished.connect(self._on_finished)
        self._worker.start()

    def _on_finished(self, connected: bool):
        self.connected = connected
        self.setText("Disconnect" if self.connected else "Connect")
