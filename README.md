# Local Network Intelligence Dashboard (MVP)

A lightweight LAN discovery dashboard for macOS/Linux. The backend scans your local subnet every 15 seconds, stores snapshots/events, and the React UI shows a topology graph, device table, and event timeline.

## Prerequisites

- Python 3.11
- Node.js 18+
- **nmap** (preferred scanner)
  - macOS: `brew install nmap`
  - Ubuntu/Debian: `sudo apt-get install nmap`
  - Fedora: `sudo dnf install nmap`

Optional fallback scanners:
- `arp-scan` (Linux) or the system ARP cache (`arp -a`) if `nmap` isn’t available.

> Note: Some MAC/vendor details may be unavailable without elevated permissions. The app will keep running and surface what it can discover.

## How to run

### Backend

```bash
make backend-install
make backend-run
```

Backend runs at http://localhost:8000

Environment variables:
- `SCAN_INTERVAL` (seconds, default 15)
- `DATA_PATH` (path to JSON storage file)

### Frontend

```bash
make frontend-install
make frontend-run
```

Frontend runs at http://localhost:5173 and proxies `/api` to the backend.

## Troubleshooting

- **No devices found**: Ensure your firewall allows ICMP/ping and that `nmap` is installed.
- **Missing MAC/vendor**: Some OS/network combos require elevated privileges for ARP/MAC resolution. Try running the backend with `sudo` if needed (not recommended unless required).
- **Permissions**: The app does not require admin rights by default. If a scan fails, it logs the error and continues.

## API Endpoints

- `GET /api/health`
- `GET /api/devices`
- `GET /api/snapshots/latest`
- `GET /api/events?limit=200`
- `GET /api/topology`

### Example responses

`GET /api/devices`
```json
[
  {
    "device_id": "aa:bb:cc:dd:ee:ff",
    "ip": "192.168.1.10",
    "mac": "aa:bb:cc:dd:ee:ff",
    "hostname": "laptop.local",
    "vendor": "Apple",
    "first_seen": "2026-01-20T01:02:03+00:00",
    "last_seen": "2026-01-20T01:03:03+00:00",
    "status": "online",
    "last_change": "2026-01-20T01:03:03+00:00"
  }
]
```

`GET /api/events?limit=3`
```json
[
  {
    "id": "5c3c3a12-5c1f-4f17-9ad0-6c3b2c8c3d89",
    "type": "device_added",
    "timestamp": "2026-01-20T01:02:03+00:00",
    "device_id": "aa:bb:cc:dd:ee:ff",
    "details": {"ip": "192.168.1.10", "mac": "aa:bb:cc:dd:ee:ff", "hostname": "laptop.local"}
  }
]
```

`GET /api/topology`
```json
{
  "nodes": [
    {"data": {"id": "gateway", "label": "Gateway/Router", "status": "online", "type": "gateway"}},
    {"data": {"id": "aa:bb:cc:dd:ee:ff", "label": "laptop.local", "status": "online", "type": "device"}}
  ],
  "edges": [
    {"data": {"id": "edge-aa:bb:cc:dd:ee:ff", "source": "gateway", "target": "aa:bb:cc:dd:ee:ff"}}
  ]
}
```

## Screenshot description (text)

A dark-themed dashboard with a top header. The left column shows a topology graph (nodes connected to a gateway) and a searchable, sortable device table below it. The right column shows a device detail card (selected node) and an event timeline with recent device changes.
