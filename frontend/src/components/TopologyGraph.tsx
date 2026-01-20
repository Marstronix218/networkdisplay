import CytoscapeComponent from "react-cytoscapejs";
import { useMemo } from "react";
import type { TopologyResponse } from "../App";

interface Props {
  topology: TopologyResponse;
  selectedId: string | null;
  onSelect: (id: string | null) => void;
}

const TopologyGraph = ({ topology, selectedId, onSelect }: Props) => {
  const elements = useMemo(() => {
    const nodes = topology.nodes.map((node) => ({
      ...node,
      classes: node.data.id === selectedId ? "selected" : ""
    }));
    return [...nodes, ...topology.edges];
  }, [topology, selectedId]);

  return (
    <div className="h-[420px] w-full overflow-hidden rounded-lg border border-slate-800 bg-slate-950/40">
      <CytoscapeComponent
        elements={elements}
        style={{ width: "100%", height: "100%" }}
        layout={{ name: "cose", padding: 20 }}
        stylesheet={[
          {
            selector: "node",
            style: {
              "background-color": "#38bdf8",
              label: "data(label)",
              color: "#e2e8f0",
              "font-size": "10px",
              "text-wrap": "wrap",
              "text-max-width": "100px",
              "text-valign": "bottom",
              "text-margin-y": 6,
              width: 30,
              height: 30
            }
          },
          {
            selector: 'node[status = "online"]',
            style: { "background-color": "#34d399" }
          },
          {
            selector: 'node[status = "offline"]',
            style: { "background-color": "#f87171", width: 22, height: 22 }
          },
          {
            selector: 'node[type = "gateway"]',
            style: { "background-color": "#fbbf24", width: 38, height: 38 }
          },
          {
            selector: "node.selected",
            style: { "border-width": 3, "border-color": "#38bdf8" }
          },
          {
            selector: "edge",
            style: {
              width: 1,
              "line-color": "#475569",
              "target-arrow-shape": "triangle",
              "target-arrow-color": "#475569",
              "curve-style": "bezier"
            }
          }
        ]}
        cy={(cy) => {
          cy.on("tap", "node", (event) => {
            const node = event.target;
            onSelect(node.id());
          });
          cy.on("tap", (event) => {
            if (event.target === cy) {
              onSelect(null);
            }
          });
        }}
      />
    </div>
  );
};

export default TopologyGraph;
