"use client";
import cytoscape, { Core } from "cytoscape";
import { useEffect, useRef, useState } from "react";
import type { Graph } from "@/lib/api";

export default function GraphExplorer({ graph }: { graph: Graph }) {
  const host = useRef<HTMLDivElement>(null);
  const core = useRef<Core | null>(null);
  const [selected, setSelected] = useState<{ label: string; type: string; evidence_url?: string | null; as_of?: string | null } | null>(null);
  const [query, setQuery] = useState("");
  useEffect(() => {
    if (!host.current) return;
    const cy = cytoscape({ container: host.current,
      elements: [...graph.nodes.map((node) => ({ data: node })), ...graph.edges.map((edge) => ({ data: { ...edge, label: edge.type.replaceAll("_", " ") } }))],
      style: [
        { selector: "node", style: { "background-color": "#54616d", label: "data(label)", color: "#c8d1d8", "font-size": 10, "text-valign": "bottom", "text-margin-y": 7, width: 19, height: 19, "text-outline-width": 2, "text-outline-color": "#0d151c" } },
        { selector: 'node[type="Company"]', style: { "background-color": "#f7931a", width: 31, height: 31, color: "#f5f0e9", "font-weight": "bold" } },
        { selector: 'node[type="Bitcoin"]', style: { "background-color": "#f7931a", width: 44, height: 44, shape: "hexagon", "font-size": 12, color: "#f7931a" } },
        { selector: 'node[type="Treasury Event"]', style: { "background-color": "#20c997", width: 13, height: 13 } },
        { selector: "edge", style: { width: 1.4, "line-color": "#3e4d59", "target-arrow-color": "#3e4d59", "target-arrow-shape": "triangle", "curve-style": "bezier" } },
        { selector: ".highlight", style: { "line-color": "#f7931a", "target-arrow-color": "#f7931a", "background-color": "#f7931a", width: 3 } },
        { selector: ".dim", style: { opacity: .18 } },
      ],
      layout: { name: "cose", animate: false, padding: 60, nodeRepulsion: () => 180000, idealEdgeLength: () => 120 },
      minZoom: .3, maxZoom: 3,
    });
    core.current = cy;
    cy.on("tap", "node, edge", (event) => { const item = event.target.data(); setSelected({ label: item.label || item.type, type: item.type, evidence_url: item.evidence_url, as_of: item.as_of }); cy.elements().addClass("dim"); event.target.removeClass("dim").addClass("highlight"); event.target.connectedEdges().removeClass("dim").addClass("highlight"); event.target.neighborhood().removeClass("dim"); });
    cy.on("tap", (event) => { if (event.target === cy) { cy.elements().removeClass("dim highlight"); setSelected(null); } });
    return () => { cy.destroy(); core.current = null; };
  }, [graph]);
  useEffect(() => {
    const cy = core.current; if (!cy) return;
    cy.elements().removeClass("dim highlight");
    if (!query.trim()) return;
    const matches = cy.nodes().filter((node) => String(node.data("label")).toLowerCase().includes(query.toLowerCase()));
    if (matches.length) { cy.elements().addClass("dim"); matches.removeClass("dim").addClass("highlight"); matches.connectedEdges().removeClass("dim"); cy.animate({ center: { eles: matches }, zoom: 1.2 }, { duration: 250 }); }
  }, [query]);
  return <><div className="panel-body flex-between"><input className="input" aria-label="Search graph nodes" placeholder="Search graph nodes" value={query} onChange={(e) => setQuery(e.target.value)} /><button className="btn secondary" onClick={() => { const blob = new Blob([JSON.stringify(graph, null, 2)], { type: "application/json" }); const url = URL.createObjectURL(blob); const a = document.createElement("a"); a.href = url; a.download = "treasury-graph.json"; a.click(); URL.revokeObjectURL(url); }}>Export JSON</button></div><div className="graph-wrap" ref={host} role="img" aria-label="Interactive evidence graph" /><div className="graph-detail">{selected ? <><strong>{selected.label}</strong> <span className="tag">{selected.type}</span>{selected.as_of && <p className="muted">As of {selected.as_of}</p>}{selected.evidence_url && <p><a className="source-link" href={selected.evidence_url} target="_blank" rel="noreferrer">View evidence ↗</a></p>}</> : <span className="muted">Select a node or relation to inspect it. Scroll to zoom; drag to pan.</span>}</div></>;
}
