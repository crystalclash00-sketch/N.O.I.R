import React from "react";
import { BrainCircuit, CalendarDays, Network, SlidersHorizontal, Volume2, Home } from "lucide-react";

export type ActiveTab = "chat" | "agenda" | "swarm" | "voice" | "settings";
interface NavigationProps { activeTab: ActiveTab; onTabChange: (tab: ActiveTab) => void; online: boolean; }

const tabs = [
  { id: "chat" as const, label: "Intelligence", detail: "Talk to N.O.I.R.", icon: Home },
  { id: "agenda" as const, label: "Secretary", detail: "Plans & reminders", icon: CalendarDays },
  { id: "swarm" as const, label: "Operations", detail: "Agent activity", icon: Network },
  { id: "voice" as const, label: "Voice", detail: "Speech interface", icon: Volume2 },
  { id: "settings" as const, label: "Preferences", detail: "System controls", icon: SlidersHorizontal },
];

export const Navigation: React.FC<NavigationProps> = ({ activeTab, onTabChange, online }) => (
  <div className="drawer-content">
    <div className="drawer-heading">NAVIGATION <span>01 — 05</span></div>
    <nav className="drawer-links">
      {tabs.map(({id,label,detail,icon:Icon}) => (
        <button key={id} className={`drawer-link ${activeTab === id ? "active" : ""}`} onClick={() => onTabChange(id)}>
          <Icon size={18}/><span><b>{label}</b><small>{detail}</small></span>
        </button>
      ))}
    </nav>
    <div className="drawer-status"><span className={online ? "status-dot online" : "status-dot"}/><span><b>{online ? "Connected" : "Local mode"}</b><small>{online ? "N.O.I.R. services responding" : "Waiting for local services"}</small></span></div>
  </div>
);
