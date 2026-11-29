import React from "react";

export type PlanetState = "idle" | "listening" | "thinking" | "speaking";
interface PlanetCoreProps { state?: PlanetState; compact?: boolean; }

export const PlanetCore: React.FC<PlanetCoreProps> = ({ state = "idle", compact = false }) => (
  <div className={`planet-stage planet-${state} ${compact ? "planet-compact" : ""}`} role="img" aria-label={`N.O.I.R. intelligence core: ${state}`}>
    <div className="planet-aura"/>
    <div className="planet-orbit orbit-x"><i/></div>
    <div className="planet-orbit orbit-y"><i/></div>
    <div className="planet-orbit orbit-z"><i/></div>
    <div className="planet-body">
      <div className="planet-atmosphere"/>
      <div className="planet-land land-a"/><div className="planet-land land-b"/><div className="planet-land land-c"/>
      <div className="planet-shine"/><span className="planet-insignia">N</span>
    </div>
    <div className="planet-particle particle-a"/><div className="planet-particle particle-b"/><div className="planet-particle particle-c"/>
  </div>
);
