from __future__ import annotations

import ipaddress
import platform
import re
import subprocess
from typing import Optional, Tuple


def _run(cmd: list[str]) -> str:
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return result.stdout.strip()


def _parse_hex_netmask(hex_mask: str) -> str:
    try:
        return str(ipaddress.IPv4Address(int(hex_mask, 16)))
    except Exception:
        return "255.255.255.0"


def detect_network() -> Tuple[Optional[str], Optional[str], Optional[str]]:
    system = platform.system().lower()
    if system == "darwin":
        return _detect_macos()
    if system == "linux":
        return _detect_linux()
    return None, None, None


def _detect_macos() -> Tuple[Optional[str], Optional[str], Optional[str]]:
    gateway = None
    interface = None
    subnet = None

    output = _run(["route", "-n", "get", "default"])
    for line in output.splitlines():
        if line.strip().startswith("gateway:"):
            gateway = line.split(":", 1)[1].strip()
        if line.strip().startswith("interface:"):
            interface = line.split(":", 1)[1].strip()

    if interface:
        ifconfig = _run(["ifconfig", interface])
        inet_match = re.search(r"inet\s+(\d+\.\d+\.\d+\.\d+)", ifconfig)
        netmask_match = re.search(r"netmask\s+(0x[0-9a-fA-F]+)", ifconfig)
        if inet_match:
            ip = inet_match.group(1)
            netmask = _parse_hex_netmask(netmask_match.group(1)) if netmask_match else "255.255.255.0"
            try:
                network = ipaddress.IPv4Network(f"{ip}/{netmask}", strict=False)
                subnet = str(network)
            except Exception:
                subnet = None

    return subnet, gateway, interface


def _detect_linux() -> Tuple[Optional[str], Optional[str], Optional[str]]:
    gateway = None
    interface = None
    subnet = None

    output = _run(["ip", "route", "show", "default"])
    match = re.search(r"default\s+via\s+(\S+)\s+dev\s+(\S+)", output)
    if match:
        gateway = match.group(1)
        interface = match.group(2)

    if interface:
        addr_output = _run(["ip", "-o", "-f", "inet", "addr", "show", interface])
        addr_match = re.search(r"inet\s+(\d+\.\d+\.\d+\.\d+\/\d+)", addr_output)
        if addr_match:
            try:
                network = ipaddress.IPv4Network(addr_match.group(1), strict=False)
                subnet = str(network)
            except Exception:
                subnet = None

    return subnet, gateway, interface
