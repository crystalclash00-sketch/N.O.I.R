import React, { useEffect, useRef, useState } from "react";
import { ArrowUp, AudioLines, Globe2, ImagePlus, Code2, Sparkles, Mic, Square, X, Bot, User, RefreshCw, Volume2, VolumeX } from "lucide-react";
import { api, ChatMessage } from "../api/client";
import { PlanetCore, PlanetState } from "./PlanetCore";
import { SystemWelcome } from "./SystemWelcome";
interface ChatViewProps { online: boolean; }
export const ChatView: React.FC<ChatViewProps> = ({ online }) => {
 const [messages,setMessages]=useState<ChatMessage[]>([]),[input,setInput]=useState(""),[loading,setLoading]=useState(false),[listening,setListening]=useState(false),[speaking,setSpeaking]=useState(false),[voiceEnabled,setVoiceEnabled]=useState(true),[error,setError]=useState(""),[lastPrompt,setLastPrompt]=useState(""),[introVisible,setIntroVisible]=useState(true),[skills,setSkills]=useState<Array<{skill_id:string;name:string;category:string}>>([]),[selectedSkill,setSelectedSkill]=useState("");
 const bottomRef=useRef<HTMLDivElement>(null),inputRef=useRef<HTMLTextAreaElement>(null),recognitionRef=useRef<any>(null),audioContextRef=useRef<AudioContext|null>(null),audioSourceRef=useRef<AudioBufferSourceNode|null>(null);
 useEffect(()=>{bottomRef.current?.scrollIntoView({behavior:"smooth"});},[messages,loading]);
 useEffect(()=>{let active=true;api.getSkills().then(r=>{if(active)setSkills(r.skills);}).catch(()=>{});return()=>{active=false;};},[]);
 useEffect(()=>()=>{recognitionRef.current?.stop?.();window.speechSynthesis?.cancel();try{audioSourceRef.current?.stop();}catch{};void audioContextRef.current?.close();},[]);
 const speak=async(text:string)=>{
  if(!voiceEnabled)return;
  try{
   const AudioContextClass=window.AudioContext||(window as any).webkitAudioContext;
   if(!AudioContextClass)throw new Error("This device does not support local audio playback.");
   const context=audioContextRef.current||(audioContextRef.current=new AudioContextClass());
   // Resume immediately; on the welcome button this happens inside the user's
   // gesture, preventing the delayed TTS response from being blocked by autoplay.
   const resumed=context.resume();
   try{audioSourceRef.current?.stop();}catch{}
   audioSourceRef.current=null;
   const blob=await api.synthesizeObsidianVoice(text);
   await resumed;
   const decoded=await context.decodeAudioData(await blob.arrayBuffer());
   const source=context.createBufferSource();
   source.buffer=decoded;
   source.connect(context.destination);
   source.onended=()=>{if(audioSourceRef.current===source){audioSourceRef.current=null;setSpeaking(false);}};
   audioSourceRef.current=source;
   source.start(0);
   setSpeaking(true);
  }catch(e){
   setSpeaking(false);
   setError(e instanceof Error?`N.O.I.R. voice unavailable: ${e.message}`:"N.O.I.R. could not play the generated voice. Check backend and audio permissions.");
  }
 };
 const sendMessage=async(value:string)=>{const prompt=value.trim();if(!prompt||loading)return;window.speechSynthesis?.cancel();setSpeaking(false);setLastPrompt(prompt);setInput("");setError("");const assistantId=`a-${Date.now()}`;const timestamp=new Date().toLocaleTimeString();setMessages(p=>[...p,{id:`u-${Date.now()}`,role:"user",content:prompt,timestamp},{id:assistantId,role:"assistant",content:"",timestamp}]);setLoading(true);let answer="";try{const result=await api.streamChatMessage(prompt,chunk=>{answer+=chunk;setMessages(p=>p.map(m=>m.id===assistantId?{...m,content:answer}:m));},undefined,selectedSkill||undefined);setMessages(p=>p.map(m=>m.id===assistantId?{...m,content:answer||"The model returned an empty response.",model:result.model}:m));if(answer.trim())speak(answer);}catch(e){setMessages(p=>p.filter(m=>m.id!==assistantId||m.content.length>0));setError(e instanceof Error?e.message:"Unable to reach N.O.I.R. services.");}finally{setLoading(false);inputRef.current?.focus();}};
 const toggleVoice=()=>{if(speaking){try{audioSourceRef.current?.stop();}catch{};audioSourceRef.current=null;setSpeaking(false);return;}const SR=(window as any).SpeechRecognition||(window as any).webkitSpeechRecognition;if(!SR){setError("Speech recognition is not supported by this device or webview. Text input remains available.");return;}if(listening){recognitionRef.current?.stop();setListening(false);return;}const r=new SR();r.lang=navigator.language||"en-US";r.interimResults=true;r.continuous=false;r.onresult=(e:any)=>{let finalText="";for(let i=e.resultIndex;i<e.results.length;i++){const t=e.results[i][0].transcript;if(e.results[i].isFinal)finalText+=t;else setInput(t);}if(finalText.trim()){setInput(finalText.trim());void sendMessage(finalText.trim());}};r.onerror=()=>setListening(false);r.onend=()=>setListening(false);recognitionRef.current=r;try{r.start();setListening(true);}catch{setListening(false);setError("Microphone could not start. Check microphone permission.");}};
 const initializeNoir=()=>{setIntroVisible(false);const AudioContextClass=window.AudioContext||(window as any).webkitAudioContext;if(AudioContextClass){const context=audioContextRef.current||(audioContextRef.current=new AudioContextClass());void context.resume();}void speak("Hello. I am N.O.I.R. Your personal intelligence system is online. What would you like me to take care of?");};
 const suggestions=[{label:"Research",icon:Globe2,prompt:"Research "},{label:"Write code",icon:Code2,prompt:"Help me write "},{label:"Create",icon:ImagePlus,prompt:"Help me create "},{label:"Plan my day",icon:Sparkles,prompt:"Help me plan my day"}];
 const state:PlanetState=listening?"listening":loading?"thinking":speaking?"speaking":"idle";
 return <section className="intelligence-view">{messages.length===0?<div className="welcome-stage"><div className="ambient-orbit orbit-one"/><div className="ambient-orbit orbit-two"/><PlanetCore state={state}/><div className="welcome-brand">N<span>.</span>O<span>.</span>I<span>.</span>R<span>.</span></div><div className="welcome-subtitle">NEURAL ORCHESTRATION <i/> INTELLIGENCE <i/> RESPONSE</div><div className="horizon-line"><span/></div><h1>{listening?"I'm listening.":loading?"Thinking.":speaking?"Speaking.":"At your command."}</h1><p className="welcome-copy">What would you like me to take care of?</p><div className="suggestion-row">{suggestions.map(({label,icon:Icon,prompt})=><button key={label} onClick={()=>{setInput(prompt);inputRef.current?.focus();}}><Icon size={15}/>{label}</button>)}</div></div>:<div className="conversation-stream"><div className="conversation-core"><PlanetCore state={state} compact/><span>{loading?"PROCESSING":listening?"LISTENING":speaking?"SPEAKING":"READY"}</span></div>{messages.map(m=><article key={m.id} className={`message-row ${m.role}`}><div className="message-avatar">{m.role==="assistant"?<Bot size={17}/>:<User size={17}/>}</div><div className="message-body"><div className="message-meta">{m.role==="assistant"?"N.O.I.R.":"YOU"}<span>{m.timestamp}</span></div><p>{m.content}</p></div></article>)}{loading&&<div className="thinking-line"><span/><span/><span/> N.O.I.R. is processing</div>}<div ref={bottomRef}/></div>}
 <div className="command-dock"><div className="dock-topline"><span><AudioLines size={14}/> COMMAND INTERFACE</span><span className={online?"dock-online":"dock-local"}><i/>{online?"CONNECTED":"LOCAL MODE"}</span></div> {skills.length>0&&<div className="skill-picker-row"><span>ACTIVE SKILL</span><select className="noir-skill-select" value={selectedSkill} onChange={e=>setSelectedSkill(e.target.value)} aria-label="Choose N.O.I.R. skill"><option value="">General assistant</option>{skills.map(s=><option key={s.skill_id} value={s.skill_id}>{s.name}</option>)}</select></div>}
<div className="command-field"><button className={`voice-button ${listening?"recording":""}`} onClick={toggleVoice} title={listening?"Stop listening":speaking?"Stop speaking":"Start voice conversation"}>{listening?<Square size={17}/>:<Mic size={19}/>}</button><textarea ref={inputRef} rows={1} value={input} onChange={e=>setInput(e.target.value)} placeholder={listening?"Listening…":"Speak or type a command…"} onKeyDown={e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();void sendMessage(input);}}}/><button className="voice-button" onClick={()=>{setVoiceEnabled(v=>!v);window.speechSynthesis?.cancel();try{audioSourceRef.current?.stop();}catch{};audioSourceRef.current=null;setSpeaking(false);}} title={voiceEnabled?"Mute spoken replies":"Enable spoken replies"}>{voiceEnabled?<Volume2 size={17}/>:<VolumeX size={17}/>}</button>{input.trim()?<button className="send-button" onClick={()=>void sendMessage(input)} disabled={loading}><ArrowUp size={19}/></button>:<span className="dock-hint">ENTER ↵</span>}</div>{error&&<div className="inline-error"><span>{error}</span><button onClick={()=>setError("")} aria-label="Dismiss"><X size={14}/></button>{lastPrompt&&<button onClick={()=>void sendMessage(lastPrompt)} aria-label="Retry"><RefreshCw size={13}/></button>}</div>}<div className="dock-caption">N.O.I.R. may make mistakes. Verify important actions.</div></div>{introVisible&&<SystemWelcome online={online} onInitialize={initializeNoir}/>}</section>;
};
