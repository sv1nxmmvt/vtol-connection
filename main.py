import subprocess
import sys
import os
import json

from ui.network_utils import (
    get_config_path, load_config, CONNECTION_NAME,
    find_ethernet_interface, activate_network, is_network_configured_correctly
)

_sudo_password: str | None = None


def ensure_submodules():
    if not os.path.exists("modules/ardupilot/ArduPlane"):
        print("Git submodules не загружены. Инициализация...")
        subprocess.run(["git", "submodule", "update", "--init", "--recursive"], check=True)
        print("Submodules загружены.")


def ensure_venv():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    venv_dir = os.path.join(base_dir, ".lenv")
    venv_python = os.path.join(venv_dir, "bin", "python")
    requirements_path = os.path.join(base_dir, "requirements.txt")

    if not os.path.exists(venv_python):
        print("Виртуальное окружение не найдено. Создание...")
        subprocess.run([sys.executable, "-m", "venv", venv_dir], check=True)
        print("Виртуальное окружение создано.")

    print("Установка зависимостей...")
    subprocess.run([venv_python, "-m", "pip", "install", "-r", requirements_path], check=True)
    print("Зависимости установлены.")

    return venv_python


def ensure_config() -> tuple[str, dict]:
    default_config = {
        "simulation": False,
        "gcs_sn": "1234567",
        "uav_sn": "1234567",
        "network_mask": 16,
        "gcs_ip": "192.168.1.6",
        "tr_ip": "192.168.1.5",
        "uav_ip": "192.168.1.1",
        "gimbal_ip": "192.168.2.119",
        "jetson_ip": "192.168.1.3"
    }

    config_path = get_config_path()
    config = None
    is_valid = True

    try:
        with open(config_path, "r") as f:
            config = json.load(f)

        for key, value in default_config.items():
            if key not in config:
                config[key] = value
                is_valid = False
    except (FileNotFoundError, json.JSONDecodeError):
        config = default_config
        is_valid = False

    if not is_valid:
        with open(config_path, "w") as f:
            json.dump(config, f, indent=4)

    return config_path, config


def main():
    ensure_submodules()
    venv_python = ensure_venv()

    if sys.executable != venv_python:
        os.execv(venv_python, [venv_python] + sys.argv)

    from PyQt6.QtWidgets import QApplication
    from ui.window import MainWindow
    from ui.sudo_dialog import SudoDialog
    from PyQt6.QtWidgets import QDialog

    global _sudo_password

    app = QApplication(sys.argv)

    _, config = ensure_config()
    gcs_ip = config.get("gcs_ip", "")

    dialog = SudoDialog()
    if dialog.exec() != QDialog.DialogCode.Accepted:
        sys.exit(0)

    _sudo_password = dialog.get_password()

    if not is_network_configured_correctly(gcs_ip):
        if not activate_network(gcs_ip, _sudo_password):
            sys.exit(0)

    window = MainWindow(_sudo_password)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
