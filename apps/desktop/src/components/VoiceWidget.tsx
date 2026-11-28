import React, { useState } from "react";
import { Volume2, Play, Pause } from "lucide-react";
import { api } from "../api/client";

export const VoiceWidget: React.FC = () => {
  const [playing, setPlaying] = useState(false);
  const [text, setText] = useState("N.O.I.R. Obsidian Voice initialized. Systems fully calibrated.");

  const handleTestSpeech = async () => {
    try {
      setPlaying(true);
      const blob = await api.synthesizeObsidianVoice(text);
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      audio.onended = () => setPlaying(false);
      audio.play();
    } catch (err) {
      console.error(err);
      setPlaying(false);
    }
  };

  return (
    <div className="h-full bg-obsidian-950 p-6 space-y-6">
      <div>
        <h2 className="text-lg font-bold text-slate-100">N.O.I.R. Obsidian Voice Persona</h2>
        <p className="text-xs text-slate-400">Resonant Articulate Baritone • Offline DSP Engine • Decoupled Architecture</p>
      </div>

      <div className="obsidian-glass p-6 rounded-2xl border border-purple-500/30 shadow-obsidian-glow space-y-4 max-w-xl">
        <div className="flex items-center space-x-3 text-purple-300">
          <Volume2 className="w-6 h-6 animate-pulse" />
          <h3 className="font-bold text-base text-slate-100">Live Acoustic Synthesizer</h3>
        </div>

        <textarea
          rows={3}
          value={text}
          onChange={(e) => setText(e.target.value)}
          className="w-full bg-obsidian-950 border border-slate-700/80 rounded-xl p-3 text-sm text-slate-100 outline-none focus:border-purple-500"
        />

        <div className="flex items-center justify-between">
          <span className="text-xs text-slate-400 font-mono">24,000 Hz • F0: -2.5 st • +3.5dB Bass</span>
          <button
            onClick={handleTestSpeech}
            disabled={playing}
            className="flex items-center space-x-2 px-4 py-2 rounded-xl bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white font-medium text-xs shadow-md"
          >
            {playing ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
            <span>{playing ? "Synthesizing..." : "Speak in Obsidian Voice"}</span>
          </button>
        </div>
      </div>
    </div>
  );
};
