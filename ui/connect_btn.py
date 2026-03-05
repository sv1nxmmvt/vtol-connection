from PyQt6.QtWidgets import QPushButton


class ConnectButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__("Connect", parent)
        self.setFixedSize(70, 70)
        self.setFocus()
