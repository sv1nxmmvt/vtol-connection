from PyQt6.QtWidgets import QLabel, QLineEdit
from PyQt6.QtCore import Qt, QTimer
from ui.network_utils import is_network_configured_correctly


class NetworkIndicator(QLabel):

    COLOR_OFFLINE = "#3a3a3a"
    COLOR_ONLINE = "#2e7d32"

    def __init__(self, ip_line_edit: QLineEdit, parent=None):
        super().__init__(parent)

        self.ip_line_edit = ip_line_edit

        self.setFixedSize(10, 10)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet(f"background-color: {self.COLOR_OFFLINE};")

        self._timer = QTimer()
        self._timer.timeout.connect(self._check_network)
        self._timer.start(1000)

        self._check_network()

    def _check_network(self):
        ip_address = self.ip_line_edit.text().strip()
        if not ip_address:
            self._set_offline()
            return

        if is_network_configured_correctly(ip_address):
            self._set_online()
        else:
            self._set_offline()

    def _set_online(self):
        self.setStyleSheet(f"background-color: {self.COLOR_ONLINE};")

    def _set_offline(self):
        self.setStyleSheet(f"background-color: {self.COLOR_OFFLINE};")
