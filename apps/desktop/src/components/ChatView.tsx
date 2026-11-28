import React, { useState, useRef, useEffect } from "react";
import { Send, Bot, User, RefreshCw, AlertCircle } from "lucide-react";
import { api, ChatMessage } from "../api/client";

export const ChatView: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "m_init",
      role: "assistant",
      content:
        "N.O.I.R. Neural Orchestrator online. Ready for directive.\n\n" +
        "⚡ Tip: If you see a connection error, start the backend with `run_noir.bat` " +
        "or visit Settings to configure the API URL and key.",
      model: "local-first",
      timestamp: new Date().toLocaleTimeString(),
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [lastError, setLastError] = useState<string | null>(null);
  const [lastPrompt, setLastPrompt] = useState<string>("");
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Auto-scroll to latest message
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const sendMessage = async (text: string) => {
    if (!text.trim() || loading) return;

    setLastPrompt(text);
    setLastError(null);

    const userMsg: ChatMessage = {
      id: `m_${Date.now()}`,
      role: "user",
      content: text,
      timestamp: new Date().toLocaleTimeString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const res = await api.sendChatMessage(text);

      const responseText =
        res?.response ||
        res?.text ||
        res?.content ||
        (typeof res === "string" ? res : null) ||
        "Directive acknowledged. No text response returned.";

      const botMsg: ChatMessage = {
        id: `m_${Date.now() + 1}`,
        role: "assistant",
        content: responseText,
        model: res?.model || res?.model_used || "noir-cognitive-router",
        timestamp: new Date().toLocaleTimeString(),
      };
      setMessages((prev) => [...prev, botMsg]);
    } catch (err: any) {
      const errText = err?.message || "Unknown error";
      setLastError(errText);

      const errorMsg: ChatMessage = {
        id: `m_err_${Date.now()}`,
        role: "assistant",
        content: `⚠️ ${errText}`,
        timestamp: new Date().toLocaleTimeString(),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
      // Re-focus input after response
      setTimeout(() => inputRef.current?.focus(), 50);
    }
  };

  const handleSend = () => {
    sendMessage(input);
    setInput("");
  };

  const handleRetry = () => {
    if (lastPrompt) sendMessage(lastPrompt);
  };

  return (
    <div className="flex flex-col h-full bg-obsidian-950 overflow-hidden">
      {/* ── Header ── */}
      <div className="px-5 py-3 border-b border-slate-800 flex items-center justify-between shrink-0">
        <div>
          <h2 className="text-base font-bold text-slate-100">Cognitive Neural Chat</h2>
          <p className="text-[11px] text-slate-400">Tiered Local Routing • Persistent Memory Grounding</p>
        </div>
        {lastError && (
          <button
            onClick={handleRetry}
            className="flex items-center space-x-1.5 text-xs text-amber-400 hover:text-amber-300 border border-amber-500/30 rounded-lg px-2.5 py-1.5 transition-colors"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Retry</span>
          </button>
        )}
      </div>

      {/* ── Message Timeline ── */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
        {messages.map((m) => {
          const isUser = m.role === "user";
          const isError = m.id.includes("err");
          return (
            <div
              key={m.id}
              className={`flex items-start gap-3 ${isUser ? "flex-row-reverse" : ""}`}
            >
              <div
                className={`w-8 h-8 rounded-lg flex items-center justify-center shrink-0 ${
                  isUser
                    ? "bg-cyan-500/20 text-cyan-400 border border-cyan-500/30"
                    : isError
                    ? "bg-rose-600/20 text-rose-400 border border-rose-500/30"
                    : "bg-purple-600/20 text-purple-400 border border-purple-500/30 shadow-obsidian-glow"
                }`}
              >
                {isUser ? (
                  <User className="w-4 h-4" />
                ) : isError ? (
                  <AlertCircle className="w-4 h-4" />
                ) : (
                  <Bot className="w-4 h-4" />
                )}
              </div>

              <div
                className={`max-w-[75%] rounded-xl p-3.5 text-sm leading-relaxed ${
                  isUser
                    ? "bg-slate-800 text-slate-100 border border-slate-700"
                    : isError
                    ? "bg-rose-950/40 text-rose-200 border border-rose-500/30"
                    : "obsidian-glass border border-purple-500/20 text-slate-100"
                }`}
              >
                <p className="whitespace-pre-wrap">{m.content}</p>
                <div className="mt-1.5 flex items-center justify-between text-[10px] text-slate-500">
                  <span>{m.model || "N.O.I.R."}</span>
                  <span>{m.timestamp}</span>
                </div>
              </div>
            </div>
          );
        })}

        {loading && (
          <div className="flex items-center gap-2 text-xs text-purple-400 animate-pulse py-2 pl-11">
            <Bot className="w-4 h-4 shrink-0" />
            <span>N.O.I.R. synthesizing response...</span>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* ── Input Bar ── */}
      <div className="px-4 pb-4 pt-2 border-t border-slate-800/80 shrink-0">
        <div className="flex items-center gap-2 bg-obsidian-900 border border-slate-700/80 rounded-xl px-4 py-2.5 focus-within:border-purple-500/60 shadow-lg">
          <input
            ref={inputRef}
            type="text"
            className="flex-1 bg-transparent text-sm text-slate-100 outline-none placeholder:text-slate-500"
            placeholder="Issue an executive instruction or question..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                handleSend();
              }
            }}
            disabled={loading}
            autoFocus
          />
          <button
            onClick={handleSend}
            disabled={!input.trim() || loading}
            className="bg-purple-600 hover:bg-purple-500 disabled:opacity-40 text-white rounded-lg p-1.5 transition-colors shadow-sm shrink-0"
            title="Send"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>
        <p className="text-[10px] text-slate-600 mt-1.5 pl-1">
          Enter to send • Backend: {api.getBaseUrl()}
        </p>
      </div>
    </div>
  );
};
