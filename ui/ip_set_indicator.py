from PyQt6.QtWidgets import QLabel
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QLineEdit
import subprocess


class IpSetIndicator(QLabel):

    COLOR_OFFLINE = "#3a3a3a"
    COLOR_ONLINE = "#2e7d32"

    def __init__(self, ip_line_edit: QLineEdit, parent=None):
        super().__init__(parent)

        self.ip_line_edit = ip_line_edit

        self.setFixedSize(10, 10)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet(f"background-color: {self.COLOR_OFFLINE};")

        self._timer = QTimer()
        self._timer.timeout.connect(self._check_ip)
        self._timer.start(1000)

        self._check_ip()

    def _check_ip(self):
        config_ip = self.ip_line_edit.text().strip()
        if not config_ip:
            self._set_offline()
            return

        computer_ip = self._get_computer_ip()
        if computer_ip and computer_ip == config_ip:
            self._set_online()
        else:
            self._set_offline()

    def _get_computer_ip(self) -> str | None:
        try:
            result = subprocess.run(
                ["ip", "-4", "-o", "addr", "show"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode != 0:
                return None

            for line in result.stdout.splitlines():
                parts = line.split()
                if len(parts) >= 4:
                    iface = parts[1].rstrip(':')
                    if iface == 'lo':
                        continue
                    ip_with_mask = parts[3]
                    ip = ip_with_mask.split('/')[0]
                    if ip:
                        return ip
        except Exception:
            pass
        return None

    def _set_online(self):
        self.setStyleSheet(f"background-color: {self.COLOR_ONLINE};")

    def _set_offline(self):
        self.setStyleSheet(f"background-color: {self.COLOR_OFFLINE};")
