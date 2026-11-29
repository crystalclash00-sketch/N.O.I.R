import React, { useEffect, useRef, useState } from "react";
import { ArrowUp, AudioLines, Globe2, ImagePlus, Code2, Sparkles, Mic, Square, X, Bot, User, RefreshCw, Volume2, VolumeX } from "lucide-react";
import { api, ChatMessage } from "../api/client";
import { PlanetCore, PlanetState } from "./PlanetCore";
import { SystemWelcome } from "./SystemWelcome";
import "../theme/voice-hud.css";

interface ChatViewProps { online: boolean; }

export const ChatView: React.FC<ChatViewProps> = ({ online }) => {
 const [messages,setMessages]=useState<ChatMessage[]>([]);
 const [input,setInput]=useState("");
 const [loading,setLoading]=useState(false);
 const [listening,setListening]=useState(false);
 const [speaking,setSpeaking]=useState(false);
 const [voiceEnabled,setVoiceEnabled]=useState(true);
 const [voiceEngineLabel,setVoiceEngineLabel]=useState("LOCAL NEURAL");
 const [error,setError]=useState("");
 const [lastPrompt,setLastPrompt]=useState("");
 const [introVisible,setIntroVisible]=useState(true);
 const [skills,setSkills]=useState<Array<{skill_id:string;name:string;category:string}>>([]);
 const [selectedSkill,setSelectedSkill]=useState("");
 const bottomRef=useRef<HTMLDivElement>(null);
 const inputRef=useRef<HTMLTextAreaElement>(null);
 const recognitionRef=useRef<any>(null);
 const audioContextRef=useRef<AudioContext|null>(null);
 const audioSourceRef=useRef<AudioBufferSourceNode|null>(null);

 useEffect(()=>{bottomRef.current?.scrollIntoView({behavior:"smooth"});},[messages,loading]);
 useEffect(()=>{let active=true;api.getSkills().then(r=>{if(active)setSkills(r.skills);}).catch(()=>{});return()=>{active=false;};},[]);
 useEffect(()=>()=>{recognitionRef.current?.stop?.();window.speechSynthesis?.cancel();try{audioSourceRef.current?.stop();}catch{};void audioContextRef.current?.close();},[]);

 const speakWithDeviceVoice=(text:string)=>new Promise<void>((resolve,reject)=>{
  const synth=window.speechSynthesis;
  if(!synth||typeof SpeechSynthesisUtterance==="undefined"){
   reject(new Error("This device has no available speech-synthesis engine."));
   return;
  }
  synth.cancel();
  const utterance=new SpeechSynthesisUtterance(text);
  const voices=synth.getVoices();
  const hasBengali=/[\u0980-\u09ff]/.test(text);
  const language=hasBengali?"bn-BD":(navigator.language||"en-US").toLowerCase();
  const languageCode=language.split("-")[0];
  const selected=voices.find(v=>v.lang.toLowerCase()===language)
   ||voices.find(v=>v.lang.toLowerCase().startsWith(languageCode+"-"))
   ||(!hasBengali?voices.find(v=>v.lang.toLowerCase().startsWith("en")):undefined);
  if(selected){utterance.voice=selected;utterance.lang=selected.lang;}
  else utterance.lang=language;
  utterance.rate=0.96;
  utterance.pitch=0.92;
  utterance.volume=1;
  utterance.onstart=()=>setSpeaking(true);
  utterance.onend=()=>{setSpeaking(false);resolve();};
  utterance.onerror=(event)=>{setSpeaking(false);reject(new Error(event.error||"Device speech playback failed."));};
  synth.speak(utterance);
 });

 const speak=async(text:string)=>{
  if(!voiceEnabled)return;
  try{
   const AudioContextClass=window.AudioContext||(window as any).webkitAudioContext;
   if(!AudioContextClass)throw new Error("This device does not support local audio playback.");
   const context=audioContextRef.current||(audioContextRef.current=new AudioContextClass());
   const resumed=context.resume();
   window.speechSynthesis?.cancel();
   try{audioSourceRef.current?.stop();}catch{}
   audioSourceRef.current=null;
   const selectedEngine=api.getVoiceEngine();
   const blob=await api.synthesizeObsidianVoice(text);
   setVoiceEngineLabel(selectedEngine==="elevenlabs"?"ELEVENLABS CLOUD":selectedEngine==="fish_audio"?"FISH AUDIO CLOUD":"LOCAL NEURAL");
   await resumed;
   const decoded=await context.decodeAudioData(await blob.arrayBuffer());
   const source=context.createBufferSource();
   source.buffer=decoded;
   source.connect(context.destination);
   source.onended=()=>{if(audioSourceRef.current===source){audioSourceRef.current=null;setSpeaking(false);}};
   audioSourceRef.current=source;
   source.start(0);
   setSpeaking(true);
  }catch(localError){
   let cloudFailure="";
   if(api.getVoiceEngine()!=="local"){
    cloudFailure=localError instanceof Error?localError.message:"The selected cloud voice failed.";
    try{
     const fallbackBlob=await api.synthesizeObsidianVoice(text,api.getVoice(),api.getVoiceSpeed(),"local");
     const AudioContextClass=window.AudioContext||(window as any).webkitAudioContext;
     if(!AudioContextClass)throw new Error("This device does not support local audio playback.");
     const fallbackContext=audioContextRef.current||(audioContextRef.current=new AudioContextClass());
     await fallbackContext.resume();
     const decoded=await fallbackContext.decodeAudioData(await fallbackBlob.arrayBuffer());
     const source=fallbackContext.createBufferSource();
     source.buffer=decoded;
     source.connect(fallbackContext.destination);
     source.onended=()=>{if(audioSourceRef.current===source){audioSourceRef.current=null;setSpeaking(false);}};
     audioSourceRef.current=source;
     source.start(0);
     setVoiceEngineLabel("LOCAL FALLBACK");
     setSpeaking(true);
     setError(`The selected cloud voice was unavailable (${cloudFailure}). N.O.I.R. continued with its offline voice.`);
     return;
    }catch(fallbackError){
     cloudFailure+=`; offline voice fallback: ${fallbackError instanceof Error?fallbackError.message:"unavailable"}`;
    }
   }
   try{
    setVoiceEngineLabel("DEVICE VOICE");
    await speakWithDeviceVoice(text);
    setError(cloudFailure
     ?`Cloud and local neural speech were unavailable (${cloudFailure}); N.O.I.R. used your device voice.`
     :"Local neural speech was unavailable, so N.O.I.R. used your device's speech voice.");
   }catch(deviceError){
    setSpeaking(false);
    const detail=deviceError instanceof Error?deviceError.message:(localError instanceof Error?localError.message:"Unknown audio error");
    setError(`N.O.I.R. could not speak this reply: ${cloudFailure?cloudFailure+"; ":""}${detail}`);
   }
  }
 };

 const stopSpeaking=()=>{
  try{audioSourceRef.current?.stop();}catch{}
  audioSourceRef.current=null;
  window.speechSynthesis?.cancel();
  setSpeaking(false);
 };

 const sendMessage=async(value:string)=>{
  const prompt=value.trim();
  if(!prompt||loading)return;
  stopSpeaking();
  setLastPrompt(prompt);
  setInput("");
  setError("");
  const assistantId=`a-${Date.now()}`;
  const timestamp=new Date().toLocaleTimeString();
  setMessages(p=>[...p,{id:`u-${Date.now()}`,role:"user",content:prompt,timestamp},{id:assistantId,role:"assistant",content:"",timestamp}]);
  setLoading(true);
  let answer="";
  try{
   const result=await api.streamChatMessage(prompt,chunk=>{
    answer+=chunk;
    setMessages(p=>p.map(m=>m.id===assistantId?{...m,content:answer}:m));
   },undefined,selectedSkill||undefined,api.getProvider());
   setMessages(p=>p.map(m=>m.id===assistantId?{...m,content:answer||"The model returned an empty response.",model:result.model}:m));
   if(answer.trim())void speak(answer);
  }catch(e){
   setMessages(p=>p.filter(m=>m.id!==assistantId||m.content.length>0));
   setError(e instanceof Error?e.message:"Unable to reach N.O.I.R. services.");
  }finally{
   setLoading(false);
   inputRef.current?.focus();
  }
 };

 const toggleVoice=()=>{
  if(speaking){stopSpeaking();return;}
  const SR=(window as any).SpeechRecognition||(window as any).webkitSpeechRecognition;
  if(!SR){setError("Speech recognition is not supported by this device or webview. Text input remains available.");return;}
  if(listening){recognitionRef.current?.stop();setListening(false);return;}
  const r=new SR();
  r.lang=navigator.language||"en-US";
  r.interimResults=true;
  r.continuous=false;
  r.onresult=(e:any)=>{
   let finalText="";
   for(let i=e.resultIndex;i<e.results.length;i++){
    const t=e.results[i][0].transcript;
    if(e.results[i].isFinal)finalText+=t;
    else setInput(t);
   }
   if(finalText.trim()){setInput(finalText.trim());void sendMessage(finalText.trim());}
  };
  r.onerror=()=>setListening(false);
  r.onend=()=>setListening(false);
  recognitionRef.current=r;
  try{r.start();setListening(true);}
  catch{setListening(false);setError("Microphone could not start. Check microphone permission.");}
 };

 const initializeNoir=()=>{
  setIntroVisible(false);
  const AudioContextClass=window.AudioContext||(window as any).webkitAudioContext;
  if(AudioContextClass){
   const context=audioContextRef.current||(audioContextRef.current=new AudioContextClass());
   void context.resume();
  }
  void speak("Hello. I am N.O.I.R. Your personal intelligence system is online. What would you like me to take care of?");
 };

 const suggestions=[
  {label:"Research",icon:Globe2,prompt:"Research "},
  {label:"Write code",icon:Code2,prompt:"Help me write "},
  {label:"Create",icon:ImagePlus,prompt:"Help me create "},
  {label:"Plan my day",icon:Sparkles,prompt:"Help me plan my day"}
 ];
 const state:PlanetState=listening?"listening":loading?"thinking":speaking?"speaking":"idle";
 const stateLabel=loading?"PROCESSING":listening?"LISTENING":speaking?"SPEAKING":"STANDBY";

 return <section className="intelligence-view">
  {messages.length===0
   ?<div className="welcome-stage">
     <div className="ambient-orbit orbit-one"/>
     <div className="ambient-orbit orbit-two"/>
     <PlanetCore state={state}/>
     <div className="welcome-brand">N<span>.</span>O<span>.</span>I<span>.</span>R<span>.</span></div>
     <div className="welcome-subtitle">NEURAL ORCHESTRATION <i/> INTELLIGENCE <i/> RESPONSE</div>
     <div className="horizon-line"><span/></div>
     <div className={`noir-state-line state-${state}`}><span className="state-indicator"/>{stateLabel}<span className="state-divider"/>VOICE · {voiceEngineLabel}</div>
     <h1>{listening?"I'm listening.":loading?"Thinking.":speaking?"Speaking.":"At your command."}</h1>
     <p className="welcome-copy">What would you like me to take care of?</p>
     <div className="suggestion-row">{suggestions.map(({label,icon:Icon,prompt})=><button key={label} onClick={()=>{setInput(prompt);inputRef.current?.focus();}}><Icon size={15}/>{label}</button>)}</div>
    </div>
   :<div className="conversation-stream">
     <div className="conversation-core">
      <PlanetCore state={state} compact/>
      <div className="conversation-core-meta">
       <span className="conversation-state-label">{stateLabel}</span>
       <span className="conversation-voice-label">VOICE · {voiceEngineLabel}</span>
       <div className={`voice-wave voice-wave-${state}`} aria-label={`Voice status: ${stateLabel.toLowerCase()}`}>
        {Array.from({length:13},(_,i)=><i key={i} style={{animationDelay:`${i*55}ms`}}/>)}
       </div>
      </div>
     </div>
     {messages.map(m=><article key={m.id} className={`message-row ${m.role}`}>
      <div className="message-avatar">{m.role==="assistant"?<Bot size={17}/>:<User size={17}/>}</div>
      <div className="message-body">
       <div className="message-meta">{m.role==="assistant"?"N.O.I.R.":"YOU"}<span>{m.timestamp}</span></div>
       <p>{m.content}</p>
      </div>
     </article>)}
     {loading&&<div className="thinking-line"><span/><span/><span/> N.O.I.R. is processing</div>}
     <div ref={bottomRef}/>
    </div>}
  <div className="command-dock">
   <div className="dock-topline">
    <span><AudioLines size={14}/> COMMAND INTERFACE</span>
    <span className={online?"dock-online":"dock-local"}><i/>{online?"CONNECTED":"BACKEND LINKING"}</span>
   </div>
   <div className="noir-voice-strip">
    <span className="voice-strip-indicator"><i/></span>
    <span className="voice-strip-state">{listening?"MICROPHONE ACTIVE":speaking?"VOICE OUTPUT ACTIVE":"VOICE SYSTEM READY"}</span>
    <span className="voice-strip-engine">{voiceEngineLabel}</span>
   </div>
   {skills.length>0&&<div className="skill-picker-row"><span>ACTIVE SKILL</span><select className="noir-skill-select" value={selectedSkill} onChange={e=>setSelectedSkill(e.target.value)} aria-label="Choose N.O.I.R. skill"><option value="">General assistant</option>{skills.map(s=><option key={s.skill_id} value={s.skill_id}>{s.name}</option>)}</select></div>}
   <div className="command-field">
    <button className={`voice-button ${listening?"recording":""}`} onClick={toggleVoice} title={listening?"Stop listening":speaking?"Stop speaking":"Start voice conversation"}>{listening?<Square size={17}/>:<Mic size={19}/>}</button>
    <textarea ref={inputRef} rows={1} value={input} onChange={e=>setInput(e.target.value)} placeholder={listening?"Listening…":"Speak or type a command…"} onKeyDown={e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();void sendMessage(input);}}}/>
    <button className="voice-button" onClick={()=>{if(voiceEnabled)stopSpeaking();setVoiceEnabled(v=>!v);}} title={voiceEnabled?"Mute spoken replies":"Enable spoken replies"}>{voiceEnabled?<Volume2 size={17}/>:<VolumeX size={17}/>}</button>
    {input.trim()?<button className="send-button" onClick={()=>void sendMessage(input)} disabled={loading}><ArrowUp size={19}/></button>:<span className="dock-hint">ENTER ↵</span>}
   </div>
   {error&&<div className="inline-error"><span>{error}</span><button onClick={()=>setError("")} aria-label="Dismiss"><X size={14}/></button>{lastPrompt&&<button onClick={()=>void sendMessage(lastPrompt)} aria-label="Retry"><RefreshCw size={13}/></button>}</div>}
   <div className="dock-caption">N.O.I.R. may make mistakes. Verify important actions.</div>
  </div>
  {introVisible&&<SystemWelcome online={online} onInitialize={initializeNoir}/>}
 </section>;
};
