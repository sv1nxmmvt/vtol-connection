from PyQt6.QtWidgets import QPushButton
from PyQt6.QtCore import QThread, pyqtSignal
import json
import os

from modules.process_manager import process_manager


class ConnectWorker(QThread):

    finished = pyqtSignal(bool)

    def __init__(self, connect: bool, simulation: bool, uav_ip: str):
        super().__init__()
        self.connect = connect
        self.simulation = simulation
        self.uav_ip = uav_ip

    def run(self):
        if self.connect:
            if self.simulation:
                process_manager.start_ardupilot(self.uav_ip)
            process_manager.start_mavproxy(self.uav_ip, simulation=self.simulation)
        else:
            if self.simulation:
                process_manager.stop_ardupilot()
            process_manager.stop_mavproxy()
        self.finished.emit(self.connect)


class ConnectButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__("Connect", parent)
        self.setFixedSize(70, 70)
        self.setDefault(True)
        self.clicked.connect(self._on_click)
        self.connected = self._check_connection_state()
        self._update_style()
        self._is_working = False

    def _get_config(self):
        config_path = os.path.join(os.path.dirname(__file__), "..", "connection_config.json")
        config_path = os.path.normpath(config_path)
        try:
            with open(config_path, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def _check_connection_state(self):
        config = self._get_config()
        simulation = config.get("simulation", False)

        if simulation:
            return process_manager._ardupilot_running or process_manager._mavproxy_running
        else:
            return process_manager._mavproxy_running

    def _update_state(self):
        self.connected = self._check_connection_state()
        self.setText("Disconnect" if self.connected else "Connect")
        self._update_style()

    def _update_style(self):
        color = "red" if self.connected else "green"
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
            }}
            QPushButton:hover {{
                background-color: {"darkred" if self.connected else "darkgreen"};
            }}
            QPushButton:pressed {{
                background-color: {"#8b0000" if self.connected else "#006400"};
            }}
            QPushButton:disabled {{
                background-color: #888888;
                color: #cccccc;
            }}
        """)

    def _on_click(self):
        if self._is_working:
            return  # Игнорируем нажатия во время выполнения
        
        config = self._get_config()

        simulation = config.get("simulation", False)
        uav_ip = config.get("uav_ip", "192.168.1.3")

        self._is_working = True
        self.setEnabled(False)
        
        self._worker = ConnectWorker(not self.connected, simulation, uav_ip)
        self._worker.finished.connect(self._on_finished)
        self._worker.start()

    def _on_finished(self, connected: bool):
        self.connected = connected
        self.setText("Disconnect" if self.connected else "Connect")
        self._is_working = False
        self.setEnabled(True)
        self._update_style()
