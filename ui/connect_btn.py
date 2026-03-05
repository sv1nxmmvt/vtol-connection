from PyQt6.QtWidgets import QPushButton
import json
import os

from modules.start_ardupilot import start_ardupilot, stop_ardupilot
from modules.start_mavproxy import start_mavproxy, stop_mavproxy


class ConnectButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__("Connect", parent)
        self.setFixedSize(70, 70)
        self.setFocus()
        self.clicked.connect(self._on_click)
        self.connected = False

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
            # Отключаем — останавливаем контейнеры
            if simulation:
                stop_ardupilot()
            stop_mavproxy()
            self.setText("Connect")
            self.connected = False
        else:
            # Подключаем — запускаем
            if simulation:
                start_ardupilot(uav_ip)
            start_mavproxy(uav_ip, simulation=simulation)
            self.setText("Disconnect")
            self.connected = True
