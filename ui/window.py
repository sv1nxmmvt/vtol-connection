from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QLineEdit, QPushButton, QLabel
from PyQt6.QtCore import Qt, QRegularExpression
from PyQt6.QtGui import QIntValidator, QRegularExpressionValidator
import json
import os


class IpLineEdit(QLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setPlaceholderText("192.168.000.000")
        self.setMaxLength(15)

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


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("connection")
        self.setFixedSize(420, 90)

        self.expanded = False
        self.normal_height = 90
        self.expanded_height = 370

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # sn block

        self.gcs_label = QLabel("GCS", central_widget)
        self.gcs_label.setGeometry(10, 15, 40, 20)

        self.uav_label = QLabel("UAV", central_widget)
        self.uav_label.setGeometry(10, 55, 40, 20)

        self.gcs_serisal_number = QLineEdit(central_widget)
        self.gcs_serisal_number.setPlaceholderText("serial number")
        self.gcs_serisal_number.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.gcs_serisal_number.setValidator(QIntValidator(0, 9999999))
        self.gcs_serisal_number.setMaxLength(7)
        self.gcs_serisal_number.setStyleSheet("background-color: #3a3a3a; color: white;")
        self.gcs_serisal_number.setGeometry(50, 10, 200, 30)

        self.uav_serial_number = QLineEdit(central_widget)
        self.uav_serial_number.setPlaceholderText("serial number")
        self.uav_serial_number.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.uav_serial_number.setValidator(QIntValidator(0, 9999999))
        self.uav_serial_number.setMaxLength(7)
        self.uav_serial_number.setStyleSheet("background-color: #3a3a3a; color: white;")
        self.uav_serial_number.setGeometry(50, 50, 200, 30)

        self.settings_btn = QPushButton("⚙️", central_widget)
        self.settings_btn.setGeometry(260, 10, 70, 70)
        self.settings_btn.clicked.connect(self.toggle_height)

        self.connect_btn = QPushButton("Connect", central_widget)
        self.connect_btn.setGeometry(340, 10, 70, 70)
        self.connect_btn.setFocus()

        # ip block

        self.separator = QLabel(central_widget)
        self.separator.setStyleSheet("background-color: #cccccc;")
        self.separator.setGeometry(10, 90, 400, 10)


        self.gcs_label = QLabel("GCS", central_widget)
        self.gcs_label.setGeometry(200, 110, 40, 20)

        self.uav_label = QLabel("UAV", central_widget)
        self.uav_label.setGeometry(200, 220, 40, 20)


        self.gcs_ip_label = QLabel("gcs ip:", central_widget)
        self.gcs_ip_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.gcs_ip_label.setGeometry(60, 145, 60, 20)

        self.tr_ip_label = QLabel("tr ip:", central_widget)
        self.tr_ip_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.tr_ip_label.setGeometry(60, 185, 60, 20)

        self.uav_ip_label = QLabel("uav ip:", central_widget)
        self.uav_ip_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.uav_ip_label.setGeometry(60, 255, 60, 20)

        self.gimbal_ip_label = QLabel("gimbal ip:", central_widget)
        self.gimbal_ip_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.gimbal_ip_label.setGeometry(60, 295, 60, 20)

        self.jetson_ip_label = QLabel("jetson ip:", central_widget)
        self.jetson_ip_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.jetson_ip_label.setGeometry(60, 335, 60, 20)


        self.gcs_ip = IpLineEdit(central_widget)
        self.gcs_ip.setReadOnly(True)
        self.gcs_ip.setStyleSheet("background-color: #505050; color: white;")
        self.gcs_ip.setGeometry(130, 140, 120, 30)

        self.tr_ip = IpLineEdit(central_widget)
        self.tr_ip.setReadOnly(True)
        self.tr_ip.setStyleSheet("background-color: #505050; color: white;")
        self.tr_ip.setGeometry(130, 180, 120, 30)

        self.uav_ip = IpLineEdit(central_widget)
        self.uav_ip.setReadOnly(True)
        self.uav_ip.setStyleSheet("background-color: #505050; color: white;")
        self.uav_ip.setGeometry(130, 250, 120, 30)

        self.gimbal_ip = IpLineEdit(central_widget)
        self.gimbal_ip.setReadOnly(True)
        self.gimbal_ip.setStyleSheet("background-color: #505050; color: white;")
        self.gimbal_ip.setGeometry(130, 290, 120, 30)

        self.jetson_ip = IpLineEdit(central_widget)
        self.jetson_ip.setReadOnly(True)
        self.jetson_ip.setStyleSheet("background-color: #505050; color: white;")
        self.jetson_ip.setGeometry(130, 330, 120, 30)


        self.gcs_ip_lock_btn = QPushButton("unlock", central_widget)
        self.gcs_ip_lock_btn.setGeometry(260, 140, 70, 30)
        self.gcs_ip_lock_btn.clicked.connect(lambda: self.toggle_ip_lock(self.gcs_ip, self.gcs_ip_lock_btn))

        self.tr_ip_lock_btn = QPushButton("unlock", central_widget)
        self.tr_ip_lock_btn.setGeometry(260, 180, 70, 30)
        self.tr_ip_lock_btn.clicked.connect(lambda: self.toggle_ip_lock(self.tr_ip, self.tr_ip_lock_btn))

        self.uav_ip_lock_btn = QPushButton("unlock", central_widget)
        self.uav_ip_lock_btn.setGeometry(260, 250, 70, 30)
        self.uav_ip_lock_btn.clicked.connect(lambda: self.toggle_ip_lock(self.uav_ip, self.uav_ip_lock_btn))

        self.gimbal_ip_lock_btn = QPushButton("unlock", central_widget)
        self.gimbal_ip_lock_btn.setGeometry(260, 290, 70, 30)
        self.gimbal_ip_lock_btn.clicked.connect(lambda: self.toggle_ip_lock(self.gimbal_ip, self.gimbal_ip_lock_btn))

        self.jetson_ip_lock_btn = QPushButton("unlock", central_widget)
        self.jetson_ip_lock_btn.setGeometry(260, 330, 70, 30)
        self.jetson_ip_lock_btn.clicked.connect(lambda: self.toggle_ip_lock(self.jetson_ip, self.jetson_ip_lock_btn))

        self.load_config()


    def toggle_ip_lock(self, ip_line, lock_btn):
        if ip_line.isReadOnly():
            ip_line.setReadOnly(False)
            ip_line.setStyleSheet("background-color: #3a3a3a; color: white;")
            lock_btn.setText("lock")
        else:
            ip_line.setReadOnly(True)
            ip_line.setStyleSheet("background-color: #505050; color: white;")
            lock_btn.setText("unlock")


    def load_config(self):
        config_path = os.path.join(os.path.dirname(__file__), "..", "connection_config.json")
        config_path = os.path.normpath(config_path)
        
        try:
            with open(config_path, "r") as f:
                config = json.load(f)
            
            self.gcs_serisal_number.setText(str(config.get("gcs_sn", "")))
            self.uav_serial_number.setText(str(config.get("uav_sn", "")))
            self.gcs_ip.setText(config.get("gcs_ip", ""))
            self.tr_ip.setText(config.get("tr_ip", ""))
            self.uav_ip.setText(config.get("uav_ip", ""))
            self.gimbal_ip.setText(config.get("gimbal_ip", ""))
            self.jetson_ip.setText(config.get("jetson_ip", ""))
        except (FileNotFoundError, json.JSONDecodeError):
            pass


    def toggle_height(self):
        self.expanded = not self.expanded
        height = self.expanded_height if self.expanded else self.normal_height
        self.setFixedSize(420, height)
