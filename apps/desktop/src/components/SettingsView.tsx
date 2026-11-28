import React, { useState } from "react";
import { Key, Globe, Shield, Eye, EyeOff, CheckCircle } from "lucide-react";
import { api } from "../api/client";

// Desktop owner key — pre-provisioned in the backend DB at first run
const DESKTOP_DEFAULT_KEY = "noir_sk_Dq220d_uNINd7KkrDgvWT2cchimQVdMORVbItyk4q74";

export const SettingsView: React.FC = () => {
  const [url, setUrl] = useState(api.getBaseUrl());
  const [apiKey, setApiKey] = useState(api.getApiKey() || DESKTOP_DEFAULT_KEY);
  const [saved, setSaved] = useState(false);
  const [showKey, setShowKey] = useState(false);

  const handleSave = () => {
    api.setBaseUrl(url);
    api.setApiKey(apiKey);
    setSaved(true);
    setTimeout(() => setSaved(false), 2500);
  };

  // Auto-apply the default key if nothing is set
  React.useEffect(() => {
    if (!api.getApiKey() && DESKTOP_DEFAULT_KEY) {
      api.setApiKey(DESKTOP_DEFAULT_KEY);
    }
  }, []);

  return (
    <div className="h-full bg-obsidian-950 p-6 overflow-y-auto space-y-6 max-w-2xl">
      <div>
        <h2 className="text-lg font-bold text-slate-100">Ecosystem Connection & Settings</h2>
        <p className="text-xs text-slate-400">First-Party API • Device Authentication • Scoped Keys</p>
      </div>

      <div className="obsidian-glass p-5 rounded-xl border border-slate-800 space-y-4">
        {/* Backend URL */}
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
          <p className="text-[11px] text-slate-500 mt-1">
            Default: http://localhost:8000 — start backend with <code>run_noir.bat</code>
          </p>
        </div>

        {/* API Key */}
        <div>
          <label className="text-xs font-semibold text-slate-300 block mb-1 flex items-center space-x-1.5">
            <Key className="w-3.5 h-3.5 text-purple-400" />
            <span>Scoped Device API Key (noir_sk_...)</span>
          </label>
          <div className="flex gap-2">
            <input
              type={showKey ? "text" : "password"}
              className="flex-1 bg-obsidian-900 border border-slate-700/80 rounded-lg px-3 py-2 text-sm text-slate-100 font-mono outline-none focus:border-purple-500"
              placeholder="noir_sk_..."
              value={apiKey}
              onChange={(e) => setApiKey(e.target.value)}
            />
            <button
              onClick={() => setShowKey((v) => !v)}
              className="px-3 py-2 rounded-lg bg-obsidian-900 border border-slate-700/80 text-slate-400 hover:text-slate-200 transition-colors"
              title={showKey ? "Hide key" : "Show key"}
            >
              {showKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
            </button>
          </div>
          <p className="text-[11px] text-slate-500 mt-1">
            Desktop owner key is pre-loaded. Only change if you created a custom key.
          </p>
        </div>

        <button
          onClick={handleSave}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg font-medium text-xs transition-colors ${
            saved
              ? "bg-emerald-600 text-white"
              : "bg-purple-600 hover:bg-purple-500 text-white"
          }`}
        >
          {saved && <CheckCircle className="w-3.5 h-3.5" />}
          {saved ? "Settings Applied ✓" : "Save Configuration"}
        </button>
      </div>

      {/* Zero Paid API Notice */}
      <div className="p-4 rounded-xl bg-purple-950/20 border border-purple-500/30 flex items-start space-x-3 text-xs text-purple-200">
        <Shield className="w-4 h-4 text-purple-400 shrink-0 mt-0.5" />
        <div>
          <p className="font-semibold text-purple-300">Zero Paid AI APIs Policy Enforced</p>
          <p className="text-slate-400 mt-0.5">
            This ecosystem connects strictly to your sovereign first-party permanent API running
            locally on your machine. No commercial subscription fees or paid third-party API keys
            are ever required or used.
          </p>
        </div>
      </div>

      {/* Quick Start */}
      <div className="p-4 rounded-xl bg-cyan-950/20 border border-cyan-500/30 text-xs text-cyan-200 space-y-1.5">
        <p className="font-semibold text-cyan-300">Quick Start</p>
        <ol className="list-decimal pl-4 space-y-1 text-slate-300">
          <li>Double-click <code className="text-cyan-400">run_noir.bat</code> in the project folder to start the backend.</li>
          <li>Install Ollama from <code>https://ollama.com</code> and run: <code className="text-cyan-400">ollama pull qwen2.5:1.5b</code></li>
          <li>Return to the Intelligence tab and send your first directive.</li>
        </ol>
      </div>
    </div>
  );
};
