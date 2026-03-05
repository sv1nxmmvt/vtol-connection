from PyQt6.QtWidgets import QLineEdit
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIntValidator


class SerialNumberLineEdit(QLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setPlaceholderText("serial number")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setValidator(QIntValidator(0, 9999999))
        self.setMaxLength(7)
        self.setStyleSheet("background-color: #3a3a3a; color: white;")

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete, Qt.Key.Key_Tab, Qt.Key.Key_Left, Qt.Key.Key_Right):
            super().keyPressEvent(event)
            return

        text = event.text()
        if not text.isdigit():
            return

        if len(self.text()) >= 7:
            return

        super().keyPressEvent(event)
