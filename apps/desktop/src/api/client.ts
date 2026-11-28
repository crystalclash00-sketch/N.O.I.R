/**
 * N.O.I.R. First-Party API Client.
 *
 * Universal TypeScript client powering both Windows Desktop (Tauri)
 * and Android Mobile (Capacitor) applications.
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

export interface AgendaData {
  user_id: string;
  briefing: string;
  total_items: number;
  routines: Array<{ routine_id: string; title: string; time_of_day: string; recurrence: string }>;
  reminders: Array<{ reminder_id: string; message: string; due_at: string; priority: string; is_completed: boolean }>;
}

export class NoirApiClient {
  private baseUrl: string;
  private apiKey: string;

  constructor(baseUrl: string = "http://localhost:8000", apiKey: string = "") {
    this.baseUrl = baseUrl.replace(/\/+$/, "");
    this.apiKey = apiKey;
  }

  setApiKey(key: string): void {
    this.apiKey = key;
  }

  setBaseUrl(url: string): void {
    this.baseUrl = url.replace(/\/+$/, "");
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

  async checkHealth(): Promise<SystemHealth> {
    const res = await fetch(`${this.baseUrl}/api/v1/health`);
    if (!res.ok) throw new Error(`Health check failed: ${res.statusText}`);
    return res.json();
  }

  async sendChatMessage(prompt: string, context?: Record<string, any>): Promise<any> {
    const res = await fetch(`${this.baseUrl}/api/v1/chat`, {
      method: "POST",
      headers: this.headers(),
      body: JSON.stringify({ prompt, context: context || {} }),
    });
    if (!res.ok) throw new Error(`Chat request failed: ${res.statusText}`);
    return res.json();
  }

  async getAgenda(): Promise<AgendaData> {
    const res = await fetch(`${this.baseUrl}/api/v1/secretary/agenda`, {
      headers: this.headers(),
    });
    if (!res.ok) throw new Error(`Failed to load agenda: ${res.statusText}`);
    return res.json();
  }

  async getStudyProgress(): Promise<any> {
    const res = await fetch(`${this.baseUrl}/api/v1/study/hsc/progress`, {
      headers: this.headers(),
    });
    if (!res.ok) throw new Error(`Failed to load study progress: ${res.statusText}`);
    return res.json();
  }

  async searchFormulas(query: string = "", subject?: string): Promise<any> {
    const params = new URLSearchParams();
    if (query) params.append("q", query);
    if (subject) params.append("subject", subject);
    const res = await fetch(`${this.baseUrl}/api/v1/study/hsc/formulas?${params.toString()}`, {
      headers: this.headers(),
    });
    if (!res.ok) throw new Error(`Failed to search formulas: ${res.statusText}`);
    return res.json();
  }

  async synthesizeObsidianVoice(text: string): Promise<Blob> {
    const res = await fetch(`${this.baseUrl}/api/v1/voice/synthesize`, {
      method: "POST",
      headers: this.headers(),
      body: JSON.stringify({ text }),
    });
    if (!res.ok) throw new Error(`Voice synthesis failed: ${res.statusText}`);
    return res.blob();
  }
}

export const api = new NoirApiClient();
