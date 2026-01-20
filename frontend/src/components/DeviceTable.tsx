import { useMemo, useState } from "react";
import type { Device } from "../App";

interface Props {
  devices: Device[];
  selectedId: string | null;
  onSelect: (id: string | null) => void;
}

const sortOptions = [
  { value: "status", label: "Status" },
  { value: "last_seen", label: "Last Seen" },
  { value: "hostname", label: "Hostname" }
] as const;

type SortKey = (typeof sortOptions)[number]["value"];

const DeviceTable = ({ devices, selectedId, onSelect }: Props) => {
  const [query, setQuery] = useState("");
  const [sortKey, setSortKey] = useState<SortKey>("status");

  const filtered = useMemo(() => {
    const normalized = query.toLowerCase().trim();
    const list = normalized
      ? devices.filter((device) => {
          return (
            device.ip.toLowerCase().includes(normalized) ||
            (device.hostname || "").toLowerCase().includes(normalized) ||
            (device.mac || "").toLowerCase().includes(normalized)
          );
        })
      : devices;

    return [...list].sort((a, b) => {
      if (sortKey === "hostname") {
        return (a.hostname || "").localeCompare(b.hostname || "");
      }
      if (sortKey === "last_seen") {
        return new Date(b.last_seen).getTime() - new Date(a.last_seen).getTime();
      }
      if (sortKey === "status") {
        return a.status === b.status ? 0 : a.status === "online" ? -1 : 1;
      }
      return 0;
    });
  }, [devices, query, sortKey]);

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-3">
        <input
          className="w-full flex-1 rounded-md border border-slate-700 bg-slate-950/60 px-3 py-2 text-sm text-slate-200 placeholder:text-slate-500"
          placeholder="Search by hostname, IP, or MAC"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
        />
        <select
          className="rounded-md border border-slate-700 bg-slate-950/60 px-3 py-2 text-sm text-slate-200"
          value={sortKey}
          onChange={(event) => setSortKey(event.target.value as SortKey)}
        >
          {sortOptions.map((option) => (
            <option key={option.value} value={option.value}>
              Sort: {option.label}
            </option>
          ))}
        </select>
      </div>

      <div className="max-h-[320px] overflow-auto rounded-lg border border-slate-800">
        {filtered.length === 0 ? (
          <div className="p-4 text-center text-sm text-slate-400">No devices found.</div>
        ) : (
          <table className="w-full text-left text-sm">
            <thead className="sticky top-0 bg-slate-950/80 text-xs uppercase text-slate-400">
              <tr>
                <th className="px-3 py-2">Status</th>
                <th className="px-3 py-2">Hostname</th>
                <th className="px-3 py-2">IP</th>
                <th className="px-3 py-2">Last Seen</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((device) => (
                <tr
                  key={device.device_id}
                  className={`cursor-pointer border-b border-slate-800/80 transition hover:bg-slate-800/40 ${
                    selectedId === device.device_id ? "bg-slate-800/60" : ""
                  }`}
                  onClick={() => onSelect(device.device_id)}
                >
                  <td className="px-3 py-2">
                    <span
                      className={`inline-flex items-center gap-1 rounded-full px-2 py-1 text-xs ${
                        device.status === "online"
                          ? "bg-emerald-500/20 text-emerald-300"
                          : "bg-rose-500/20 text-rose-300"
                      }`}
                    >
                      {device.status}
                    </span>
                  </td>
                  <td className="px-3 py-2 text-slate-200">
                    {device.hostname || "—"}
                  </td>
                  <td className="px-3 py-2 text-slate-300">{device.ip}</td>
                  <td className="px-3 py-2 text-slate-400">
                    {new Date(device.last_seen).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};

export default DeviceTable;
