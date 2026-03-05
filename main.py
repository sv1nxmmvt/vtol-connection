import subprocess
import sys
import os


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


def main():
    ensure_submodules()
    venv_python = ensure_venv()

    if sys.executable != venv_python:
        os.execv(venv_python, [venv_python] + sys.argv)

    from PyQt6.QtWidgets import QApplication
    from ui.window import MainWindow

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
