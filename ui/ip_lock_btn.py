from PyQt6.QtWidgets import QPushButton, QLineEdit
from PyQt6.QtCore import Qt, QRegularExpression, QTimer, QEvent
from PyQt6.QtGui import QRegularExpressionValidator
import json
import os


class IpLockButton(QPushButton):
    UNLOCK_TEXT = "unlock"
    SAVE_TEXT = "save"
    
    IP_REGEX = r"^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$"
    
    ERROR_STYLE = "background-color: #ff6b6b; color: white;"
    NORMAL_STYLE = "background-color: #505050; color: white;"
    EDIT_STYLE = "background-color: #3a3a3a; color: white;"
    
    def __init__(self, ip_line_edit: QLineEdit, config_key: str, parent=None):
        super().__init__(IpLockButton.UNLOCK_TEXT, parent)
        
        self.ip_line_edit = ip_line_edit
        self.config_key = config_key
        
        self.setFixedSize(70, 30)
        self.clicked.connect(self._on_click)
        
        self.ip_line_edit.setReadOnly(True)
        self.ip_line_edit.setStyleSheet(IpLockButton.NORMAL_STYLE)
    
    def _on_click(self):
        if self.text() == IpLockButton.UNLOCK_TEXT:
            self._unlock()
        else:
            self._save()
    
    def _unlock(self):
        self.ip_line_edit.setReadOnly(False)
        self.ip_line_edit.setStyleSheet(IpLockButton.EDIT_STYLE)
        self.setText(IpLockButton.SAVE_TEXT)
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
    
    def _save(self):
        ip_value = self.ip_line_edit.text().strip()
        
        if self._is_valid_ip(ip_value):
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
    
    def _lock(self):
        self.ip_line_edit.setReadOnly(True)
        self.ip_line_edit.setStyleSheet(IpLockButton.NORMAL_STYLE)
        self.ip_line_edit.removeEventFilter(self)
        self.setText(IpLockButton.UNLOCK_TEXT)
    
    def _show_error(self):
        self.ip_line_edit.setStyleSheet(IpLockButton.ERROR_STYLE)
