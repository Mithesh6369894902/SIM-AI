import { useEffect, useMemo, useState } from "react";
import { Maximize2, RefreshCw, RotateCcw, Search, ZoomIn, ZoomOut } from "lucide-react";
import { api } from "../api/client";
import type { GraphNode, KnowledgeGraphData } from "../types";

const NODE_COLORS: Record<string, string> = {
  intention: "#6D28D9",
  content: "#A78BFA",
  concept: "#C4B5FD",
  requirement: "#B45309",
};

export function KnowledgeGraphPage() {
  const [data, setData] = useState<KnowledgeGraphData | null>(null);
  const [selectedNode, setSelectedNode] = useState<GraphNode | null>(null);
  const [filterType, setFilterType] = useState<string>("all");
  const [searchQuery, setSearchQuery] = useState("");
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [dragging, setDragging] = useState<{ x: number; y: number } | null>(null);

  const loadGraph = async () => {
    const res = await api.getKnowledgeGraph();
    setData(res);
  };

  useEffect(() => {
    loadGraph();
  }, []);

  const layout = useMemo(() => {
    if (!data) return { nodes: [], edges: [] };
    const q = searchQuery.trim().toLowerCase();
    const filteredNodes = data.nodes.filter((n) => {
      if (filterType !== "all" && n.type !== filterType) return false;
      if (q && !n.label.toLowerCase().includes(q)) return false;
      return true;
    });
    const nodeIds = new Set(filteredNodes.map((n) => n.id));
    const filteredEdges = data.edges.filter(
      (e) => nodeIds.has(e.source) && nodeIds.has(e.target)
    );

    const width = 820;
    const height = 480;
    const cx = width / 2;
    const cy = height / 2;

    const groups: Record<string, GraphNode[]> = {
      intention: [],
      content: [],
      requirement: [],
      concept: [],
    };
    filteredNodes.forEach((n) => {
      (groups[n.type] || groups.concept).push(n);
    });

    const positioned: Record<string, { x: number; y: number; node: GraphNode }> = {};
    const ringRadius: Record<string, number> = {
      intention: 65,
      requirement: 130,
      content: 180,
      concept: 220,
    };

    Object.entries(groups).forEach(([type, list]) => {
      const r = ringRadius[type] ?? 160;
      list.forEach((node, i) => {
        const angle = (2 * Math.PI * i) / Math.max(list.length, 1) - Math.PI / 2;
        positioned[node.id] = {
          x: cx + (list.length === 1 && type === "intention" ? 0 : r * Math.cos(angle)),
          y: cy + (list.length === 1 && type === "intention" ? 0 : r * Math.sin(angle)),
          node,
        };
      });
    });

    return {
      nodes: Object.values(positioned),
      edges: filteredEdges
        .map((e) => ({
          ...e,
          from: positioned[e.source],
          to: positioned[e.target],
        }))
        .filter((e) => e.from && e.to),
    };
  }, [data, filterType, searchQuery]);

  const connectedToSelected = useMemo(() => {
    const set = new Set<string>();
    if (!selectedNode) return set;
    set.add(selectedNode.id);
    for (const e of layout.edges) {
      if (e.source === selectedNode.id) set.add(e.target);
      if (e.target === selectedNode.id) set.add(e.source);
    }
    return set;
  }, [selectedNode, layout.edges]);

  const resetView = () => {
    setZoom(1);
    setPan({ x: 0, y: 0 });
  };

  return (
    <div className="p-6 max-w-6xl mx-auto space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-[#F1F5F9]">Knowledge Graph</h1>
          <p className="text-xs sm:text-sm text-slate-500 dark:text-[#94A3B8]">
            Interactive database-derived relationships across Intentions, Saved Content, Concepts, and Requirements.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="relative">
            <Search className="w-3.5 h-3.5 absolute left-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search nodes..."
              className="pl-8 pr-2.5 py-1.5 text-xs rounded-xl bg-white dark:bg-[var(--surface)] border border-slate-200 dark:border-slate-800 focus:outline-none focus:border-[#14B8A6]"
            />
          </div>
          <select
            aria-label="Filter node type"
            value={filterType}
            onChange={(e) => setFilterType(e.target.value)}
            className="text-xs px-3 py-1.5 rounded-xl bg-white dark:bg-[var(--surface)] border border-slate-200 dark:border-slate-800"
          >
            <option value="all">All Node Types</option>
            <option value="intention">Intentions</option>
            <option value="content">Saved Content</option>
            <option value="requirement">Requirements</option>
            <option value="concept">Concepts</option>
          </select>
          <button
            onClick={loadGraph}
            className="px-3 py-1.5 rounded-xl bg-[#14B8A6] hover:bg-[#5EEAD4] text-[#070D19] text-xs font-semibold inline-flex items-center gap-1.5"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {/* Legend & Zoom Controls */}
      <div className="flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex flex-wrap gap-4">
          {Object.entries(NODE_COLORS).map(([type, color]) => (
            <div key={type} className="flex items-center gap-1.5 capitalize text-slate-600 dark:text-[#94A3B8]">
              <span className="w-3 h-3 rounded-full" style={{ backgroundColor: color }} />
              <span>{type}</span>
            </div>
          ))}
        </div>
        <div className="flex items-center gap-1.5">
          <button
            onClick={() => setZoom((z) => Math.min(2.4, +(z + 0.2).toFixed(1)))}
            className="p-1.5 rounded-lg bg-white dark:bg-[var(--surface)] border border-slate-200 dark:border-slate-800"
            title="Zoom in"
            aria-label="Zoom in"
          >
            <ZoomIn className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={() => setZoom((z) => Math.max(0.5, +(z - 0.2).toFixed(1)))}
            className="p-1.5 rounded-lg bg-white dark:bg-[var(--surface)] border border-slate-200 dark:border-slate-800"
            title="Zoom out"
            aria-label="Zoom out"
          >
            <ZoomOut className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={resetView}
            className="px-2.5 py-1.5 rounded-lg bg-white dark:bg-[var(--surface)] border border-slate-200 dark:border-slate-800 inline-flex items-center gap-1 text-[11px]"
            title="Fit & Reset view"
          >
            <Maximize2 className="w-3 h-3" />
            <span>Fit</span>
          </button>
          <button
            onClick={() => {
              setSelectedNode(null);
              setSearchQuery("");
              setFilterType("all");
              resetView();
            }}
            className="px-2.5 py-1.5 rounded-lg bg-white dark:bg-[var(--surface)] border border-slate-200 dark:border-slate-800 inline-flex items-center gap-1 text-[11px]"
          >
            <RotateCcw className="w-3 h-3" />
            <span>Reset</span>
          </button>
        </div>
      </div>

      {!data || data.nodes.length === 0 ? (
        <div className="text-center py-16 text-sm text-slate-400 border border-dashed border-slate-300 dark:border-slate-800 rounded-2xl">
          No graph entities yet. Save content or create intentions in SIM Intelligence to populate the Knowledge Graph.
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          <div className="lg:col-span-2 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[var(--surface)] p-2 overflow-hidden">
            <svg
              viewBox="0 0 820 480"
              className="w-full h-[440px] cursor-grab active:cursor-grabbing select-none"
              onMouseDown={(e) => setDragging({ x: e.clientX - pan.x, y: e.clientY - pan.y })}
              onMouseMove={(e) => {
                if (dragging) setPan({ x: e.clientX - dragging.x, y: e.clientY - dragging.y });
              }}
              onMouseUp={() => setDragging(null)}
              onMouseLeave={() => setDragging(null)}
            >
              <g transform={`translate(${410 + pan.x}, ${240 + pan.y}) scale(${zoom}) translate(-410, -240)`}>
                {layout.edges.map((e, i) => {
                  const highlighted =
                    selectedNode && (e.source === selectedNode.id || e.target === selectedNode.id);
                  return (
                    <line
                      key={i}
                      x1={e.from.x}
                      y1={e.from.y}
                      x2={e.to.x}
                      y2={e.to.y}
                      stroke={highlighted ? "#14B8A6" : "rgba(148,163,184,0.28)"}
                      strokeWidth={highlighted ? 2.2 : 1.1}
                    />
                  );
                })}
                {layout.nodes.map(({ x, y, node }) => {
                  const color = NODE_COLORS[node.type] || "#94A3B8";
                  const isSelected = selectedNode?.id === node.id;
                  const dimmed = selectedNode && !connectedToSelected.has(node.id);
                  return (
                    <g
                      key={node.id}
                      onClick={(ev) => {
                        ev.stopPropagation();
                        setSelectedNode(node);
                      }}
                      className="cursor-pointer"
                      opacity={dimmed ? 0.28 : 0.95}
                    >
                      <circle
                        cx={x}
                        cy={y}
                        r={node.type === "intention" ? 13 : node.type === "content" ? 10 : 7}
                        fill={color}
                        stroke={isSelected ? "#FFFFFF" : "transparent"}
                        strokeWidth={2.5}
                      />
                      <text
                        x={x}
                        y={y + 19}
                        textAnchor="middle"
                        className="fill-slate-600 dark:fill-[#94A3B8] text-[10px]"
                      >
                        {node.label.slice(0, 18)}
                      </text>
                    </g>
                  );
                })}
              </g>
            </svg>
          </div>

          <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[var(--surface)] p-4 space-y-3">
            <h3 className="text-sm font-semibold text-slate-900 dark:text-[#F1F5F9]">Node Inspector</h3>
            {selectedNode ? (
              <div className="space-y-2 text-xs">
                <div>
                  <span className="text-[#94A3B8]">Type:</span>{" "}
                  <span className="capitalize font-semibold text-[#14B8A6]">{selectedNode.type}</span>
                </div>
                <div>
                  <span className="text-[#94A3B8]">Label:</span>{" "}
                  <span className="text-slate-800 dark:text-[#F1F5F9] font-medium">{selectedNode.label}</span>
                </div>
                {selectedNode.status && (
                  <div>
                    <span className="text-[#94A3B8]">Status:</span> {selectedNode.status}
                  </div>
                )}
                {selectedNode.platform && (
                  <div>
                    <span className="text-[#94A3B8]">Platform:</span> {selectedNode.platform}
                  </div>
                )}
                <div>
                  <span className="text-[#94A3B8]">Connected nodes:</span>{" "}
                  {Math.max(0, connectedToSelected.size - 1)}
                </div>
              </div>
            ) : (
              <p className="text-xs text-slate-400 dark:text-[#94A3B8]">
                Click any node to highlight its relationships, or drag to pan and zoom.
              </p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
