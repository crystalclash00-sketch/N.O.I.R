import React, { useState } from "react";
import { Key, Globe, Shield, Eye, EyeOff, CheckCircle } from "lucide-react";
import { api } from "../api/client";

export const SettingsView: React.FC = () => {
  const [url, setUrl] = useState(api.getBaseUrl());
  const [apiKey, setApiKey] = useState(api.getApiKey());
  const [saved, setSaved] = useState(false);
  const [showKey, setShowKey] = useState(false);
  const handleSave = () => {
    api.setBaseUrl(url);
    api.setApiKey(apiKey);
    setSaved(true);
    window.setTimeout(() => setSaved(false), 2500);
  };
  return (
    <div className="h-full bg-obsidian-950 p-6 overflow-y-auto space-y-6 max-w-2xl">
      <div><h2 className="text-lg font-bold text-slate-100">Ecosystem Connection & Settings</h2><p className="text-xs text-slate-400">First-Party API • Device Authentication • Scoped Keys</p></div>
      <div className="obsidian-glass p-5 rounded-xl border border-slate-800 space-y-4">
        <div>
          <label className="text-xs font-semibold text-slate-300 block mb-1 flex items-center space-x-1.5"><Globe className="w-3.5 h-3.5 text-cyan-400" /><span>First-Party API Gateway URL</span></label>
          <input type="text" className="w-full bg-obsidian-900 border border-slate-700/80 rounded-lg px-3 py-2 text-sm text-slate-100 font-mono outline-none focus:border-purple-500" value={url} onChange={(e) => setUrl(e.target.value)} />
          <p className="text-[11px] text-slate-500 mt-1">On Android, localhost refers to the phone itself. Use the reachable HTTPS address of your N.O.I.R. server.</p>
        </div>
        <div>
          <label className="text-xs font-semibold text-slate-300 block mb-1 flex items-center space-x-1.5"><Key className="w-3.5 h-3.5 text-purple-400" /><span>Scoped Device API Key</span></label>
          <div className="flex gap-2">
            <input type={showKey ? "text" : "password"} className="flex-1 min-w-0 bg-obsidian-900 border border-slate-700/80 rounded-lg px-3 py-2 text-sm text-slate-100 font-mono outline-none focus:border-purple-500" placeholder="Paste your device key" value={apiKey} onChange={(e) => setApiKey(e.target.value)} autoComplete="off" />
            <button onClick={() => setShowKey((v) => !v)} className="px-3 py-2 rounded-lg bg-obsidian-900 border border-slate-700/80 text-slate-400 hover:text-slate-200 transition-colors" title={showKey ? "Hide key" : "Show key"}>{showKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}</button>
          </div>
          <p className="text-[11px] text-slate-500 mt-1">Keys are stored on this device. Do not share them or commit them to source control.</p>
        </div>
        <button onClick={handleSave} className={`flex items-center gap-2 px-4 py-2 rounded-lg font-medium text-xs transition-colors ${saved ? "bg-emerald-600 text-white" : "bg-purple-600 hover:bg-purple-500 text-white"}`}>{saved && <CheckCircle className="w-3.5 h-3.5" />}{saved ? "Settings Applied ✓" : "Save Configuration"}</button>
      </div>
      <div className="p-4 rounded-xl bg-purple-950/20 border border-purple-500/30 flex items-start space-x-3 text-xs text-purple-200"><Shield className="w-4 h-4 text-purple-400 shrink-0 mt-0.5" /><div><p className="font-semibold text-purple-300">Device permission principle</p><p className="text-slate-400 mt-0.5">Microphone, screen capture, file access and device actions should be requested only when needed, clearly indicated while active, and revocable by the owner.</p></div></div>
    </div>
  );
};
