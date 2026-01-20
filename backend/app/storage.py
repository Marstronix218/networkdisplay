from __future__ import annotations

import json
import threading
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional
from uuid import uuid4


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class Storage:
    def __init__(self, path: str) -> None:
        self.path = Path(path)
        self._lock = threading.Lock()
        self._state = {
            "devices": {},
            "events": [],
            "snapshots": [],
            "meta": {},
        }
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self._save()
            return
        try:
            data = json.loads(self.path.read_text())
            if isinstance(data, dict):
                self._state.update(data)
        except Exception:
            # If state is corrupted, keep in-memory defaults and overwrite on save.
            pass

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self._state, indent=2))

    def get_state(self) -> dict:
        with self._lock:
            return deepcopy(self._state)

    def update_from_scan(
        self,
        scanned_devices: List[Dict[str, Optional[str]]],
        gateway: Optional[str],
        subnet: Optional[str],
        interface: Optional[str],
    ) -> None:
        with self._lock:
            now = _now_iso()
            devices: Dict[str, dict] = self._state.get("devices", {})
            events: List[dict] = self._state.get("events", [])

            by_mac = {
                dev.get("mac").lower(): dev_id
                for dev_id, dev in devices.items()
                if dev.get("mac")
            }
            by_ip = {
                dev.get("ip"): dev_id
                for dev_id, dev in devices.items()
                if dev.get("ip")
            }

            seen_ids = set()

            for scanned in scanned_devices:
                ip = scanned.get("ip")
                mac = scanned.get("mac")
                hostname = scanned.get("hostname")
                vendor = scanned.get("vendor")
                mac_key = mac.lower() if mac else None

                dev_id: Optional[str] = None
                if mac_key and mac_key in by_mac:
                    dev_id = by_mac[mac_key]
                elif ip and ip in by_ip:
                    dev_id = by_ip[ip]

                if dev_id and dev_id in devices:
                    dev = devices[dev_id]
                    if mac and dev.get("mac") != mac:
                        events.append(
                            {
                                "id": str(uuid4()),
                                "type": "mac_changed",
                                "timestamp": now,
                                "device_id": dev_id,
                                "details": {"old": dev.get("mac"), "new": mac},
                            }
                        )
                        dev["mac"] = mac
                    if ip and dev.get("ip") != ip:
                        events.append(
                            {
                                "id": str(uuid4()),
                                "type": "ip_changed",
                                "timestamp": now,
                                "device_id": dev_id,
                                "details": {"old": dev.get("ip"), "new": ip},
                            }
                        )
                        dev["ip"] = ip
                    if hostname and dev.get("hostname") != hostname:
                        events.append(
                            {
                                "id": str(uuid4()),
                                "type": "hostname_changed",
                                "timestamp": now,
                                "device_id": dev_id,
                                "details": {
                                    "old": dev.get("hostname"),
                                    "new": hostname,
                                },
                            }
                        )
                        dev["hostname"] = hostname
                    if vendor and not dev.get("vendor"):
                        dev["vendor"] = vendor
                    dev["last_seen"] = now
                    dev["status"] = "online"
                    dev["last_change"] = now
                    seen_ids.add(dev_id)
                else:
                    if not ip:
                        continue
                    new_id = (mac_key or ip).lower()
                    devices[new_id] = {
                        "device_id": new_id,
                        "ip": ip,
                        "mac": mac,
                        "hostname": hostname,
                        "vendor": vendor,
                        "first_seen": now,
                        "last_seen": now,
                        "status": "online",
                        "last_change": now,
                    }
                    events.append(
                        {
                            "id": str(uuid4()),
                            "type": "device_added",
                            "timestamp": now,
                            "device_id": new_id,
                            "details": {"ip": ip, "mac": mac, "hostname": hostname},
                        }
                    )
                    seen_ids.add(new_id)

            for dev_id, dev in devices.items():
                if dev_id not in seen_ids and dev.get("status") != "offline":
                    dev["status"] = "offline"
                    dev["last_change"] = now
                    events.append(
                        {
                            "id": str(uuid4()),
                            "type": "device_offline",
                            "timestamp": now,
                            "device_id": dev_id,
                            "details": {"ip": dev.get("ip"), "mac": dev.get("mac")},
                        }
                    )

            self._state["devices"] = devices
            self._state["events"] = events[-1000:]
            self._state["snapshots"] = (
                self._state.get("snapshots", [])
                + [{"timestamp": now, "devices": list(devices.values())}]
            )[-200:]
            self._state["meta"] = {
                "gateway": gateway,
                "subnet": subnet,
                "interface": interface,
                "last_scan": now,
            }

            self._save()
