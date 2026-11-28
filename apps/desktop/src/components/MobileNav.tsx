/**
 * MobileNav — Bottom navigation bar for N.O.I.R. on Android / small screens.
 * Provides thumb-friendly, full-width, icon-first tab navigation.
 */
import React from "react";
import { MessageSquare, Calendar, BookOpen, Network, Volume2, Sliders } from "lucide-react";
import { ActiveTab } from "./Navigation";

interface MobileNavProps {
  activeTab: ActiveTab;
  onTabChange: (tab: ActiveTab) => void;
}

const TABS: { id: ActiveTab; label: string; Icon: React.FC<{ className?: string }> }[] = [
  { id: "chat",     label: "Chat",    Icon: MessageSquare },
  { id: "agenda",   label: "Day",     Icon: Calendar },
  { id: "study",    label: "Study",   Icon: BookOpen },
  { id: "swarm",    label: "Swarm",   Icon: Network },
  { id: "voice",    label: "Voice",   Icon: Volume2 },
  { id: "settings", label: "Config",  Icon: Sliders },
];

export const MobileNav: React.FC<MobileNavProps> = ({ activeTab, onTabChange }) => {
  return (
    <nav
      className="
        w-full bg-obsidian-900/95 backdrop-blur border-t border-slate-800/80
        flex items-center justify-around
        px-1 pb-safe pt-1
      "
      style={{ paddingBottom: "max(0.5rem, env(safe-area-inset-bottom))" }}
    >
      {TABS.map(({ id, label, Icon }) => {
        const isActive = activeTab === id;
        return (
          <button
            key={id}
            onClick={() => onTabChange(id)}
            className={`
              flex flex-col items-center justify-center gap-0.5
              min-w-0 flex-1 py-2 px-1 rounded-xl transition-all
              ${isActive
                ? "text-purple-300 bg-purple-600/15"
                : "text-slate-500 hover:text-slate-300 active:bg-slate-800/40"
              }
            `}
          >
            <Icon className={`w-5 h-5 ${isActive ? "text-purple-400" : "text-slate-500"}`} />
            <span className={`text-[10px] font-medium leading-none ${isActive ? "text-purple-300" : "text-slate-500"}`}>
              {label}
            </span>
          </button>
        );
      })}
    </nav>
  );
};
