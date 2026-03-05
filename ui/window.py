from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QLineEdit, QPushButton, QLabel
from PyQt6.QtCore import Qt


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("connection")
        self.setFixedSize(420, 90)

        self.expanded = False
        self.normal_height = 90
        self.expanded_height = 380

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


        self.gcs_ip = QLineEdit(central_widget)
        self.gcs_ip.setGeometry(130, 140, 120, 30)

        self.tr_ip = QLineEdit(central_widget)
        self.tr_ip.setGeometry(130, 180, 120, 30)

        self.uav_ip = QLineEdit(central_widget)
        self.uav_ip.setGeometry(130, 250, 120, 30)

        self.gimbal_ip = QLineEdit(central_widget)
        self.gimbal_ip.setGeometry(130, 290, 120, 30)

        self.jetson_ip = QLineEdit(central_widget)
        self.jetson_ip.setGeometry(130, 330, 120, 30)


        self.gcs_ip_lock_btn = QPushButton("lock", central_widget)
        self.gcs_ip_lock_btn.setGeometry(260, 140, 70, 30)

        self.tr_ip_lock_btn = QPushButton("lock", central_widget)
        self.tr_ip_lock_btn.setGeometry(260, 180, 70, 30)

        self.uav_ip_lock_btn = QPushButton("lock", central_widget)
        self.uav_ip_lock_btn.setGeometry(260, 250, 70, 30)

        self.gimbal_ip_lock_btn = QPushButton("lock", central_widget)
        self.gimbal_ip_lock_btn.setGeometry(260, 290, 70, 30)

        self.jetson_ip_lock_btn = QPushButton("lock", central_widget)
        self.jetson_ip_lock_btn.setGeometry(260, 330, 70, 30)


    def toggle_height(self):
        self.expanded = not self.expanded
        height = self.expanded_height if self.expanded else self.normal_height
        self.setFixedSize(420, height)
