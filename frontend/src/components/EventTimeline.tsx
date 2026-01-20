import type { EventItem } from "../App";

interface Props {
  events: EventItem[];
}

const labelMap: Record<string, string> = {
  device_added: "Device added",
  device_offline: "Device offline",
  ip_changed: "IP changed",
  mac_changed: "MAC changed",
  hostname_changed: "Hostname changed"
};

const EventTimeline = ({ events }: Props) => {
  if (events.length === 0) {
    return <div className="text-sm text-slate-400">No events yet.</div>;
  }

  return (
    <div className="max-h-[520px] space-y-3 overflow-auto pr-2">
      {events.map((event) => (
        <div
          key={event.id}
          className="rounded-lg border border-slate-800 bg-slate-950/40 p-3 text-sm"
        >
          <div className="flex items-center justify-between">
            <span className="font-semibold text-slate-200">
              {labelMap[event.type] || event.type}
            </span>
            <span className="text-xs text-slate-500">
              {new Date(event.timestamp).toLocaleString()}
            </span>
          </div>
          {event.device_id && (
            <div className="mt-2 text-xs text-slate-400">Device: {event.device_id}</div>
          )}
          <pre className="mt-2 whitespace-pre-wrap text-xs text-slate-500">
            {JSON.stringify(event.details, null, 2)}
          </pre>
        </div>
      ))}
    </div>
  );
};

export default EventTimeline;
