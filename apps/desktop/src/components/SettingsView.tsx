import React, { useState } from "react";
import { Key, Globe, Shield, RefreshCw } from "lucide-react";
import { api } from "../api/client";

export const SettingsView: React.FC = () => {
  const [url, setUrl] = useState("http://localhost:8000");
  const [apiKey, setApiKey] = useState("");
  const [saved, setSaved] = useState(false);

  const handleSave = () => {
    api.setBaseUrl(url);
    if (apiKey) api.setApiKey(apiKey);
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  return (
    <div className="h-full bg-obsidian-950 p-6 overflow-y-auto space-y-6 max-w-2xl">
      <div>
        <h2 className="text-lg font-bold text-slate-100">Ecosystem Connection & Settings</h2>
        <p className="text-xs text-slate-400">First-Party API • Device Authentication • Scoped Keys</p>
      </div>

      <div className="obsidian-glass p-5 rounded-xl border border-slate-800 space-y-4">
        <div>
          <label className="text-xs font-semibold text-slate-300 block mb-1 flex items-center space-x-1.5">
            <Globe className="w-3.5 h-3.5 text-cyan-400" />
            <span>First-Party API Gateway URL</span>
          </label>
          <input
            type="text"
            className="w-full bg-obsidian-900 border border-slate-700/80 rounded-lg px-3 py-2 text-sm text-slate-100 font-mono outline-none focus:border-purple-500"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
          />
        </div>

        <div>
          <label className="text-xs font-semibold text-slate-300 block mb-1 flex items-center space-x-1.5">
            <Key className="w-3.5 h-3.5 text-purple-400" />
            <span>Scoped Device API Key (noir_sk_...)</span>
          </label>
          <input
            type="password"
            className="w-full bg-obsidian-900 border border-slate-700/80 rounded-lg px-3 py-2 text-sm text-slate-100 font-mono outline-none focus:border-purple-500"
            placeholder="noir_sk_..."
            value={apiKey}
            onChange={(e) => setApiKey(e.target.value)}
          />
        </div>

        <button
          onClick={handleSave}
          className="px-4 py-2 rounded-lg bg-purple-600 hover:bg-purple-500 text-white font-medium text-xs transition-colors"
        >
          {saved ? "Settings Applied" : "Save Configuration"}
        </button>
      </div>

      {/* Zero Paid API Enforcement Notice */}
      <div className="p-4 rounded-xl bg-purple-950/20 border border-purple-500/30 flex items-start space-x-3 text-xs text-purple-200">
        <Shield className="w-4 h-4 text-purple-400 shrink-0 mt-0.5" />
        <div>
          <p className="font-semibold text-purple-300">Zero Paid AI APIs Policy Enforced</p>
          <p className="text-slate-400 mt-0.5">
            This ecosystem connects strictly to your sovereign first-party permanent API. No commercial subscription fees or paid third-party API keys are ever required.
          </p>
        </div>
      </div>
    </div>
  );
};
