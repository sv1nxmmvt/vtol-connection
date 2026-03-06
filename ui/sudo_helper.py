import subprocess
import sys

_sudo_password: str | None = None


def get_sudo_password() -> str | None:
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


def run_sudo_command(args: list[str], capture_output: bool = True, timeout: int = 30) -> subprocess.CompletedProcess | None:
    password = get_sudo_password()
    if password is None:
        return None

    cmd = ["sudo", "-S"] + args
    try:
        result = subprocess.run(
            cmd,
            input=password + "\n",
            capture_output=capture_output,
            text=True,
            timeout=timeout
        )
        return result
    except Exception:
        return None
