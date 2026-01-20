from __future__ import annotations

import logging
import re
import shutil
import subprocess
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


def scan_subnet(subnet: str) -> List[Dict[str, Optional[str]]]:
    if shutil.which("nmap"):
        return _scan_with_nmap(subnet)
    if shutil.which("arp-scan"):
        return _scan_with_arpscan(subnet)
    return _scan_with_arp_cache()


def _scan_with_nmap(subnet: str) -> List[Dict[str, Optional[str]]]:
    cmd = ["nmap", "-sn", subnet]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        logger.warning("nmap scan failed: %s", result.stderr.strip())
        return []

    devices: List[Dict[str, Optional[str]]] = []
    current: Dict[str, Optional[str]] = {}
    for line in result.stdout.splitlines():
        line = line.strip()
        if line.startswith("Nmap scan report for"):
            if current.get("ip"):
                devices.append(current)
            current = {"ip": None, "mac": None, "hostname": None, "vendor": None}
            report = line.replace("Nmap scan report for", "").strip()
            match = re.match(r"(.+) \((\d+\.\d+\.\d+\.\d+)\)", report)
            if match:
                current["hostname"] = match.group(1)
                current["ip"] = match.group(2)
            else:
                current["ip"] = report
        elif line.startswith("MAC Address:"):
            mac_match = re.match(r"MAC Address:\s+([0-9A-Fa-f:]{17})\s*(\((.+)\))?", line)
            if mac_match:
                current["mac"] = mac_match.group(1).lower()
                if mac_match.group(3):
                    current["vendor"] = mac_match.group(3)

    if current.get("ip"):
        devices.append(current)
    return devices


def _scan_with_arpscan(subnet: str) -> List[Dict[str, Optional[str]]]:
    cmd = ["arp-scan", "--localnet"]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        logger.warning("arp-scan failed: %s", result.stderr.strip())
        return []

    devices = []
    for line in result.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 2 and re.match(r"\d+\.\d+\.\d+\.\d+", parts[0]):
            devices.append(
                {
                    "ip": parts[0],
                    "mac": parts[1].lower(),
                    "hostname": None,
                    "vendor": " ".join(parts[2:]) if len(parts) > 2 else None,
                }
            )
    return devices


def _scan_with_arp_cache() -> List[Dict[str, Optional[str]]]:
    cmd = ["arp", "-a"]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        logger.warning("arp -a failed: %s", result.stderr.strip())
        return []

    devices = []
    for line in result.stdout.splitlines():
        match = re.search(r"\((\d+\.\d+\.\d+\.\d+)\)\s+at\s+([0-9A-Fa-f:]{17})", line)
        if match:
            hostname_match = re.match(r"(\S+)", line)
            devices.append(
                {
                    "ip": match.group(1),
                    "mac": match.group(2).lower(),
                    "hostname": hostname_match.group(1) if hostname_match else None,
                    "vendor": None,
                }
            )
    return devices
