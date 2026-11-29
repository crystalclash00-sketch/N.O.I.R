import React, { useState } from "react";
import { Key, Globe, Shield, Eye, EyeOff, CheckCircle, AudioLines } from "lucide-react";
import { api } from "../api/client";

export const SettingsView: React.FC = () => {
  const [url, setUrl] = useState(api.getBaseUrl());
  const [apiKey, setApiKey] = useState(api.getApiKey());
  const [saved, setSaved] = useState(false);
  const [showKey, setShowKey] = useState(false);
  const [voice, setVoice] = useState(api.getVoice());
  const [voiceEngine, setVoiceEngine] = useState(api.getVoiceEngine());
  const [voiceSpeed, setVoiceSpeed] = useState(api.getVoiceSpeed());
  const [provider, setProvider] = useState(api.getProvider());
  const [diagnostics, setDiagnostics] = useState<any>(null);
  const [checkingDiagnostics, setCheckingDiagnostics] = useState(false);
  const [diagnosticError, setDiagnosticError] = useState("");
  const runDiagnostics = async () => {
    setCheckingDiagnostics(true);
    setDiagnosticError("");
    try { setDiagnostics(await api.getDiagnostics()); }
    catch (error) { setDiagnosticError(error instanceof Error ? error.message : "Backend diagnostics failed."); }
    finally { setCheckingDiagnostics(false); }
  };
  const [generatingMobileKey, setGeneratingMobileKey] = useState(false);
  const [generatedMobileKey, setGeneratedMobileKey] = useState("");
  const [mobileKeyError, setMobileKeyError] = useState("");
  const createMobileKey = async () => {
    setGeneratingMobileKey(true);
    setMobileKeyError("");
    setGeneratedMobileKey("");
    try {
      const result = await api.generateDeviceKey("N.O.I.R. Android phone");
      setGeneratedMobileKey(result.key.api_key);
      setApiKey(result.key.api_key);
    } catch (error) {
      setMobileKeyError(error instanceof Error ? error.message : "Could not create the mobile key.");
    } finally {
      setGeneratingMobileKey(false);
    }
  };
  const handleSave = () => {
    api.setBaseUrl(url);
    api.setApiKey(apiKey);
    api.setVoice(voice);
    api.setVoiceEngine(voiceEngine);
    api.setVoiceSpeed(voiceSpeed);
    api.setProvider(provider);
    setSaved(true);
    window.setTimeout(() => setSaved(false), 2500);
  };
  return (
    <div className="h-full bg-obsidian-950 p-4 sm:p-6 overflow-y-auto space-y-6 max-w-2xl w-full">
      <div><h2 className="text-lg font-bold text-slate-100">Ecosystem Connection & Settings</h2><p className="text-xs text-slate-400">First-Party API • Device Authentication • Scoped Keys</p></div>
      <div className="obsidian-glass p-5 rounded-xl border border-slate-800 space-y-4">
        <div>
          <label className="text-xs font-semibold text-slate-300 block mb-1 flex items-center space-x-1.5"><Globe className="w-3.5 h-3.5 text-cyan-400" /><span>First-Party API Gateway URL</span></label>
          <input type="text" className="w-full bg-obsidian-900 border border-slate-700/80 rounded-lg px-3 py-2 text-sm text-slate-100 font-mono outline-none focus:border-purple-500" value={url} onChange={(e) => setUrl(e.target.value)} />
          <p className="text-[11px] text-slate-500 mt-1">On Android, localhost is the phone. For same-Wi-Fi testing, run the PC's N.O.I.R. Mobile LAN backend and use http://PC-IP:8001 with a restricted device key. Use a private HTTPS mesh connection (such as Tailscale) away from home. Never use the HTTP LAN mode on public Wi-Fi.</p>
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
      <div className="obsidian-glass p-5 rounded-xl border border-slate-800 space-y-3">
        <div className="flex items-center justify-between gap-3">
          <div><h3 className="text-sm font-semibold text-slate-100">Mobile connection & diagnostics</h3><p className="text-[11px] text-slate-400 mt-1">Create a restricted key for your Android device and check the PC backend.</p></div>
          <button onClick={runDiagnostics} disabled={checkingDiagnostics} className="px-3 py-2 rounded-lg bg-cyan-700 text-white text-xs disabled:opacity-50">{checkingDiagnostics ? "Checking…" : "Check backend"}</button>
        </div>
        {diagnosticError && <p className="text-xs text-rose-300">{diagnosticError}</p>}
        {diagnostics && <div className="text-xs text-slate-300 space-y-1"><p>Backend: {diagnostics.backend?.status || diagnostics.status || "Responding"}</p><p>Ollama: {diagnostics.ollama?.reachable ? "Reachable" : "Not reachable"} · {diagnostics.ollama?.configured_model || diagnostics.ollama?.model || "model not reported"}</p><p>ElevenLabs key: {diagnostics.voice?.elevenlabs_configured ? "Configured" : "Not configured"}</p></div>}
        <button onClick={createMobileKey} disabled={generatingMobileKey} className="px-3 py-2 rounded-lg bg-purple-600 text-white text-xs disabled:opacity-50">{generatingMobileKey ? "Creating key…" : "Create Android device key"}</button>
        {mobileKeyError && <p className="text-xs text-rose-300">{mobileKeyError}</p>}
        {generatedMobileKey && <div className="space-y-2"><p className="text-[11px] text-emerald-300">One-time key created and placed in the API key field below. Save settings, then enter the same key on your phone. Keep it private.</p><code className="block break-all rounded bg-black/40 p-2 text-[11px] text-cyan-200">{generatedMobileKey}</code></div>}
        {diagnostics && <p className="text-[11px] text-slate-500">This diagnostic checks the backend you are currently connected to. It does not test Android network reachability.</p>}
      </div>
      <div className="obsidian-glass p-5 rounded-xl border border-slate-800 space-y-4">
        <div>
          <h3 className="text-sm font-semibold text-slate-100 flex items-center gap-2"><Globe className="w-4 h-4 text-cyan-400" /> Intelligence Provider</h3>
          <p className="text-[11px] text-slate-400 mt-1">Choose which model answers your next message. Gemini requests enable Google Search grounding.</p>
        </div>
        <div>
          <label className="text-xs font-semibold text-slate-300 block mb-1">Response engine</label>
          <select value={provider} onChange={(e) => setProvider(e.target.value)} className="w-full bg-obsidian-900 border border-slate-700/80 rounded-lg px-3 py-2 text-sm text-slate-100">
            <option value="local">Local Ollama — private / offline</option>
            <option value="gemini">Google Gemini + Search</option>
            <option value="openai">ChatGPT / OpenAI API</option>
            <option value="claude">Claude / Anthropic API</option>
            <option value="grok">Grok / xAI API</option>
            <option value="deepseek">DeepSeek API</option>
            <option value="meta_muse" disabled>Meta Muse — no supported public API</option>
            <option value="antigravity" disabled>Google Antigravity — IDE, not a model API</option>
            <option value="claude_code" disabled>Claude Code — local developer CLI</option>
          </select>
        </div>
        <p className="text-[11px] text-slate-500">Hosted providers require their own API credentials on the PC/backend host. Set GEMINI_API_KEY, OPENAI_API_KEY, ANTHROPIC_API_KEY, XAI_API_KEY, or DEEPSEEK_API_KEY in the backend environment, then restart N.O.I.R. Keys are never included in this app or committed to GitHub. Hosted requests send your prompt and included memory context to the selected provider.</p>
      </div>
      <div className="obsidian-glass p-5 rounded-xl border border-slate-800 space-y-4">
        <div>
          <h3 className="text-sm font-semibold text-slate-100 flex items-center gap-2"><AudioLines className="w-4 h-4 text-cyan-400" /> N.O.I.R. Voice Profile</h3>
          <p className="text-[11px] text-slate-400 mt-1">Choose the speech engine for this device. ElevenLabs Eldrin streams speech as it is generated; local Kokoro stays available.</p>
        </div>
        <div>
          <label className="text-xs font-semibold text-slate-300 block mb-1">Speech engine</label>
          <select value={voiceEngine} onChange={(e) => setVoiceEngine(e.target.value)} className="w-full bg-obsidian-900 border border-slate-700/80 rounded-lg px-3 py-2 text-sm text-slate-100">
            <option value="local">Local Kokoro — private, no API key</option>
            <option value="elevenlabs">ElevenLabs Eldrin — Flash 2.5 low-latency streaming</option>
            <option value="fish_audio">Fish Audio — expressive cloud speech</option>
          </select>
          {voiceEngine === "elevenlabs" && <p className="text-[11px] text-amber-300 mt-1">Speech text is sent to ElevenLabs. Configure ELEVENLABS_API_KEY on the backend host. Default voice: Eldrin; model: eleven_flash_v2_5. If unavailable, N.O.I.R. falls back to local Kokoro.</p>}
          {voiceEngine === "fish_audio" && <p className="text-[11px] text-amber-300 mt-1">Speech text will be sent to Fish Audio. Configure FISH_API_KEY and FISH_AUDIO_VOICE_ID on the backend host. Use only a voice model you are authorized to use. Streaming support is provider-dependent.</p>}
        </div>
        <div>
          <label className="text-xs font-semibold text-slate-300 block mb-1">Local neural voice</label>
          <select value={voice} onChange={(e) => setVoice(e.target.value)} className="w-full bg-obsidian-900 border border-slate-700/80 rounded-lg px-3 py-2 text-sm text-slate-100">
            <option value="am_onyx">Onyx — deep, steady American male</option>
            <option value="am_michael">Michael — clear, conversational American male</option>
            <option value="bm_george">George — measured British male</option>
          </select>
        </div>
        <div>
          <div className="flex items-center justify-between mb-1">
            <label className="text-xs font-semibold text-slate-300">Speaking pace</label>
            <span className="text-xs font-mono text-cyan-300">{voiceSpeed.toFixed(2)}×</span>
          </div>
          <input type="range" min="0.85" max="1.10" step="0.01" value={voiceSpeed} onChange={(e) => setVoiceSpeed(Number(e.target.value))} className="w-full accent-cyan-400" />
          <p className="text-[11px] text-slate-500 mt-1">A slightly slower pace can improve clarity and conversational rhythm.</p>
        </div>
        <p className="text-[11px] text-slate-500">Kokoro synthesizes English (US) locally. Bengali and other unsupported languages use the device voice. ElevenLabs supports multilingual synthesis subject to your account and selected voice access. Your chosen speech engine is stored on this device.</p>
      </div>
      <div className="p-4 rounded-xl bg-purple-950/20 border border-purple-500/30 flex items-start space-x-3 text-xs text-purple-200"><Shield className="w-4 h-4 text-purple-400 shrink-0 mt-0.5" /><div><p className="font-semibold text-purple-300">Device permission principle</p><p className="text-slate-400 mt-0.5">Microphone, screen capture, file access and device actions should be requested only when needed, clearly indicated while active, and revocable by the owner.</p></div></div>
    </div>
  );
};
