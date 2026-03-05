from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QLineEdit, QPushButton, QLabel
from PyQt6.QtCore import Qt
import sys


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("connection")
        self.setFixedSize(420, 90)

        self.expanded = False
        self.normal_height = 90
        self.expanded_height = 290

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        self.gcs_label = QLabel("GCS", central_widget)
        self.gcs_label.setGeometry(10, 15, 40, 20)

        self.uav_label = QLabel("UAV", central_widget)
        self.uav_label.setGeometry(10, 55, 40, 20)

        self.gcs_serisal_number = QLineEdit(central_widget)
        self.gcs_serisal_number.setPlaceholderText("serial number")
        self.gcs_serisal_number.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.gcs_serisal_number.setGeometry(50, 10, 200, 30)

        self.uav_serial_number = QLineEdit(central_widget)
        self.uav_serial_number.setPlaceholderText("serial number")
        self.uav_serial_number.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.uav_serial_number.setGeometry(50, 50, 200, 30)

        self.settings_btn = QPushButton("⚙️", central_widget)
        self.settings_btn.setGeometry(260, 10, 70, 70)
        self.settings_btn.clicked.connect(self.toggle_height)

        self.connect_btn = QPushButton("Connect", central_widget)
        self.connect_btn.setGeometry(340, 10, 70, 70)
        self.connect_btn.setFocus()

    def toggle_height(self):
        self.expanded = not self.expanded
        height = self.expanded_height if self.expanded else self.normal_height
        self.setFixedSize(420, height)
