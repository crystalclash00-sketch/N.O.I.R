import React, { useState, useEffect } from "react";
import { Navigation, ActiveTab } from "./components/Navigation";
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
    const interval = setInterval(check, 10000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex h-screen w-screen bg-obsidian-950 text-slate-100 overflow-hidden font-sans">
      {/* Navigation Sidebar */}
      <Navigation activeTab={activeTab} onTabChange={setActiveTab} online={online} />

      {/* Main View Area */}
      <main className="flex-1 h-full overflow-hidden">
        {activeTab === "chat" && <ChatView />}
        {activeTab === "agenda" && <AgendaView />}
        {activeTab === "study" && <StudyView />}
        {activeTab === "swarm" && <SwarmView />}
        {activeTab === "voice" && <VoiceWidget />}
        {activeTab === "settings" && <SettingsView />}
      </main>
    </div>
  );
};

export default App;
