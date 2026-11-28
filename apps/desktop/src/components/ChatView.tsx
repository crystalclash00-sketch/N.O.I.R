import React, { useState } from "react";
import { Send, Mic, Bot, User } from "lucide-react";
import { api, ChatMessage } from "../api/client";

export const ChatView: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "m_init",
      role: "assistant",
      content: "N.O.I.R. Neural Orchestrator online. Ready for directive.",
      model: "local-first",
      timestamp: new Date().toLocaleTimeString(),
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSend = async () => {
    if (!input.trim() || loading) return;
    const userMsg: ChatMessage = {
      id: `m_${Date.now()}`,
      role: "user",
      content: input,
      timestamp: new Date().toLocaleTimeString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const res = await api.sendChatMessage(userMsg.content);
      const botMsg: ChatMessage = {
        id: `m_${Date.now() + 1}`,
        role: "assistant",
        content: res.response || "Directive acknowledged.",
        model: res.model || "noir-cognitive-router",
        timestamp: new Date().toLocaleTimeString(),
      };
      setMessages((prev) => [...prev, botMsg]);
    } catch (err: any) {
      const errorMsg: ChatMessage = {
        id: `m_err_${Date.now()}`,
        role: "assistant",
        content: `Error executing directive: ${err.message}`,
        timestamp: new Date().toLocaleTimeString(),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full bg-obsidian-950 p-6 overflow-hidden">
      {/* Header */}
      <div className="pb-4 mb-4 border-b border-slate-800 flex justify-between items-center">
        <div>
          <h2 className="text-lg font-bold text-slate-100">Cognitive Neural Chat</h2>
          <p className="text-xs text-slate-400">Tiered Local Routing • Persistent Memory Grounding</p>
        </div>
      </div>

      {/* Message Timeline */}
      <div className="flex-1 overflow-y-auto space-y-4 pr-2">
        {messages.map((m) => {
          const isUser = m.role === "user";
          return (
            <div key={m.id} className={`flex items-start space-x-3 ${isUser ? "flex-row-reverse space-x-reverse" : ""}`}>
              <div
                className={`w-8 h-8 rounded-lg flex items-center justify-center shrink-0 ${
                  isUser ? "bg-cyan-500/20 text-cyan-400 border border-cyan-500/30" : "bg-purple-600/20 text-purple-400 border border-purple-500/30 shadow-obsidian-glow"
                }`}
              >
                {isUser ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
              </div>
              <div
                className={`max-w-[75%] rounded-xl p-3.5 text-sm ${
                  isUser
                    ? "bg-slate-800 text-slate-100 border border-slate-700"
                    : "obsidian-glass border border-purple-500/20 text-slate-100"
                }`}
              >
                <p className="leading-relaxed whitespace-pre-wrap">{m.content}</p>
                <div className="mt-1.5 flex items-center justify-between text-[10px] text-slate-500">
                  <span>{m.model || "N.O.I.R."}</span>
                  <span>{m.timestamp}</span>
                </div>
              </div>
            </div>
          );
        })}
        {loading && (
          <div className="flex items-center space-x-2 text-xs text-purple-400 animate-pulse py-2">
            <Bot className="w-4 h-4" />
            <span>N.O.I.R. synthesizing response...</span>
          </div>
        )}
      </div>

      {/* Input Box */}
      <div className="pt-4 border-t border-slate-800/80">
        <div className="flex items-center space-x-2 bg-obsidian-900 border border-slate-700/80 rounded-xl px-4 py-2.5 focus-within:border-purple-500/60 shadow-lg">
          <input
            type="text"
            className="flex-1 bg-transparent text-sm text-slate-100 outline-none placeholder:text-slate-500"
            placeholder="Issue an executive instruction or question..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSend()}
          />
          <button className="text-slate-400 hover:text-purple-400 transition-colors p-1.5">
            <Mic className="w-4 h-4" />
          </button>
          <button
            onClick={handleSend}
            disabled={!input.trim() || loading}
            className="bg-purple-600 hover:bg-purple-500 disabled:opacity-40 text-white rounded-lg p-1.5 transition-colors shadow-sm"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
};
