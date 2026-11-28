import React, { useState, useEffect } from "react";
import { Navigation, ActiveTab } from "./components/Navigation";
import { MobileNav } from "./components/MobileNav";
import { ChatView } from "./components/ChatView";
import { AgendaView } from "./components/AgendaView";
import { StudyView } from "./components/StudyView";
import { SwarmView } from "./components/SwarmView";
import { VoiceWidget } from "./components/VoiceWidget";
import { SettingsView } from "./components/SettingsView";
import { api } from "./api/client";

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<ActiveTab>("chat");
  const [online, setOnline] = useState(false);

  useEffect(() => {
    const check = async () => {
      try {
        await api.checkHealth();
        setOnline(true);
      } catch {
        setOnline(false);
      }
    };
    check();
    const interval = setInterval(check, 15000);
    return () => clearInterval(interval);
  }, []);

  const ViewComponent = (() => {
    switch (activeTab) {
      case "chat":     return <ChatView />;
      case "agenda":   return <AgendaView />;
      case "study":    return <StudyView />;
      case "swarm":    return <SwarmView />;
      case "voice":    return <VoiceWidget />;
      case "settings": return <SettingsView />;
      default:         return <ChatView />;
    }
  })();

  return (
    <div className="flex h-[100dvh] w-screen bg-obsidian-950 text-slate-100 overflow-hidden font-sans">
      {/* Desktop sidebar — hidden on mobile */}
      <div className="hidden md:flex shrink-0">
        <Navigation activeTab={activeTab} onTabChange={setActiveTab} online={online} />
      </div>

      {/* Main content area */}
      <main className="flex-1 flex flex-col h-full overflow-hidden">
        {/* Mobile header — only visible on small screens */}
        <div className="flex md:hidden items-center justify-between px-4 py-3 border-b border-slate-800/80 bg-obsidian-900/90 backdrop-blur shrink-0">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-purple-600 via-indigo-600 to-cyan-400 p-[1.5px]">
              <div className="w-full h-full bg-obsidian-950 rounded-[7px] flex items-center justify-center font-bold text-white text-xs tracking-widest">
                N
              </div>
            </div>
            <div>
              <span className="font-bold tracking-wider text-sm text-slate-100">N.O.I.R.</span>
              <span className="ml-2 text-[9px] px-1.5 py-0.5 rounded bg-purple-500/20 text-purple-300 font-mono">v1.0</span>
            </div>
          </div>
          <div className="flex items-center gap-1.5">
            <span className={`w-2 h-2 rounded-full ${online ? "bg-emerald-400 animate-pulse" : "bg-rose-500"}`} />
            <span className={`text-[10px] font-mono ${online ? "text-emerald-400" : "text-rose-400"}`}>
              {online ? "ONLINE" : "OFFLINE"}
            </span>
          </div>
        </div>

        {/* View content */}
        <div className="flex-1 overflow-hidden">
          {ViewComponent}
        </div>

        {/* Mobile bottom navigation */}
        <div className="flex md:hidden shrink-0">
          <MobileNav activeTab={activeTab} onTabChange={setActiveTab} />
        </div>
      </main>
    </div>
  );
};

export default App;
