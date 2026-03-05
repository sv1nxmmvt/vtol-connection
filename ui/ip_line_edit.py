from PyQt6.QtWidgets import QLineEdit
from PyQt6.QtCore import Qt, QRegularExpression
from PyQt6.QtGui import QRegularExpressionValidator


class IpLineEdit(QLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setPlaceholderText("192.168._._")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMaxLength(15)
        self.setStyleSheet("background-color: #505050; color: white;")
        
        # Разрешаем только цифры и точку
        regex = QRegularExpression(r"[0-9.]*")
        validator = QRegularExpressionValidator(regex)
        self.setValidator(validator)
