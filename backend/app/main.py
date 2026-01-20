from __future__ import annotations

import asyncio
import logging
import os
from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .discovery import scan_subnet
from .models import Device, Event, Snapshot
from .network_utils import detect_network
from .storage import Storage

logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s %(message)s")
logger = logging.getLogger("networkdashboard")

SCAN_INTERVAL = int(os.getenv("SCAN_INTERVAL", "15"))
DATA_PATH = os.getenv("DATA_PATH", os.path.join(os.path.dirname(__file__), "data", "state.json"))

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

storage = Storage(DATA_PATH)


async def scan_loop() -> None:
    while True:
        try:
            subnet, gateway, interface = detect_network()
            if subnet:
                logger.info("Scanning subnet %s on interface %s (gateway %s)", subnet, interface, gateway)
                devices = await asyncio.to_thread(scan_subnet, subnet)
                storage.update_from_scan(devices, gateway, subnet, interface)
            else:
                logger.warning("Unable to detect subnet/interface; skipping scan")
        except Exception as exc:
            logger.exception("Scan loop error: %s", exc)
        await asyncio.sleep(SCAN_INTERVAL)


@app.on_event("startup")
async def startup_event() -> None:
    asyncio.create_task(scan_loop())


@app.get("/api/health")
async def health() -> dict:
    return {"ok": True}


@app.get("/api/devices", response_model=List[Device])
async def get_devices() -> List[Device]:
    state = storage.get_state()
    devices = list(state.get("devices", {}).values())
    devices.sort(key=lambda d: (d.get("status") != "online", d.get("last_seen", "")), reverse=False)
    return devices


@app.get("/api/snapshots/latest", response_model=Snapshot)
async def latest_snapshot() -> Snapshot:
    state = storage.get_state()
    snapshots = state.get("snapshots", [])
    if not snapshots:
        return Snapshot(timestamp="", devices=[])
    latest = snapshots[-1]
    return Snapshot(timestamp=latest.get("timestamp", ""), devices=latest.get("devices", []))


@app.get("/api/events", response_model=List[Event])
async def get_events(limit: int = 200) -> List[Event]:
    state = storage.get_state()
    events = list(reversed(state.get("events", [])))
    return events[: max(1, min(limit, 1000))]


@app.get("/api/topology")
async def get_topology() -> dict:
    state = storage.get_state()
    devices = list(state.get("devices", {}).values())
    meta = state.get("meta", {})
    gateway = meta.get("gateway")

    nodes = []
    edges = []

    if gateway:
        nodes.append(
            {"data": {"id": "gateway", "label": "Gateway/Router", "status": "online", "type": "gateway"}}
        )

    for dev in devices:
        nodes.append(
            {
                "data": {
                    "id": dev.get("device_id"),
                    "label": dev.get("hostname") or dev.get("ip"),
                    "status": dev.get("status"),
                    "type": "device",
                    "ip": dev.get("ip"),
                    "mac": dev.get("mac"),
                }
            }
        )
        if gateway:
            edges.append(
                {
                    "data": {
                        "id": f"edge-{dev.get('device_id')}",
                        "source": "gateway",
                        "target": dev.get("device_id"),
                    }
                }
            )

    return {"nodes": nodes, "edges": edges}
