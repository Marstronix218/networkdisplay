import { useEffect, useMemo, useState } from "react";
import DeviceTable from "./components/DeviceTable";
import EventTimeline from "./components/EventTimeline";
import TopologyGraph from "./components/TopologyGraph";

export interface Device {
  device_id: string;
  ip: string;
  mac?: string | null;
  hostname?: string | null;
  vendor?: string | null;
  first_seen: string;
  last_seen: string;
  status: string;
  last_change: string;
}

export interface EventItem {
  id: string;
  type: string;
  timestamp: string;
  device_id?: string | null;
  details: Record<string, unknown>;
}

export interface TopologyResponse {
  nodes: Array<{ data: Record<string, string> }>;
  edges: Array<{ data: Record<string, string> }>;
}

const REFRESH_MS = 5000;

const App = () => {
  const [devices, setDevices] = useState<Device[]>([]);
  const [events, setEvents] = useState<EventItem[]>([]);
  const [topology, setTopology] = useState<TopologyResponse>({ nodes: [], edges: [] });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const selectedDevice = useMemo(
    () => devices.find((device) => device.device_id === selectedId) || null,
    [devices, selectedId]
  );

  useEffect(() => {
    let timer: number | undefined;

    const fetchAll = async () => {
      try {
        setError(null);
        const [devicesRes, eventsRes, topoRes] = await Promise.all([
          fetch("/api/devices"),
          fetch("/api/events?limit=200"),
          fetch("/api/topology")
        ]);

        if (!devicesRes.ok || !eventsRes.ok || !topoRes.ok) {
          throw new Error("Failed to fetch API data");
        }

        const devicesData = (await devicesRes.json()) as Device[];
        const eventsData = (await eventsRes.json()) as EventItem[];
        const topoData = (await topoRes.json()) as TopologyResponse;

        setDevices(devicesData);
        setEvents(eventsData);
        setTopology(topoData);
        setLoading(false);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unknown error");
        setLoading(false);
      }
    };

    fetchAll();
    timer = window.setInterval(fetchAll, REFRESH_MS);

    return () => {
      if (timer) {
        window.clearInterval(timer);
      }
    };
  }, []);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="border-b border-slate-800 bg-slate-900/80 px-6 py-4">
        <h1 className="text-2xl font-semibold">Local Network Intelligence Dashboard</h1>
        <p className="text-sm text-slate-400">
          Auto-refresh every {REFRESH_MS / 1000}s • {devices.length} devices tracked
        </p>
      </header>

      <main className="grid gap-6 px-6 py-6 lg:grid-cols-[1.4fr_1fr]">
        <section className="space-y-6">
          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="text-lg font-semibold">Topology Graph</h2>
              {loading && <span className="text-xs text-slate-400">Loading…</span>}
            </div>
            {error ? (
              <div className="rounded-lg border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-200">
                {error}
              </div>
            ) : topology.nodes.length === 0 ? (
              <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-6 text-center text-sm text-slate-400">
                Waiting for discovery results…
              </div>
            ) : (
              <TopologyGraph
                topology={topology}
                selectedId={selectedId}
                onSelect={setSelectedId}
              />
            )}
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
            <h2 className="mb-3 text-lg font-semibold">Device Table</h2>
            <DeviceTable devices={devices} onSelect={setSelectedId} selectedId={selectedId} />
          </div>
        </section>

        <section className="space-y-6">
          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
            <h2 className="mb-3 text-lg font-semibold">Selected Device</h2>
            {selectedDevice ? (
              <div className="space-y-2 text-sm text-slate-200">
                <div className="flex justify-between">
                  <span className="text-slate-400">Hostname</span>
                  <span>{selectedDevice.hostname || "—"}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">IP</span>
                  <span>{selectedDevice.ip}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">MAC</span>
                  <span>{selectedDevice.mac || "—"}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Status</span>
                  <span className={selectedDevice.status === "online" ? "text-emerald-300" : "text-rose-300"}>
                    {selectedDevice.status}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Last Seen</span>
                  <span>{new Date(selectedDevice.last_seen).toLocaleString()}</span>
                </div>
              </div>
            ) : (
              <p className="text-sm text-slate-400">Click a node or device row to view details.</p>
            )}
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
            <h2 className="mb-3 text-lg font-semibold">Event Timeline</h2>
            <EventTimeline events={events} />
          </div>
        </section>
      </main>
    </div>
  );
};

export default App;
