import React from "react";
import { AudioLines, ChevronRight, Cpu, Orbit, Radio, ShieldCheck } from "lucide-react";
import { PlanetCore } from "./PlanetCore";

interface SystemWelcomeProps {
  online: boolean;
  onInitialize: () => void;
}

/**
 * Cinematic, original N.O.I.R. startup sequence.
 * Audio begins only after the user's tap because mobile browsers block autoplay.
 */
export const SystemWelcome: React.FC<SystemWelcomeProps> = ({ online, onInitialize }) => (
  <div className="system-welcome" role="dialog" aria-modal="true" aria-label="N.O.I.R. system initialization">
    <div className="welcome-grid"/>
    <div className="welcome-vignette"/>
    <header className="boot-header">
      <div className="boot-brand">
        <img src="/noir-logo.svg" alt="" />
        <span>N.O.I.R.<small>NEURAL ORCHESTRATION INTELLIGENCE RESPONSE</small></span>
      </div>
      <div className="boot-status"><i className={online ? "connected" : ""}/>{online ? "CORE LINK ESTABLISHED" : "LOCAL CORE STANDBY"}</div>
    </header>

    <div className="boot-center">
      <div className="boot-orbit-ring boot-ring-a"/>
      <div className="boot-orbit-ring boot-ring-b"/>
      <div className="boot-crosshair crosshair-a"/>
      <div className="boot-crosshair crosshair-b"/>
      <div className="boot-core-wrap">
        <div className="boot-scan"/>
        <PlanetCore state="idle"/>
      </div>
      <div className="boot-readout readout-left"><span>CORE SIGNATURE</span><b>NOIR-01 / OBSIDIAN</b><i>NEURAL MATRIX STABLE</i></div>
      <div className="boot-readout readout-right"><span>PROCESSING MODE</span><b>ADAPTIVE INTELLIGENCE</b><i>VOICE INTERFACE READY</i></div>
      <div className="boot-coordinates">07° N.O.I.R. <span>•</span> SYSTEM NODE 001</div>
    </div>

    <section className="boot-introduction">
      <div className="boot-eyebrow"><span/> PERSONAL INTELLIGENCE SYSTEM <span/></div>
      <h1>HELLO, <em>MASTER.</em></h1>
      <p>I am N.O.I.R. Your personal ultra-advanced AI.</p>
      <div className="boot-capabilities">
        <span><Cpu/> INTELLIGENCE</span>
        <span><Orbit/> MULTIMODAL CORE</span>
        <span><Radio/> VOICE READY</span>
        <span><ShieldCheck/> OWNER CONTROL</span>
      </div>
      <button className="boot-initialize" onClick={onInitialize}>
        <AudioLines size={17}/><span>INITIALIZE N.O.I.R.<small>ACTIVATE VOICE INTERFACE</small></span><ChevronRight size={19}/>
      </button>
      <div className="boot-promise">DESIGNED FOR 24/7 AVAILABILITY <i/> SYSTEM STATUS DEPENDS ON DEVICE & SERVICE AVAILABILITY</div>
    </section>

    <footer className="boot-footer"><span>OBSIDIAN INTERFACE <b>V.01</b></span><span>SECURE SESSION <i/></span></footer>
  </div>
);
