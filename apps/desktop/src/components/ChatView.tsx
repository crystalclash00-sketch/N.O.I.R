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
 const mediaRecorderRef=useRef<MediaRecorder|null>(null);
 const mediaStreamRef=useRef<MediaStream|null>(null);
 const audioContextRef=useRef<AudioContext|null>(null);
 const audioSourceRef=useRef<AudioBufferSourceNode|null>(null);
 const audioElementRef=useRef<HTMLAudioElement|null>(null);
 const speechAbortRef=useRef<AbortController|null>(null);
 const speechEpochRef=useRef(0);
 const elevenLabsUnavailableRef=useRef(false);

 useEffect(()=>{bottomRef.current?.scrollIntoView({behavior:"smooth"});},[messages,loading]);
 useEffect(()=>{let active=true;api.getSkills().then(r=>{if(active)setSkills(r.skills);}).catch(()=>{});return()=>{active=false;};},[]);
 useEffect(()=>()=>{recognitionRef.current?.stop?.();try{mediaRecorderRef.current?.stop();}catch{};mediaStreamRef.current?.getTracks().forEach(track=>track.stop());window.speechSynthesis?.cancel();speechAbortRef.current?.abort();audioElementRef.current?.pause();try{audioSourceRef.current?.stop();}catch{};void audioContextRef.current?.close();},[]);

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


 const playElevenLabsStream=async(text:string)=>{
  const controller=new AbortController();
  speechAbortRef.current=controller;
  const response=await api.streamObsidianVoice(text,api.getVoiceSpeed(),controller.signal);
  const mediaSourceSupported=typeof MediaSource!=="undefined"&&MediaSource.isTypeSupported("audio/mpeg");
  const audio=new Audio();
  audio.preload="auto";
  audioElementRef.current=audio;
  let objectUrl="";
  try{
  if(mediaSourceSupported){
   const mediaSource=new MediaSource();
   objectUrl=URL.createObjectURL(mediaSource);
   audio.src=objectUrl;
   await new Promise<void>((resolve,reject)=>{
    let settled=false;
    const finish=(error?:Error)=>{
     if(settled)return;
     settled=true;
     audio.onended=null;
     audio.onerror=null;
     controller.signal.removeEventListener("abort",onAbort);
     if(error)reject(error);else resolve();
    };
    const onAbort=()=>finish(new Error("Speech playback stopped."));
    audio.onended=()=>finish();
    audio.onerror=()=>finish(new Error("The streamed audio could not be decoded by this device."));
    controller.signal.addEventListener("abort",onAbort,{once:true});
    mediaSource.addEventListener("sourceopen",async()=>{
     try{
      const sourceBuffer=mediaSource.addSourceBuffer("audio/mpeg");
      const reader=response.body!.getReader();
      let started=false;
      const appendChunk=(chunk:Uint8Array)=>new Promise<void>((res,rej)=>{
       const onUpdate=()=>{sourceBuffer.removeEventListener("updateend",onUpdate);sourceBuffer.removeEventListener("error",onError);res();};
       const onError=()=>{sourceBuffer.removeEventListener("updateend",onUpdate);sourceBuffer.removeEventListener("error",onError);rej(new Error("Audio buffer append failed."));};
       sourceBuffer.addEventListener("updateend",onUpdate,{once:true});
       sourceBuffer.addEventListener("error",onError,{once:true});
       sourceBuffer.appendBuffer(chunk.buffer.slice(chunk.byteOffset,chunk.byteOffset+chunk.byteLength) as ArrayBuffer);
      });
      while(true){
       const {value,done}=await reader.read();
       if(done)break;
       if(controller.signal.aborted)throw new Error("Speech playback stopped.");
       if(value?.length){
        await appendChunk(value);
        if(!started){
         started=true;
         await audio.play();
         setSpeaking(true);
        }
       }
      }
      if(!started)throw new Error("ElevenLabs returned an empty audio stream.");
      if(mediaSource.readyState==="open"){
       if(sourceBuffer.updating)await new Promise<void>(resolveUpdate=>sourceBuffer.addEventListener("updateend",()=>resolveUpdate(),{once:true}));
       mediaSource.endOfStream();
      }
     }catch(error){finish(error instanceof Error?error:new Error("Audio streaming failed."));}
    },{once:true});
   });
  }else{
   const blob=await response.blob();
   objectUrl=URL.createObjectURL(blob);
   audio.src=objectUrl;
   await new Promise<void>((resolve,reject)=>{
    audio.onended=()=>resolve();
    audio.onerror=()=>reject(new Error("Audio playback failed on this device."));
    controller.signal.addEventListener("abort",()=>{audio.pause();reject(new Error("Speech playback stopped."));},{once:true});
    void audio.play().then(()=>setSpeaking(true)).catch(reject);
   });
  }
  }finally{
   audio.pause();
   if(objectUrl)URL.revokeObjectURL(objectUrl);
   if(speechAbortRef.current===controller)speechAbortRef.current=null;
   if(audioElementRef.current===audio)audioElementRef.current=null;
   setSpeaking(false);
  }
 };

 const speak=async(text:string)=>{
  if(!voiceEnabled)return;
  const speechEpoch=speechEpochRef.current;
  try{
   const AudioContextClass=window.AudioContext||(window as any).webkitAudioContext;
   if(!AudioContextClass)throw new Error("This device does not support local audio playback.");
   const context=audioContextRef.current||(audioContextRef.current=new AudioContextClass());
   const resumed=context.resume();
   window.speechSynthesis?.cancel();
   try{audioSourceRef.current?.stop();}catch{}
   audioSourceRef.current=null;
   const selectedEngine=api.getVoiceEngine();
   if(selectedEngine==="elevenlabs"&&!elevenLabsUnavailableRef.current){
    setVoiceEngineLabel("ELDRIN · LIVE");
    await playElevenLabsStream(text);
    return;
   }
   const blob=await api.synthesizeObsidianVoice(text,api.getVoice(),api.getVoiceSpeed(),selectedEngine==="elevenlabs"?"local":selectedEngine);
   setVoiceEngineLabel(selectedEngine==="elevenlabs"?(elevenLabsUnavailableRef.current?"LOCAL FALLBACK":"ELDRIN · LIVE"):selectedEngine==="fish_audio"?"FISH AUDIO CLOUD":"LOCAL NEURAL");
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
   if(speechEpoch!==speechEpochRef.current)return;
   let cloudFailure="";
   if(api.getVoiceEngine()==="elevenlabs")elevenLabsUnavailableRef.current=true;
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
  speechEpochRef.current+=1;
  speechAbortRef.current?.abort();
  speechAbortRef.current=null;
  audioElementRef.current?.pause();
  audioElementRef.current=null;
  try{audioSourceRef.current?.stop();}catch{}
  audioSourceRef.current=null;
  window.speechSynthesis?.cancel();
  setSpeaking(false);
 };

 const sendMessage=async(value:string)=>{
  const prompt=value.trim();
  if(!prompt||loading)return;
  stopSpeaking();
  elevenLabsUnavailableRef.current=false;
  setLastPrompt(prompt);
  setInput("");
  setError("");
  const assistantId=`a-${Date.now()}`;
  const timestamp=new Date().toLocaleTimeString();
  setMessages(p=>[...p,{id:`u-${Date.now()}`,role:"user",content:prompt,timestamp},{id:assistantId,role:"assistant",content:"",timestamp}]);
  setLoading(true);
  let answer="";
  let speechBuffer="";
  let speechChain=Promise.resolve();
  const speechEpoch=speechEpochRef.current;
  const queueSpeech=(segment:string)=>{
   const clean=segment.trim();
   if(!clean)return;
   speechChain=speechChain.then(()=>{
    if(speechEpoch!==speechEpochRef.current||!voiceEnabled)return;
    return speak(clean);
   });
  };
  try{
   const result=await api.streamChatMessage(prompt,chunk=>{
    answer+=chunk;
    setMessages(p=>p.map(m=>m.id===assistantId?{...m,content:answer}:m));
    if(voiceEnabled&&api.getVoiceEngine()==="elevenlabs"){
     speechBuffer+=chunk;
     const sentences=speechBuffer.split(/(?<=[.!?।])\s+/);
     if(sentences.length>1){speechBuffer=sentences.pop()||"";sentences.forEach(queueSpeech);}
    }
   },undefined,selectedSkill||undefined,api.getProvider());
   setMessages(p=>p.map(m=>m.id===assistantId?{...m,content:answer||"The model returned an empty response.",model:result.model}:m));
   if(api.getVoiceEngine()==="elevenlabs"&&voiceEnabled){
    if(speechBuffer.trim())queueSpeech(speechBuffer);
    void speechChain.catch(()=>{});
   }else if(answer.trim())void speak(answer);
  }catch(e){
   setMessages(p=>p.filter(m=>m.id!==assistantId||m.content.length>0));
   setError(e instanceof Error?e.message:"Unable to reach N.O.I.R. services.");
  }finally{
   setLoading(false);
   inputRef.current?.focus();
  }
 };

 const startRecorderFallback=async()=>{
  if(!navigator.mediaDevices?.getUserMedia||typeof MediaRecorder==="undefined"){
   setError("This Android WebView cannot access the microphone. Update Android System WebView or use text input.");
   return;
  }
  try{
   const stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true}});
   const mimeType=MediaRecorder.isTypeSupported("audio/webm;codecs=opus")?"audio/webm;codecs=opus":MediaRecorder.isTypeSupported("audio/mp4")?"audio/mp4":"";
   const recorder=new MediaRecorder(stream,mimeType?{mimeType}:undefined);
   const chunks:BlobPart[]=[];
   mediaStreamRef.current=stream;
   mediaRecorderRef.current=recorder;
   recorder.ondataavailable=event=>{if(event.data.size)chunks.push(event.data);};
   recorder.onerror=()=>{setListening(false);setError("Android microphone recording failed. Check app microphone permission.");};
   recorder.onstop=async()=>{
    setListening(false);
    stream.getTracks().forEach(track=>track.stop());
    mediaStreamRef.current=null;
    mediaRecorderRef.current=null;
    const audio=new Blob(chunks,{type:recorder.mimeType||"audio/webm"});
    if(audio.size<128){setError("No clear audio was captured. Tap the microphone and try again.");return;}
    try{
     setLoading(true);
     const result=await api.transcribeAudio(audio);
     if(!result.success||!result.text?.trim())throw new Error("No speech was recognized. Try again closer to the microphone.");
     await sendMessage(result.text.trim());
    }catch(error){setError(error instanceof Error?error.message:"Voice transcription failed.");setLoading(false);}
   };
   recorder.start();
   setListening(true);
   setError("");
  }catch(error){
   setListening(false);
   setError(error instanceof Error?error.message:"Microphone permission was denied or unavailable.");
  }
 };

 const toggleVoice=()=>{
  if(speaking){stopSpeaking();return;}
  const SR=(window as any).SpeechRecognition||(window as any).webkitSpeechRecognition;
  if(!SR){
   if(listening){try{mediaRecorderRef.current?.stop();}catch{setListening(false);}return;}
   void startRecorderFallback();
   return;
  }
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
