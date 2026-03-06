from PyQt6.QtWidgets import QPushButton, QLineEdit
from PyQt6.QtCore import Qt, QTimer, QEvent
import json
import os
import subprocess
import sys

CONNECTION_NAME = "complex-network"

# Кэш для пароля sudo
_sudo_password: str | None = None


def _get_sudo_password() -> str | None:
    """Получает пароль sudo (из кэша или через диалог)"""
    global _sudo_password
    if _sudo_password is not None:
        return _sudo_password

    from PyQt6.QtWidgets import QApplication
    from ui.sudo_dialog import SudoDialog

    app = None
    if not QApplication.instance():
        app = QApplication(sys.argv)

    dialog = SudoDialog()
    if dialog.exec() == dialog.DialogCode.Accepted:
        _sudo_password = dialog.get_password()
        return _sudo_password

    return None


def _run_sudo_command(args: list[str], timeout: int = 5) -> bool:
    """Выполняет команду через sudo с паролем из диалога"""
    password = _get_sudo_password()
    if password is None:
        return False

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


def _get_mask_from_config() -> int:
    """Читает маску из конфига"""
    config_path = os.path.join(os.path.dirname(__file__), "..", "connection_config.json")
    config_path = os.path.normpath(config_path)
    try:
        with open(config_path, "r") as f:
            config = json.load(f)
        return config.get("gcs_mask", 16)
    except (FileNotFoundError, json.JSONDecodeError):
        return 16


def activate_network(ip_value: str) -> bool:
    """Активирует сетевое соединение complex-network с указанным IP"""
    mask = _get_mask_from_config()
    interface = _find_ethernet_interface()
    if not interface:
        return False

    if _connection_exists(ip_value):
        return True

    return _add_or_modify_connection(interface, ip_value, mask)


def _find_ethernet_interface() -> str | None:
    try:
        result = subprocess.run(
            ["ip", "-o", "link", "show"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode != 0:
            return None

        for line in result.stdout.splitlines():
            parts = line.split()
            if len(parts) >= 2:
                iface = parts[1].rstrip(':')
                if iface != 'lo' and not iface.startswith('wlan'):
                    return iface
    except Exception:
        pass
    return None


def _connection_exists(ip_value: str) -> bool:
    """Проверяет, существует ли соединение с таким IP и активно ли оно"""
    try:
        # Проверяем, активно ли соединение с таким IP
        result = subprocess.run(
            ["nmcli", "-g", "ip4.address", "connection", "show", "--active", CONNECTION_NAME],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            existing_ip = result.stdout.strip().split('/')[0]
            if existing_ip == ip_value:
                return True
    except Exception:
        pass
    return False


def _add_or_modify_connection(interface: str, ip_value: str) -> bool:
    """Создает или обновляет соединение complex-network"""
    mask = _get_mask_from_config()
    try:
        # Проверяем, существует ли соединение (активное или нет)
        result = subprocess.run(
            ["nmcli", "-g", "NAME", "connection", "show"],
            capture_output=True,
            text=True,
            timeout=5
        )
        connection_exists = CONNECTION_NAME in result.stdout

        if connection_exists:
            # Обновляем существующее соединение
            _run_sudo_command([
                "nmcli", "connection", "modify", CONNECTION_NAME,
                "ipv4.addresses", f"{ip_value}/{mask}",
                "ipv4.method", "manual"
            ])
        else:
            # Создаем новое соединение
            _run_sudo_command([
                "nmcli", "connection", "add",
                "type", "ethernet",
                "con-name", CONNECTION_NAME,
                "ifname", interface,
                "ip4", f"{ip_value}/{mask}"
            ])

        # Активируем соединение
        _run_sudo_command(["nmcli", "connection", "up", CONNECTION_NAME])
        return True
    except Exception:
        return False


class IpSetButton(QPushButton):
    UNLOCK_TEXT = "unlock"
    SET_TEXT = "set"

    IP_REGEX = r"^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$"

    ERROR_STYLE = "background-color: #ff6b6b; color: white;"
    NORMAL_STYLE = "background-color: #505050; color: white;"
    EDIT_STYLE = "background-color: #3a3a3a; color: white;"

    def __init__(self, ip_line_edit: QLineEdit, config_key: str, parent=None):
        super().__init__(IpSetButton.UNLOCK_TEXT, parent)

        self.ip_line_edit = ip_line_edit
        self.config_key = config_key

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
        if hasattr(self.ip_line_edit, 'setCursorToEnd'):
            self.ip_line_edit.setCursorToEnd()
        else:
            self.ip_line_edit.setCursorPosition(len(self.ip_line_edit.text()))

    def eventFilter(self, obj, event):
        if obj == self.ip_line_edit and event.type() == QEvent.Type.KeyPress:
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self._on_click()
                return True
        return super().eventFilter(obj, event)

    def _set(self):
        ip_value = self.ip_line_edit.text().strip()

        if self._is_valid_ip(ip_value):
            self._write_to_config(ip_value)
            self._create_network_connection(ip_value)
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
        config_path = os.path.join(os.path.dirname(__file__), "..", "connection_config.json")
        config_path = os.path.normpath(config_path)

        try:
            with open(config_path, "r") as f:
                config = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            config = {}

        config[self.config_key] = ip_value

        with open(config_path, "w") as f:
            json.dump(config, f, indent=4)

    def _create_network_connection(self, ip_value: str):
        activate_network(ip_value)

    def _lock(self):
        self.ip_line_edit.setReadOnly(True)
        self.ip_line_edit.setStyleSheet(IpSetButton.NORMAL_STYLE)
        self.ip_line_edit.removeEventFilter(self)
        self.setText(IpSetButton.UNLOCK_TEXT)

    def _show_error(self):
        self.ip_line_edit.setStyleSheet(IpSetButton.ERROR_STYLE)
