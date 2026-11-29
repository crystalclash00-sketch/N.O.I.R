import React, { useEffect, useState } from "react";
import { Activity, Command, Menu, X } from "lucide-react";
import { Navigation, ActiveTab } from "./components/Navigation";
import { MobileNav } from "./components/MobileNav";
import { ChatView } from "./components/ChatView";
import { AgendaView } from "./components/AgendaView";
import { SwarmView } from "./components/SwarmView";
import { VoiceWidget } from "./components/VoiceWidget";
import { SettingsView } from "./components/SettingsView";
import { api } from "./api/client";
export const App: React.FC = () => {
 const [activeTab,setActiveTab]=useState<ActiveTab>("chat"),[online,setOnline]=useState(false),[navOpen,setNavOpen]=useState(false);
 useEffect(()=>{let mounted=true;const check=async()=>{try{await api.checkHealth();if(mounted)setOnline(true);}catch{if(mounted)setOnline(false);}};void check();const timer=window.setInterval(check,2500);return()=>{mounted=false;window.clearInterval(timer);};},[]);
 const navigate=(tab:ActiveTab)=>{setActiveTab(tab);setNavOpen(false);};
 const content=(()=>{switch(activeTab){case "agenda":return <AgendaView/>;case "swarm":return <SwarmView/>;case "voice":return <VoiceWidget/>;case "settings":return <SettingsView/>;default:return <ChatView online={online}/>;}})();
 return <div className="noir-shell"><header className="noir-topbar"><button className="brand-lockup" onClick={()=>navigate("chat")} aria-label="N.O.I.R. home"><img className="brand-logo" src="/noir-logo.svg" alt="N.O.I.R. logo"/><span className="brand-name">N.O.I.R.<small>PERSONAL INTELLIGENCE</small></span></button><div className="topbar-right"><span className={`connection-state ${online?"is-online":"is-offline"}`}><i/>{online?"NEURAL LINK ACTIVE":"BACKEND LINKING"}</span><button className="icon-button" title="Agent activity" onClick={()=>navigate("swarm")}><Activity size={17}/></button><button className="icon-button" title="Settings" onClick={()=>navigate("settings")}><Command size={17}/></button><button className="icon-button desktop-nav-toggle" title="Navigation" aria-expanded={navOpen} onClick={()=>setNavOpen(v=>!v)}>{navOpen?<X size={18}/>:<Menu size={18}/>}</button></div></header>{navOpen&&<><button className="nav-scrim" aria-label="Close navigation" onClick={()=>setNavOpen(false)}/><aside className="nav-drawer"><Navigation activeTab={activeTab} onTabChange={navigate} online={online}/></aside></>}<main className="noir-main">{content}</main><MobileNav activeTab={activeTab} onTabChange={navigate}/><footer className="noir-footer"><span><i className="footer-pulse"/> N.O.I.R. <b>·</b> Neural Orchestration, Intelligence & Response</span><span>PRIVATE INTELLIGENCE SYSTEM</span></footer></div>;
};
export default App;
