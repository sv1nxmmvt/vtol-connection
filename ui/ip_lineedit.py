from PyQt6.QtWidgets import QLineEdit
from PyQt6.QtCore import Qt


class IpLineEdit(QLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setPlaceholderText("192.168.000.000")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMaxLength(15)
        self.setStyleSheet("background-color: #505050; color: white;")

    def setText(self, text):
        super().setText(text)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete, Qt.Key.Key_Tab, Qt.Key.Key_Left, Qt.Key.Key_Right):
            super().keyPressEvent(event)
            return

        text = event.text()
        if not text.isdigit():
            return

        current = self.text()
        clean = current.replace(".", "")

        if len(clean) >= 12:
            return

        new = clean + text
        formatted = ".".join([new[i:i+3] for i in range(0, len(new), 3)])

        super().setText(formatted)
        self.setCursorPosition(len(formatted))
