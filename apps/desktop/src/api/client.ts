/**
 * N.O.I.R. First-Party API Client — v1.1.0
 *
 * Universal TypeScript client powering both Windows Desktop (Tauri)
 * and Android Mobile (Capacitor) applications.
 *
 * Fixes applied:
 *  - Auto-loads API key & base URL from localStorage on construction
 *  - Saves settings to localStorage on change
 *  - Provides meaningful error messages distinguishing network vs auth vs server errors
 *  - Surfaces backend error detail JSON in thrown Error messages
 *  - Backend URL auto-detected: Tauri uses http://localhost:8000, web dev uses localhost:8000
 */

export interface SystemHealth {
  system: string;
  version: string;
  status: string;
  cpu_percent: number;
  ram: { total_gb: number; available_gb: number; used_percent: number };
  disk_c: { total_gb: number; free_gb: number };
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  model?: string;
  timestamp: string;
}

export interface SkillSummary { skill_id: string; name: string; category: string; description: string; }

export interface AgendaData {
  user_id: string;
  briefing: string;
  total_items: number;
  routines: Array<{ routine_id: string; title: string; time_of_day: string; recurrence: string }>;
  reminders: Array<{ reminder_id: string; message: string; due_at: string; priority: string; is_completed: boolean }>;
}

const STORAGE_KEY_URL = "noir_api_base_url";
const STORAGE_KEY = "noir_api_key";
const STORAGE_KEY_VOICE = "noir_voice_id";
const STORAGE_KEY_VOICE_SPEED = "noir_voice_speed";
const STORAGE_KEY_VOICE_ENGINE = "noir_voice_engine";
const STORAGE_KEY_VOICE_ENGINE_MIGRATION = "noir_voice_engine_eldrin_migrated";
const STORAGE_KEY_PROVIDER = "noir_ai_provider";
// Set VITE_NOIR_API_BASE_URL at build time for hosted/mobile deployments.
// localhost is only valid when the backend runs on the same computer.
const BUILD_API_URL = (import.meta as any).env?.VITE_NOIR_API_BASE_URL as string | undefined;
// The Windows sidecar binds explicitly to IPv4 loopback. Avoid localhost resolving
// to ::1 on Windows while the backend is only listening on 127.0.0.1.
const IS_TAURI_DESKTOP =
  typeof window !== "undefined" && "__TAURI_INTERNALS__" in window;
const IS_ANDROID = typeof navigator !== "undefined" && /Android/i.test(navigator.userAgent);
const DEFAULT_BASE_URL =
  BUILD_API_URL || (IS_TAURI_DESKTOP ? "http://127.0.0.1:8000" : IS_ANDROID ? "" : "http://localhost:8000");

function loadFromStorage(key: string, fallback: string): string {
  try {
    return localStorage.getItem(key) || fallback;
  } catch {
    return fallback;
  }
}

export class NoirApiClient {
  private baseUrl: string;
  private apiKey: string;

  constructor(baseUrl?: string, apiKey?: string) {
    let configuredUrl = (baseUrl || loadFromStorage(STORAGE_KEY_URL, DEFAULT_BASE_URL)).replace(/\/+$/, "");
    // Migrate an older saved Windows default that used "localhost" to the exact
    // IPv4 address used by the bundled sidecar. Preserve any custom owner URL.
    if (IS_TAURI_DESKTOP && configuredUrl === "http://localhost:8000") {
      configuredUrl = "http://127.0.0.1:8000";
      try { localStorage.setItem(STORAGE_KEY_URL, configuredUrl); } catch { /* sandboxed */ }
    }
    this.baseUrl = configuredUrl;
    this.apiKey = apiKey || loadFromStorage(STORAGE_KEY, "");
  }

  setApiKey(key: string): void {
    this.apiKey = key;
    try { localStorage.setItem(STORAGE_KEY, key); } catch { /* sandboxed */ }
  }

  setBaseUrl(url: string): void {
    this.baseUrl = url.replace(/\/+$/, "");
    try { localStorage.setItem(STORAGE_KEY_URL, this.baseUrl); } catch { /* sandboxed */ }
  }

  getBaseUrl(): string { return this.baseUrl; }
  getApiKey(): string { return this.apiKey; }

  getProvider(): string { return loadFromStorage(STORAGE_KEY_PROVIDER, "local"); }
  setProvider(provider: string): void {
    if (!["local", "gemini", "openai", "claude", "grok", "deepseek"].includes(provider)) throw new Error("Unsupported N.O.I.R. provider.");
    try { localStorage.setItem(STORAGE_KEY_PROVIDER, provider); } catch { /* sandboxed */ }
  }

  async getProviders(): Promise<{ providers: Array<{ id: string; name: string; configured: boolean; model?: string; availability?: string }> }> {
    return this.request(`${this.baseUrl}/api/v1/providers`, { headers: this.headers() });
  }

  getVoiceEngine(): string {
    try {
      if (localStorage.getItem(STORAGE_KEY_VOICE_ENGINE_MIGRATION) !== "1") {
        const previous = localStorage.getItem(STORAGE_KEY_VOICE_ENGINE);
        // The owner explicitly requested Eldrin as the new default. Preserve a
        // different cloud provider, but migrate the old local default once.
        if (!previous || previous === "local") localStorage.setItem(STORAGE_KEY_VOICE_ENGINE, "elevenlabs");
        localStorage.setItem(STORAGE_KEY_VOICE_ENGINE_MIGRATION, "1");
      }
    } catch { /* restricted storage: use the in-memory default */ }
    return loadFromStorage(STORAGE_KEY_VOICE_ENGINE, "elevenlabs");
  }
  setVoiceEngine(engine: string): void {
    if (!["local", "elevenlabs", "fish_audio"].includes(engine)) throw new Error("Unsupported N.O.I.R. voice engine.");
    try { localStorage.setItem(STORAGE_KEY_VOICE_ENGINE, engine); } catch { /* sandboxed */ }
  }

  getVoice(): string { return loadFromStorage(STORAGE_KEY_VOICE, "am_onyx"); }
  setVoice(voice: string): void {
    if (!["am_onyx", "am_michael", "bm_george"].includes(voice)) throw new Error("Unsupported N.O.I.R. voice.");
    try { localStorage.setItem(STORAGE_KEY_VOICE, voice); } catch { /* sandboxed */ }
  }
  getVoiceSpeed(): number {
    const value = Number(loadFromStorage(STORAGE_KEY_VOICE_SPEED, "0.92"));
    return Number.isFinite(value) ? Math.min(1.1, Math.max(0.85, value)) : 0.92;
  }
  setVoiceSpeed(speed: number): void {
    if (!Number.isFinite(speed) || speed < 0.85 || speed > 1.1) throw new Error("Voice speed must be between 0.85 and 1.10.");
    try { localStorage.setItem(STORAGE_KEY_VOICE_SPEED, String(speed)); } catch { /* sandboxed */ }
  }

  private headers(): HeadersInit {
    const h: Record<string, string> = {
      "Content-Type": "application/json",
    };
    if (this.apiKey) {
      h["Authorization"] = `Bearer ${this.apiKey}`;
    }
    return h;
  }

  /** Shared fetch wrapper with structured error reporting. */
  private async request<T>(input: RequestInfo, init?: RequestInit): Promise<T> {
    if (!this.baseUrl) throw new Error("Connect N.O.I.R. to your PC first: open Settings and enter the PC backend URL.");
    let res: Response;
    try {
      res = await fetch(input, init);
    } catch (networkErr: any) {
      throw new Error(
        `N.O.I.R. backend unreachable at ${this.baseUrl}. ` +
        `On Android, localhost refers to the phone itself. In Settings, enter the PC LAN address and keep the PC backend running; use a private HTTPS endpoint for remote access. On Windows, install the build with the bundled backend sidecar. (${networkErr.message})`
      );
    }

    if (!res.ok) {
      let detail = res.statusText;
      try {
        const body = await res.json();
        detail = body.detail || body.error || JSON.stringify(body);
      } catch { /* non-JSON error body */ }
      if (res.status === 401) {
        throw new Error(
          `Authentication error (401): ${detail}. ` +
          `Go to Settings and enter your API key (noir_sk_...).`
        );
      }
      if (res.status === 403) {
        throw new Error(`Permission denied (403): ${detail}`);
      }
      throw new Error(`API error ${res.status}: ${detail}`);
    }

    return res.json() as Promise<T>;
  }

  async checkHealth(): Promise<SystemHealth> {
    return this.request<SystemHealth>(`${this.baseUrl}/api/v1/health`);
  }

  /** Wait briefly for the bundled desktop sidecar to finish booting. */
  async waitForBackend(timeoutMs: number = 45000): Promise<void> {
    if (!this.baseUrl) throw new Error("Connect N.O.I.R. to your PC first: open Settings and enter the PC backend URL.");
    const deadline = Date.now() + timeoutMs;
    let lastError = "No response from the local API.";
    while (Date.now() < deadline) {
      try {
        const response = await fetch(`${this.baseUrl}/api/v1/health`, { cache: "no-store" });
        if (response.ok) return;
        lastError = `API returned HTTP ${response.status}.`;
      } catch (error) {
        lastError = error instanceof Error ? error.message : String(error);
      }
      await new Promise(resolve => window.setTimeout(resolve, 700));
    }
    const platformHint = IS_ANDROID
      ? " On Android, the phone cannot launch the Windows Python sidecar. Set the PC LAN address in Settings and keep the PC awake with N.O.I.R. running."
      : IS_TAURI_DESKTOP
        ? " The Windows app expects its bundled backend on 127.0.0.1:8000. If this persists after installing the new Windows build, the bundled sidecar may still be missing or failing during startup."
        : " Start the local N.O.I.R. backend or configure its reachable URL.";
    throw new Error(`N.O.I.R. backend did not become ready at ${this.baseUrl}.${platformHint} Waited ${Math.round(timeoutMs / 1000)} seconds. Last check: ${lastError}`);
  }

  async transcribeAudio(audio: Blob): Promise<{ success: boolean; text: string; language?: string }> {
    if (!this.baseUrl) throw new Error("Connect N.O.I.R. to your PC first in Settings.");
    const response = await fetch(`${this.baseUrl}/api/v1/voice/transcribe`, {
      method: "POST",
      headers: {
        "Content-Type": audio.type || "audio/webm",
        ...(this.apiKey ? { Authorization: `Bearer ${this.apiKey}` } : {}),
      },
      body: audio,
    });
    if (!response.ok) {
      let detail = response.statusText;
      try { const body = await response.json(); detail = body.detail || body.error || detail; } catch { /* non-JSON response */ }
      throw new Error(`Voice transcription failed (${response.status}): ${detail}`);
    }
    return response.json() as Promise<{ success: boolean; text: string; language?: string }>;
  }

  async generateDeviceKey(name: string): Promise<any> {
    return this.request<any>(`${this.baseUrl}/api/v1/auth/keys/generate`, {
      method: "POST", headers: (this.baseUrl.startsWith("http://127.0.0.1:") || this.baseUrl.startsWith("http://localhost:")) ? { "Content-Type": "application/json" } : this.headers(),
      body: JSON.stringify({ name, scopes: ["chat", "tasks:read", "tasks:write", "memory:read", "memory:write", "secretary:read", "secretary:write", "study:read", "study:write", "tools:read", "voice:synthesize", "voice:transcribe", "device:sync"], expires_in_days: 365 }),
    });
  }

  async getDiagnostics(): Promise<any> {
    return this.request<any>(`${this.baseUrl}/api/v1/system/diagnostics`, { headers: this.headers() });
  }

  async getSkills(): Promise<{ skills: SkillSummary[]; count: number }> {
    return this.request<{ skills: SkillSummary[]; count: number }>(`${this.baseUrl}/api/v1/skills`, { headers: this.headers() });
  }

  async sendChatMessage(prompt: string, context?: Record<string, any>, skillId?: string): Promise<any> {
    return this.request<any>(`${this.baseUrl}/api/v1/chat`, {
      method: "POST",
      headers: this.headers(),
      body: JSON.stringify({ prompt, context: context || {}, skill_id: skillId || undefined }),
    });
  }

  /** Consume the backend's Server-Sent Events stream and forward real model tokens. */
  async streamChatMessage(
    prompt: string,
    onToken: (chunk: string) => void,
    context?: Record<string, any>,
    skillId?: string,
    provider: string = this.getProvider()
  ): Promise<{ model?: string }> {
    await this.waitForBackend();
    let res: Response;
    try {
      res = await fetch(`${this.baseUrl}/api/v1/chat`, {
        method: "POST",
        headers: this.headers(),
        body: JSON.stringify({ prompt, context: context || {}, stream: true, skill_id: skillId || undefined, provider, consent_external: provider !== "local", google_search: provider === "gemini" }),
      });
    } catch (networkErr: any) {
      throw new Error(`N.O.I.R. backend unreachable at ${this.baseUrl}. Check that the backend is running and that this device can reach its address. (${networkErr.message})`);
    }
    if (!res.ok) {
      let detail = res.statusText;
      try { const body = await res.json(); detail = body.detail || body.error || JSON.stringify(body); } catch { /* non-JSON response */ }
      throw new Error(`Chat stream failed (${res.status}): ${detail}`);
    }
    if ((res.headers.get("content-type") || "").includes("application/json")) {
      const payload = await res.json();
      const answer = typeof payload.response === "string" ? payload.response : "";
      if (!res.ok) throw new Error(payload.detail || payload.error || "Provider request failed.");
      if (answer) onToken(answer);
      return { model: payload.model || payload.model_used };
    }
    if (!res.body) throw new Error("This device does not support streaming responses.");
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let model: string | undefined;
    let streamError: string | undefined;
    const consume = (frame: string) => {
      const dataLine = frame.split("\n").find(line => line.startsWith("data: "));
      if (!dataLine) return;
      let event: any;
      try { event = JSON.parse(dataLine.slice(6)); } catch { return; }
      if (event.event === "token" && typeof event.chunk === "string") onToken(event.chunk);
      if (event.event === "done") model = event.model;
      if (event.event === "error") streamError = event.message || "The inference stream failed.";
    };
    try {
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const frames = buffer.split("\n\n");
        buffer = frames.pop() || "";
        for (const frame of frames) consume(frame);
      }
      buffer += decoder.decode();
      if (buffer.trim()) consume(buffer);
    } finally {
      reader.releaseLock();
    }
    if (streamError) throw new Error(streamError);
    return { model };
  }

  async getAgenda(): Promise<AgendaData> {
    return this.request<AgendaData>(`${this.baseUrl}/api/v1/secretary/agenda`, {
      headers: this.headers(),
    });
  }

  async getStudyProgress(): Promise<any> {
    return this.request<any>(`${this.baseUrl}/api/v1/study/hsc/progress`, {
      headers: this.headers(),
    });
  }

  async searchFormulas(query: string = "", subject?: string): Promise<any> {
    const params = new URLSearchParams();
    if (query) params.append("q", query);
    if (subject) params.append("subject", subject);
    return this.request<any>(
      `${this.baseUrl}/api/v1/study/hsc/formulas?${params.toString()}`,
      { headers: this.headers() }
    );
  }


  /** Stream ElevenLabs MP3 chunks progressively; API credentials stay on the backend. */
  async streamObsidianVoice(text: string, speed: number = this.getVoiceSpeed(), signal?: AbortSignal): Promise<Response> {
    await this.waitForBackend();
    let res: Response;
    try {
      res = await fetch(`${this.baseUrl}/api/v1/voice/synthesize/stream`, {
        method: "POST",
        headers: this.headers(),
        signal,
        body: JSON.stringify({
          text,
          speed,
          engine: "elevenlabs",
          consent_external: true,
        }),
      });
    } catch (e: any) {
      throw new Error(`Streaming voice connection failed: ${e.message}`);
    }
    if (!res.ok) {
      let detail = res.statusText;
      try { const body = await res.json(); detail = body.detail || body.error || detail; } catch { /* non-JSON response */ }
      throw new Error(`Streaming voice failed (${res.status}): ${detail}`);
    }
    if (!res.body) throw new Error("This device does not support streamed audio responses.");
    return res;
  }

  async synthesizeObsidianVoice(text: string, voice: string = this.getVoice(), speed: number = this.getVoiceSpeed(), engine: string = this.getVoiceEngine()): Promise<Blob> {
    await this.waitForBackend();
    let res: Response;
    try {
      res = await fetch(`${this.baseUrl}/api/v1/voice/synthesize`, {
        method: "POST",
        headers: this.headers(),
        body: JSON.stringify({ text, voice, speed, engine, consent_external: engine !== "local" }),
      });
    } catch (e: any) {
      throw new Error(`Voice synthesis unreachable: ${e.message}`);
    }
    if (!res.ok) {
      let detail = res.statusText;
      try { const body = await res.json(); detail = body.detail || body.error || detail; } catch { /* WAV or plain-text error */ }
      throw new Error(`Voice synthesis failed (${res.status}): ${detail}`);
    }
    return res.blob();
  }
}

export const api = new NoirApiClient();
