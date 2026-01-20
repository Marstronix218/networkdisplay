from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel


class Device(BaseModel):
    device_id: str
    ip: str
    mac: Optional[str] = None
    hostname: Optional[str] = None
    vendor: Optional[str] = None
    first_seen: str
    last_seen: str
    status: str
    last_change: str


class Event(BaseModel):
    id: str
    type: str
    timestamp: str
    device_id: Optional[str] = None
    details: dict


class Snapshot(BaseModel):
    timestamp: str
    devices: List[Device]


class TopologyNode(BaseModel):
    id: str
    label: str
    status: Optional[str] = None
    node_type: str


class TopologyEdge(BaseModel):
    id: str
    source: str
    target: str
