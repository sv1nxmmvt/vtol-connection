import subprocess
import json
import os
from typing import Optional

CONNECTION_NAME = "complex-network"


def get_config_path() -> str:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(base_dir, "..", "connection_config.json")
    return os.path.normpath(config_path)


def load_config() -> dict:
    config_path = get_config_path()
    try:
        with open(config_path, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def get_network_mask() -> int:
    config = load_config()
    return config.get("network_mask", 16)


def run_sudo_command(args: list[str], password: str, timeout: int = 5) -> bool:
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


def verify_sudo_password(password: str) -> bool:
    if not password:
        return False
    try:
        result = subprocess.run(
            ["sudo", "-S", "true"],
            input=password + "\n",
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except Exception:
        return False


def find_ethernet_interface() -> Optional[str]:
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


def get_active_connection_ip() -> Optional[str]:
    try:
        result = subprocess.run(
            ["nmcli", "-g", "ip4.address", "connection", "show", "--active", CONNECTION_NAME],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip().split('/')[0]
    except Exception:
        pass
    return None


def get_active_connection_mask() -> Optional[str]:
    try:
        result = subprocess.run(
            ["nmcli", "-g", "ip4.address", "connection", "show", "--active", CONNECTION_NAME],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0 and result.stdout.strip():
            parts = result.stdout.strip().split('/')
            if len(parts) > 1:
                return parts[1]
    except Exception:
        pass
    return None


def is_connection_active() -> bool:
    try:
        result = subprocess.run(
            ["nmcli", "-g", "NAME", "connection", "show", "--active"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0 and CONNECTION_NAME in result.stdout
    except Exception:
        return False


def connection_exists() -> bool:
    try:
        result = subprocess.run(
            ["nmcli", "-g", "NAME", "connection", "show"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0 and CONNECTION_NAME in result.stdout
    except Exception:
        return False


def is_network_configured_correctly(expected_ip: str) -> bool:
    if not is_connection_active():
        return False

    active_ip = get_active_connection_ip()
    if active_ip != expected_ip:
        return False

    expected_mask = str(get_network_mask())
    active_mask = get_active_connection_mask()
    if active_mask != expected_mask:
        return False

    return True


def activate_network(ip_value: str, password: str) -> bool:
    mask = get_network_mask()
    interface = find_ethernet_interface()
    if not interface:
        return True

    if connection_exists():
        if not run_sudo_command([
            "nmcli", "connection", "modify", CONNECTION_NAME,
            "ipv4.addresses", f"{ip_value}/{mask}",
            "ipv4.method", "manual"
        ], password):
            return False
    else:
        if not run_sudo_command([
            "nmcli", "connection", "add",
            "type", "ethernet",
            "con-name", CONNECTION_NAME,
            "ifname", interface,
            "ip4", f"{ip_value}/{mask}"
        ], password):
            return False

    if not run_sudo_command(["nmcli", "connection", "up", CONNECTION_NAME], password):
        return False

    return True
