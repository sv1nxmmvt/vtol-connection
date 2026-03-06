from PyQt6.QtWidgets import QLabel
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal
from PyQt6.QtWidgets import QLineEdit
import subprocess
import re


class PingThread(QThread):

    result_ready = pyqtSignal(bool)

    def __init__(self):
        super().__init__()
        self.ip_address: str = ""
        self._stop_flag = False

    def set_ip(self, ip_address: str):
        self.ip_address = ip_address

    def stop(self):
        self._stop_flag = True

    def run(self):
        while not self._stop_flag:
            if self.ip_address and self._is_valid_ip(self.ip_address):
                try:
                    result = subprocess.run(
                        ["ping", "-c", "1", "-W", "1", self.ip_address],
                        capture_output=True,
                        timeout=2
                    )
                    self.result_ready.emit(result.returncode == 0)
                except Exception:
                    self.result_ready.emit(False)
            else:
                self.result_ready.emit(False)
            self.msleep(1000)

    @staticmethod
    def _is_valid_ip(ip: str) -> bool:
        pattern = r"^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$"
        return bool(re.match(pattern, ip))


class VisibilityIndicator(QLabel):

    COLOR_OFFLINE = "#3a3a3a"
    COLOR_ONLINE = "#2e7d32"

    def __init__(self, ip_line_edit: QLineEdit, parent=None):
        super().__init__(parent)

        self.ip_line_edit = ip_line_edit

        self.setFixedSize(10, 10)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet(f"background-color: {self.COLOR_OFFLINE};")

        self._ping_thread = PingThread()
        self._ping_thread.result_ready.connect(self._on_ping_result)
        self._ping_thread.start()

        self._timer = QTimer()
        self._timer.timeout.connect(self._update_ip)
        self._timer.start(1000)

        self._update_ip()

    def _update_ip(self):
        ip_address = self.ip_line_edit.text().strip()
        self._ping_thread.set_ip(ip_address)

    def _on_ping_result(self, is_available: bool):
        if is_available:
            self._set_online()
        else:
            self._set_offline()

    def _set_online(self):
        self.setStyleSheet(f"background-color: {self.COLOR_ONLINE};")

    def _set_offline(self):
        self.setStyleSheet(f"background-color: {self.COLOR_OFFLINE};")

    def __del__(self):
        if hasattr(self, '_ping_thread') and self._ping_thread.isRunning():
            self._ping_thread.stop()
            self._ping_thread.quit()
            self._ping_thread.wait(1000)
