import subprocess
import sys
import os
import json

_sudo_password: str | None = None


def _get_sudo_password() -> str | None:
    global _sudo_password
    if _sudo_password is not None:
        return _sudo_password

    from PyQt6.QtWidgets import QApplication
    from ui.sudo_dialog import SudoDialog

    app = None
    if not QApplication.instance():
        app = QApplication(sys.argv)

    dialog = SudoDialog()
    if dialog.exec() == dialog.DialogCode.Accepted:
        _sudo_password = dialog.get_password()
        return _sudo_password

    return None


def _run_sudo_command(args: list[str], timeout: int = 5) -> bool:
    password = _get_sudo_password()
    if password is None:
        return False

    try:
        result = subprocess.run(
            ["sudo", "-S"] + args,
            input=password + "\n",
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return result.returncode == 0
    except Exception:
        return False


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


def ensure_config():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(base_dir, "connection_config.json")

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

    config = None
    try:
        with open(config_path, "r") as f:
            config = json.load(f)
        updated = False
        for key, value in default_config.items():
            if key not in config:
                config[key] = value
                updated = True
        if updated:
            with open(config_path, "w") as f:
                json.dump(config, f, indent=4)
    except (FileNotFoundError, json.JSONDecodeError):
        config = default_config
        with open(config_path, "w") as f:
            json.dump(default_config, f, indent=4)

    return config_path, config.get("gcs_ip", ""), config.get("network_mask", 16)


def _find_ethernet_interface() -> str | None:
    try:
        result = subprocess.run(
            ["ip", "-o", "link", "show"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode != 0:
            return None

        for line in result.stdout.splitlines():
            parts = line.split()
            if len(parts) >= 2:
                iface = parts[1].rstrip(':')
                if iface != 'lo' and not iface.startswith('wlan'):
                    return iface
    except Exception:
        pass
    return None


def _get_mask_from_config() -> int:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(base_dir, "connection_config.json")
    try:
        with open(config_path, "r") as f:
            config = json.load(f)
        return config.get("network_mask", 16)
    except (FileNotFoundError, json.JSONDecodeError):
        return 16


def activate_complex_network(ip_value: str):
    mask = _get_mask_from_config()
    interface = _find_ethernet_interface()
    if not interface:
        return

    CONNECTION_NAME = "complex-network"

    try:
        result = subprocess.run(
            ["nmcli", "-g", "NAME", "connection", "show"],
            capture_output=True,
            text=True,
            timeout=5
        )
        connection_exists = CONNECTION_NAME in result.stdout

        if connection_exists:
            result = subprocess.run(
                ["nmcli", "-g", "ip4.address", "connection", "show", "--active", CONNECTION_NAME],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                existing_ip = result.stdout.strip().split('/')[0]
                if existing_ip == ip_value:
                    return

            _run_sudo_command([
                "nmcli", "connection", "modify", CONNECTION_NAME,
                "ipv4.addresses", f"{ip_value}/{mask}",
                "ipv4.method", "manual"
            ])
        else:
            _run_sudo_command([
                "nmcli", "connection", "add",
                "type", "ethernet",
                "con-name", CONNECTION_NAME,
                "ifname", interface,
                "ip4", f"{ip_value}/{mask}"
            ])

        _run_sudo_command(["nmcli", "connection", "up", CONNECTION_NAME])
    except Exception:
        pass


def main():
    ensure_submodules()
    venv_python = ensure_venv()

    if sys.executable != venv_python:
        os.execv(venv_python, [venv_python] + sys.argv)

    from PyQt6.QtWidgets import QApplication
    from ui.window import MainWindow

    app = QApplication(sys.argv)

    config_path, gcs_ip, _ = ensure_config()
    activate_complex_network(gcs_ip)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
