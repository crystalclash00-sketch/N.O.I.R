import React, { useEffect, useState } from "react";
import { Clock, CheckCircle2, AlertCircle } from "lucide-react";
import { api, AgendaData } from "../api/client";

export const AgendaView: React.FC = () => {
  const [agenda, setAgenda] = useState<AgendaData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getAgenda()
      .then((data) => setAgenda(data))
      .catch((err) => console.error("Failed to load agenda:", err))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="h-full bg-obsidian-950 p-6 overflow-y-auto space-y-6">
      <div>
        <h2 className="text-lg font-bold text-slate-100">Personal Secretary & Daily Agenda</h2>
        <p className="text-xs text-slate-400">Routines, Timers, Deadlines & Executive Briefings</p>
      </div>

      {loading ? (
        <div className="text-slate-500 text-sm">Synthesizing personal briefing...</div>
      ) : (
        <>
          {/* Executive Briefing Card */}
          <div className="obsidian-glass rounded-xl p-5 border border-purple-500/30 shadow-obsidian-glow">
            <div className="flex items-center space-x-2 text-purple-400 text-xs font-semibold mb-2">
              <Clock className="w-4 h-4" />
              <span>MORNING EXECUTIVE DIGEST</span>
            </div>
            <p className="text-sm text-slate-200 leading-relaxed font-medium">
              {agenda?.briefing || "No pending schedule items for today."}
            </p>
          </div>

          {/* Daily Routines */}
          <div className="space-y-3">
            <h3 className="text-sm font-semibold text-slate-300">Daily Recurring Routines</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {agenda?.routines.length ? (
                agenda.routines.map((r) => (
                  <div key={r.routine_id} className="p-3.5 rounded-lg bg-obsidian-900 border border-slate-800 flex justify-between items-center">
                    <div>
                      <h4 className="text-sm font-medium text-slate-200">{r.title}</h4>
                      <p className="text-xs text-slate-500 capitalize">{r.recurrence}</p>
                    </div>
                    <span className="text-xs font-mono px-2 py-1 rounded bg-purple-500/10 text-purple-300 border border-purple-500/20">
                      {r.time_of_day}
                    </span>
                  </div>
                ))
              ) : (
                <div className="text-xs text-slate-500 p-4 border border-dashed border-slate-800 rounded-lg">
                  No routines configured. Use `noir secretary routine` to register.
                </div>
              )}
            </div>
          </div>

          {/* Pending Deadlines */}
          <div className="space-y-3">
            <h3 className="text-sm font-semibold text-slate-300">Pending Reminders & Deadlines</h3>
            <div className="space-y-2">
              {agenda?.reminders.length ? (
                agenda.reminders.map((rem) => (
                  <div key={rem.reminder_id} className="p-3 rounded-lg bg-obsidian-900 border border-slate-800 flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      {rem.is_completed ? (
                        <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                      ) : (
                        <AlertCircle className="w-4 h-4 text-amber-400" />
                      )}
                      <div>
                        <p className={`text-sm ${rem.is_completed ? "line-through text-slate-500" : "text-slate-200"}`}>{rem.message}</p>
                        <p className="text-[10px] text-slate-500">Due: {rem.due_at}</p>
                      </div>
                    </div>
                    <span className="text-[10px] uppercase font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-400">
                      {rem.priority}
                    </span>
                  </div>
                ))
              ) : (
                <div className="text-xs text-slate-500 p-4 border border-dashed border-slate-800 rounded-lg">
                  All active reminders cleared.
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
};
