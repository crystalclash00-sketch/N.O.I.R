import React from "react";
import { MessageSquare, Calendar, BookOpen, Network, Sliders, Volume2 } from "lucide-react";

export type ActiveTab = "chat" | "agenda" | "study" | "swarm" | "voice" | "settings";

interface NavigationProps {
  activeTab: ActiveTab;
  onTabChange: (tab: ActiveTab) => void;
  online: boolean;
}

export const Navigation: React.FC<NavigationProps> = ({ activeTab, onTabChange, online }) => {
  const tabs = [
    { id: "chat", label: "Intelligence", icon: MessageSquare },
    { id: "agenda", label: "Secretary", icon: Calendar },
    { id: "study", label: "HSC Study", icon: BookOpen },
    { id: "swarm", label: "Task Swarm", icon: Network },
    { id: "voice", label: "Obsidian Voice", icon: Volume2 },
    { id: "settings", label: "Settings", icon: Sliders },
  ];

  return (
    <aside className="w-64 obsidian-glass border-r border-slate-800/80 flex flex-col justify-between p-4 h-full">
      <div>
        {/* Brand Header */}
        <div className="flex items-center space-x-3 px-3 py-4 mb-6">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-purple-600 via-indigo-600 to-cyan-400 p-[1.5px] shadow-obsidian-glow">
            <div className="w-full h-full bg-obsidian-950 rounded-[10px] flex items-center justify-center font-bold text-white tracking-widest text-sm">
              N
            </div>
          </div>
          <div>
            <h1 className="font-bold tracking-wider text-base text-slate-100 flex items-center">
              N.O.I.R.
              <span className="ml-2 text-[10px] px-1.5 py-0.5 rounded bg-purple-500/20 text-purple-300 font-mono">v1.0</span>
            </h1>
            <p className="text-[11px] text-slate-400">Autonomous Ecosystem</p>
          </div>
        </div>

        {/* Navigation Items */}
        <nav className="space-y-1">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => onTabChange(tab.id as ActiveTab)}
                className={`w-full flex items-center space-x-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all ${
                  isActive
                    ? "bg-purple-600/20 text-purple-200 border border-purple-500/40 shadow-sm"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/40"
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? "text-purple-400" : "text-slate-400"}`} />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </nav>
      </div>

      {/* System Status Indicator */}
      <div className="p-3 rounded-lg bg-obsidian-900/90 border border-slate-800/60 text-xs">
        <div className="flex items-center justify-between mb-1">
          <span className="text-slate-400">First-Party API</span>
          <span className="flex items-center space-x-1.5">
            <span className={`w-2 h-2 rounded-full ${online ? "bg-emerald-400 animate-pulse" : "bg-rose-500"}`} />
            <span className={`font-mono ${online ? "text-emerald-400" : "text-rose-400"}`}>
              {online ? "CONNECTED" : "OFFLINE"}
            </span>
          </span>
        </div>
        <p className="text-[10px] text-slate-500 font-mono">Obsidian Aura • Zero Paid AI</p>
      </div>
    </aside>
  );
};
