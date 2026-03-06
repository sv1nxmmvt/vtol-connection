from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton)
from PyQt6.QtCore import Qt
import subprocess


class SudoDialog(QDialog):

    ERROR_STYLE = "background-color: #ff6b6b; color: white;"
    NORMAL_STYLE = "background-color: #505050; color: white;"

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("network activation")
        self.setFixedSize(250, 90)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.setWindowFlags(
            self.windowFlags() & ~Qt.WindowType.WindowCloseButtonHint
        )

        self._attempts_left = 3

        self.password_input = QLineEdit(self)
        self.password_input.setGeometry(10, 10, 230, 30)
        self.password_input.setPlaceholderText("admin password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.password_input.setStyleSheet(self.NORMAL_STYLE)

        self.cancel_btn = QPushButton("cancel", self)
        self.cancel_btn.setGeometry(10, 50, 110, 30)
        self.cancel_btn.clicked.connect(self.reject)

        self.ok_btn = QPushButton("ok", self)
        self.ok_btn.setGeometry(130, 50, 110, 30)
        self.ok_btn.clicked.connect(self._on_verify)
        self.ok_btn.setDefault(True)

    def _on_verify(self):
        password = self.password_input.text()
        if self._verify_password(password):
            self.accept()
        else:
            self._attempts_left -= 1
            self.password_input.setStyleSheet(self.ERROR_STYLE)
            self.password_input.clear()
            self.password_input.setFocus()
            if self._attempts_left > 0:
                self.ok_btn.setText(f"ok ({self._attempts_left})")
            else:
                self.ok_btn.setText("no attempts")
                self.ok_btn.setEnabled(False)
                self.cancel_btn.setFocus()

    def _verify_password(self, password: str) -> bool:
        if not password:
            return False
        try:
            subprocess.run(
                ["sudo", "-k"],
                capture_output=True,
                timeout=2
            )
        except Exception:
            pass
        
        try:
            result = subprocess.run(
                ["sudo", "-S", "true"],
                input=password + "\n",
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception:
            return False

    def get_password(self) -> str:
        return self.password_input.text()

    def reset_style(self):
        self.password_input.setStyleSheet(self.NORMAL_STYLE)
        self._attempts_left = 3
        self.ok_btn.setText("ok")
        self.ok_btn.setEnabled(True)
