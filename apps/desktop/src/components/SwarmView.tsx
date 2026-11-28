import React from "react";
import { Network, CheckCircle, Cpu } from "lucide-react";

export const SwarmView: React.FC = () => {
  const agents = [
    { id: "orchestrator", name: "Main Orchestrator", role: "Master Coordinator", status: "Active" },
    { id: "planner", name: "Planner Agent", role: "DAG Task Decomposition", status: "Active" },
    { id: "researcher", name: "Research Agent", role: "Knowledge Retrieval", status: "Standby" },
    { id: "coder", name: "Coding Agent", role: "Software Engineer", status: "Standby" },
    { id: "architect", name: "Software Architect", role: "System Topologies", status: "Standby" },
    { id: "qa", name: "QA Agent", role: "Verification & Audit", status: "Standby" },
  ];

  return (
    <div className="h-full bg-obsidian-950 p-6 overflow-y-auto space-y-6">
      <div>
        <h2 className="text-lg font-bold text-slate-100">Autonomous Swarm & Master-of-Experts</h2>
        <p className="text-xs text-slate-400">Directed Acyclic Graph (DAG) Scheduler • Concurrency Guarded (Max: 2)</p>
      </div>

      {/* Swarm Roster */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
        {agents.map((a) => (
          <div key={a.id} className="obsidian-glass p-4 rounded-xl border border-slate-800 space-y-2">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <Cpu className="w-4 h-4 text-purple-400" />
                <h4 className="text-sm font-bold text-slate-100">{a.name}</h4>
              </div>
              <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-300 font-mono border border-emerald-500/20">
                {a.status}
              </span>
            </div>
            <p className="text-xs text-slate-400">{a.role}</p>
            <div className="text-[10px] text-slate-500 font-mono">Agent ID: {a.id}</div>
          </div>
        ))}
      </div>

      {/* DAG Pipeline Diagram Container */}
      <div className="obsidian-glass rounded-xl p-5 border border-purple-500/20 space-y-3">
        <h3 className="text-sm font-semibold text-slate-200 flex items-center space-x-2">
          <Network className="w-4 h-4 text-purple-400" />
          <span>Execution DAG Pipeline Topology</span>
        </h3>
        <div className="flex items-center space-x-3 text-xs overflow-x-auto py-4 font-mono text-slate-300">
          <span className="px-3 py-1.5 rounded-lg bg-obsidian-900 border border-purple-500/40 text-purple-200">
            1. Research
          </span>
          <span className="text-slate-600">➔</span>
          <span className="px-3 py-1.5 rounded-lg bg-obsidian-900 border border-purple-500/40 text-purple-200">
            2. Architecture
          </span>
          <span className="text-slate-600">➔</span>
          <span className="px-3 py-1.5 rounded-lg bg-obsidian-900 border border-purple-500/40 text-purple-200">
            3. Implementation
          </span>
          <span className="text-slate-600">➔</span>
          <span className="px-3 py-1.5 rounded-lg bg-obsidian-900 border border-emerald-500/40 text-emerald-200">
            4. QA Audit
          </span>
        </div>
      </div>
    </div>
  );
};
