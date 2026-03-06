from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QWidget)
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication


class SudoDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Изменение сетевых настроек")
        self.setFixedSize(350, 120)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)

        layout = QVBoxLayout(self)

        label = QLabel("Введите пароль администратора:")
        label.setWordWrap(True)
        layout.addWidget(label)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.returnPressed.connect(self.accept)
        layout.addWidget(self.password_input)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)

        self.ok_btn = QPushButton("OK")
        self.ok_btn.clicked.connect(self.accept)
        self.ok_btn.setDefault(True)
        btn_layout.addWidget(self.ok_btn)

        layout.addLayout(btn_layout)

    def get_password(self) -> str:
        return self.password_input.text()


def get_sudo_password() -> str | None:
    dialog = SudoDialog()
    if dialog.exec() == QDialog.DialogCode.Accepted:
        return dialog.get_password()
    return None
