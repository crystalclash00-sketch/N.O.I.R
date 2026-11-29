import React, { useEffect, useRef, useState } from "react";
import { ArrowUp, AudioLines, Globe2, ImagePlus, Code2, Sparkles, Mic, Square, X, Bot, User, RefreshCw } from "lucide-react";
import { api, ChatMessage } from "../api/client";

interface ChatViewProps { online: boolean; }
export const ChatView: React.FC<ChatViewProps> = ({ online }) => {
  const [messages,setMessages] = useState<ChatMessage[]>([]);
  const [input,setInput] = useState("");
  const [loading,setLoading] = useState(false);
  const [listening,setListening] = useState(false);
  const [error,setError] = useState("");
  const [lastPrompt,setLastPrompt] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const recognitionRef = useRef<any>(null);

  useEffect(() => { bottomRef.current?.scrollIntoView({behavior:"smooth"}); },[messages,loading]);
  useEffect(() => () => { recognitionRef.current?.stop?.(); },[]);

  const sendMessage = async (value:string) => {
    const prompt=value.trim();
    if(!prompt || loading) return;
    setLastPrompt(prompt); setInput(""); setError("");
    setMessages(prev=>[...prev,{id:`u-${Date.now()}`,role:"user",content:prompt,timestamp:new Date().toLocaleTimeString()}]);
    setLoading(true);
    try {
      const res=await api.sendChatMessage(prompt);
      const answer=res?.response || res?.text || res?.content || (typeof res==="string" ? res : "The service returned an empty response.");
      setMessages(prev=>[...prev,{id:`a-${Date.now()}`,role:"assistant",content:answer,model:res?.model || res?.model_used,timestamp:new Date().toLocaleTimeString()}]);
    } catch(e) {
      setError(e instanceof Error ? e.message : "Unable to reach N.O.I.R. services.");
    } finally { setLoading(false); inputRef.current?.focus(); }
  };

  const toggleVoice = () => {
    const SpeechRecognition=(window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if(!SpeechRecognition) { setError("Voice input is not supported in this webview. You can still type your command."); return; }
    if(listening) { recognitionRef.current?.stop(); setListening(false); return; }
    const recognition=new SpeechRecognition();
    recognition.lang="en-US"; recognition.interimResults=true; recognition.continuous=false;
    recognition.onresult=(event:any)=>{let transcript=""; for(let i=event.resultIndex;i<event.results.length;i++) transcript+=event.results[i][0].transcript; setInput(transcript);};
    recognition.onerror=()=>setListening(false);
    recognition.onend=()=>setListening(false);
    recognitionRef.current=recognition; recognition.start(); setListening(true);
  };

  const suggestions=[
    {label:"Research",icon:Globe2,prompt:"Research "},
    {label:"Write code",icon:Code2,prompt:"Help me write "},
    {label:"Create",icon:ImagePlus,prompt:"Help me create "},
    {label:"Plan my day",icon:Sparkles,prompt:"Help me plan my day"}
  ];

  return <section className="intelligence-view">
    {messages.length===0 ? <div className="welcome-stage">
      <div className="ambient-orbit orbit-one"/><div className="ambient-orbit orbit-two"/>
      <div className={`neural-core ${loading ? "thinking" : listening ? "listening" : ""}`} aria-label="N.O.I.R. intelligence core">
        <div className="core-halo"/><div className="core-ring ring-a"/><div className="core-ring ring-b"/><div className="core-ring ring-c"/>
        <div className="core-sphere"><span>N</span></div><div className="core-spark spark-a"/><div className="core-spark spark-b"/>
      </div>
      <div className="welcome-brand">N<span>.</span>O<span>.</span>I<span>.</span>R<span>.</span></div>
      <div className="welcome-subtitle">NEURAL ORCHESTRATION <i/> INTELLIGENCE <i/> RESPONSE</div>
      <div className="horizon-line"><span/></div>
      <h1>At your command.</h1>
      <p className="welcome-copy">What would you like me to take care of?</p>
      <div className="suggestion-row">{suggestions.map(({label,icon:Icon,prompt})=><button key={label} onClick={()=>{setInput(prompt);inputRef.current?.focus();}}><Icon size={15}/>{label}</button>)}</div>
    </div> : <div className="conversation-stream">
      {messages.map(m=><article key={m.id} className={`message-row ${m.role}`}><div className="message-avatar">{m.role==="assistant"?<Bot size={17}/>:<User size={17}/>}</div><div className="message-body"><div className="message-meta">{m.role==="assistant"?"N.O.I.R.":"YOU"}<span>{m.timestamp}</span></div><p>{m.content}</p></div></article>)}
      {loading&&<div className="thinking-line"><span/><span/><span/> N.O.I.R. is processing</div>}
      <div ref={bottomRef}/>
    </div>}
    <div className="command-dock">
      <div className="dock-topline"><span><AudioLines size={14}/> COMMAND INTERFACE</span><span className={online?"dock-online":"dock-local"}><i/>{online?"CONNECTED":"LOCAL MODE"}</span></div>
      <div className="command-field">
        <button className={`voice-button ${listening?"recording":""}`} onClick={toggleVoice} title={listening?"Stop listening":"Voice input"}>{listening?<Square size={17}/>:<Mic size={19}/>}</button>
        <textarea ref={inputRef} rows={1} value={input} onChange={e=>setInput(e.target.value)} placeholder={listening?"Listening…":"Speak or type a command…"} onKeyDown={e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();void sendMessage(input);}}}/>
        {input.trim() ? <button className="send-button" onClick={()=>void sendMessage(input)} disabled={loading} title="Send command"><ArrowUp size={19}/></button> : <span className="dock-hint">ENTER ↵</span>}
      </div>
      {error&&<div className="inline-error"><span>{error}</span><button onClick={()=>setError("")} aria-label="Dismiss"><X size={14}/></button>{lastPrompt&&<button onClick={()=>void sendMessage(lastPrompt)} aria-label="Retry"><RefreshCw size={13}/></button>}</div>}
      <div className="dock-caption">N.O.I.R. may make mistakes. Verify important actions.</div>
    </div>
  </section>;
};
