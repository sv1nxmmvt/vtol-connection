from PyQt6.QtWidgets import QPushButton, QLineEdit, QDialog
from PyQt6.QtCore import Qt, QEvent, QTimer
from PyQt6.QtWidgets import QApplication
import json
import os
import subprocess
from ui.network_utils import load_config, get_config_path, find_ethernet_interface, CONNECTION_NAME
from ui.sudo_dialog import SudoDialog


def run_sudo_command(args: list[str], password: str, timeout: int = 5) -> bool:
    try:
        result = subprocess.run(
            ["sudo", "-S"] + args,
            input=password + "\n",
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return result.returncode == 0
    except Exception:
        return False


def get_network_mask() -> int:
    config = load_config()
    return config.get("network_mask", 16)


def activate_network(ip_value: str, password: str) -> bool:
    mask = get_network_mask()
    interface = find_ethernet_interface()
    if not interface:
        return True

    if _connection_exists():
        if not run_sudo_command([
            "nmcli", "connection", "modify", CONNECTION_NAME,
            "ipv4.addresses", f"{ip_value}/{mask}",
            "ipv4.method", "manual"
        ], password):
            return False
    else:
        if not run_sudo_command([
            "nmcli", "connection", "add",
            "type", "ethernet",
            "con-name", CONNECTION_NAME,
            "ifname", interface,
            "ip4", f"{ip_value}/{mask}"
        ], password):
            return False

    if not run_sudo_command(["nmcli", "connection", "up", CONNECTION_NAME], password):
        return False
    return True


def _connection_exists() -> bool:
    try:
        result = subprocess.run(
            ["nmcli", "-g", "NAME", "connection", "show"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0 and CONNECTION_NAME in result.stdout
    except Exception:
        return False


class IpSetButton(QPushButton):
    UNLOCK_TEXT = "unlock"
    SET_TEXT = "set"

    ERROR_STYLE = "background-color: #ff6b6b; color: white;"
    NORMAL_STYLE = "background-color: #505050; color: white;"
    EDIT_STYLE = "background-color: #3a3a3a; color: white;"

    def __init__(self, ip_line_edit: QLineEdit, config_key: str, parent=None):
        super().__init__(IpSetButton.UNLOCK_TEXT, parent)

        self.ip_line_edit = ip_line_edit
        self.config_key = config_key
        self._sudo_password: str | None = None

        self.setFixedSize(70, 30)
        self.clicked.connect(self._on_click)

        self.ip_line_edit.setReadOnly(True)
        self.ip_line_edit.setStyleSheet(IpSetButton.NORMAL_STYLE)

    def _on_click(self):
        if self.text() == IpSetButton.UNLOCK_TEXT:
            self._unlock()
        else:
            self._set()

    def _unlock(self):
        self.ip_line_edit.setReadOnly(False)
        self.ip_line_edit.setStyleSheet(IpSetButton.EDIT_STYLE)
        self.setText(IpSetButton.SET_TEXT)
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

        dialog = SudoDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            self._show_error()
            return

        password = dialog.get_password()
        self._sudo_password = password

        if activate_network(ip_value, password):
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
        config[self.config_key] = ip_value

        config_path = get_config_path()
        with open(config_path, "w") as f:
            json.dump(config, f, indent=4)

    def _lock(self):
        self.ip_line_edit.setReadOnly(True)
        self.ip_line_edit.setStyleSheet(IpSetButton.NORMAL_STYLE)
        self.ip_line_edit.removeEventFilter(self)
        self.setText(IpSetButton.UNLOCK_TEXT)

    def _show_error(self):
        self.ip_line_edit.setStyleSheet(IpSetButton.ERROR_STYLE)
