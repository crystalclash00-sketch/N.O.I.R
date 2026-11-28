import React, { useEffect, useState } from "react";
import { Activity, Bell, Command, Menu, X, Wifi, WifiOff } from "lucide-react";
import { Navigation, ActiveTab } from "./components/Navigation";
import { ChatView } from "./components/ChatView";
import { AgendaView } from "./components/AgendaView";
import { SwarmView } from "./components/SwarmView";
import { VoiceWidget } from "./components/VoiceWidget";
import { SettingsView } from "./components/SettingsView";
import { api } from "./api/client";

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<ActiveTab>("chat");
  const [online, setOnline] = useState(false);
  const [navOpen, setNavOpen] = useState(false);

  useEffect(() => {
    let alive = true;
    const check = async () => {
      try { await api.checkHealth(); if (alive) setOnline(true); }
      catch { if (alive) setOnline(false); }
    };
    check();
    const interval = window.setInterval(check, 20000);
    return () => { alive = false; window.clearInterval(interval); };
  }, []);

  const navigate = (tab: ActiveTab) => { setActiveTab(tab); setNavOpen(false); };
  const isHome = activeTab === "chat";
  const View = (() => {
    switch (activeTab) {
      case "agenda": return <AgendaView />;
      case "swarm": return <SwarmView />;
      case "voice": return <VoiceWidget />;
      case "settings": return <SettingsView />;
      default: return <ChatView online={online} />;
    }
  })();

  return (
    <div className="noir-shell">
      <header className="noir-topbar">
        <button className="brand-lockup" onClick={() => navigate("chat")} aria-label="N.O.I.R. home">
          <span className="brand-mark"><span>N</span></span>
          <span className="brand-name">N.O.I.R.<small>PERSONAL INTELLIGENCE</small></span>
        </button>
        <div className="topbar-right">
          <span className={`connection-state ${online ? "is-online" : "is-offline"}`}>
            <i />{online ? "SYSTEM CONNECTED" : "LOCAL SYSTEM"}
          </span>
          <button className="icon-button" title="Activity" onClick={() => navigate("swarm")}><Activity size={17}/></button>
          <button className="icon-button" title="Settings" onClick={() => navigate("settings")}><Command size={17}/></button>
          <button className="icon-button nav-trigger" title="Open navigation" onClick={() => setNavOpen(v => !v)}>{navOpen ? <X size={18}/> : <Menu size={18}/>}</button>
        </div>
      </header>

      {navOpen && <><button className="nav-scrim" aria-label="Close navigation" onClick={() => setNavOpen(false)}/><aside className="nav-drawer"><Navigation activeTab={activeTab} onTabChange={navigate} online={online}/></aside></>}

      <main className={`noir-main ${isHome ? "home-main" : "secondary-main"}`}>
        {View}
      </main>
      <footer className="noir-footer"><span><i className="footer-pulse"/> N.O.I.R. <b>·</b> Neural Orchestration, Intelligence & Response</span><span>PRIVATE INTELLIGENCE SYSTEM</span></footer>
    </div>
  );
};
export default App;
