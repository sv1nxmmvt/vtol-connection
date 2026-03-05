from PyQt6.QtWidgets import QCheckBox, QLabel, QWidget
from PyQt6.QtCore import pyqtSignal
import json
import os


class SimulationCheckbox(QWidget):
    stateChanged = pyqtSignal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.config_path = os.path.join(os.path.dirname(__file__), "..", "connection_config.json")
        self.config_path = os.path.normpath(self.config_path)

        self.label = QLabel("SIMULATION", self)
        self.checkbox = QCheckBox(self)
        self.checkbox.stateChanged.connect(self._on_state_changed)

        self.label.setGeometry(0, 0, 80, 20)
        self.checkbox.setGeometry(80, 0, 20, 20)

        self._load_state()

    def _load_state(self):
        try:
            with open(self.config_path, "r") as f:
                config = json.load(f)
            self.checkbox.setChecked(config.get("simulation", False))
        except (FileNotFoundError, json.JSONDecodeError):
            self.checkbox.setChecked(False)

    def _on_state_changed(self, state):
        self._save_state()
        self.stateChanged.emit(state == 2)  # Qt.Checked = 2

    def _save_state(self):
        try:
            with open(self.config_path, "r") as f:
                config = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            config = {}

        config["simulation"] = self.checkbox.isChecked()

        with open(self.config_path, "w") as f:
            json.dump(config, f, indent=4)
