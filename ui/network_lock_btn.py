from PyQt6.QtWidgets import QPushButton, QLineEdit
from PyQt6.QtCore import Qt, QEvent, QTimer
from ui.network_utils import load_config, activate_network, CONNECTION_NAME


class NetworkLockButton(QPushButton):
    UNLOCK_TEXT = "unlock"
    SET_TEXT = "set"

    ERROR_STYLE = "background-color: #ff6b6b; color: white;"
    NORMAL_STYLE = "background-color: #505050; color: white;"
    EDIT_STYLE = "background-color: #3a3a3a; color: white;"

    def __init__(self, ip_line_edit: QLineEdit, sudo_password: str | None, parent=None):
        super().__init__(NetworkLockButton.UNLOCK_TEXT, parent)

        self.ip_line_edit = ip_line_edit
        self._sudo_password: str | None = sudo_password

        self.setFixedSize(70, 30)
        self.clicked.connect(self._on_click)

        self.ip_line_edit.setReadOnly(True)
        self.ip_line_edit.setStyleSheet(NetworkLockButton.NORMAL_STYLE)

    def _on_click(self):
        if self.text() == NetworkLockButton.UNLOCK_TEXT:
            self._unlock()
        else:
            self._set()

    def _unlock(self):
        self.ip_line_edit.setReadOnly(False)
        self.ip_line_edit.setStyleSheet(NetworkLockButton.EDIT_STYLE)
        self.setText(NetworkLockButton.SET_TEXT)
        self.ip_line_edit.installEventFilter(self)
        QTimer.singleShot(0, self._set_cursor_to_end)

    def _set_cursor_to_end(self):
        self.ip_line_edit.setFocus()
        self.ip_line_edit.setCursorPosition(len(self.ip_line_edit.text()))

    def eventFilter(self, obj, event):
        if obj == self.ip_line_edit and event.type() == QEvent.Type.KeyPress:
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self._on_click()
                return True
        return super().eventFilter(obj, event)

    def _set(self):
        ip_value = self.ip_line_edit.text().strip()

        if not self._is_valid_ip(ip_value):
            self._show_error()
            return

        if not self._sudo_password:
            self._show_error()
            return

        if activate_network(ip_value, self._sudo_password):
            self._write_to_config(ip_value)
            self._lock()
        else:
            self._show_error()

    def _is_valid_ip(self, ip: str) -> bool:
        if not ip:
            return False

        parts = ip.split(".")
        if len(parts) != 4:
            return False

        for part in parts:
            if not part.isdigit():
                return False
            num = int(part)
            if num < 0 or num > 255:
                return False

        return True

    def _write_to_config(self, ip_value: str):
        config = load_config()
        config["gcs_ip"] = ip_value

        from ui.network_utils import get_config_path
        import json
        config_path = get_config_path()

        with open(config_path, "w") as f:
            json.dump(config, f, indent=4)

    def _lock(self):
        self.ip_line_edit.setReadOnly(True)
        self.ip_line_edit.setStyleSheet(NetworkLockButton.NORMAL_STYLE)
        self.ip_line_edit.removeEventFilter(self)
        self.setText(NetworkLockButton.UNLOCK_TEXT)

    def _show_error(self):
        self.ip_line_edit.setStyleSheet(NetworkLockButton.ERROR_STYLE)
