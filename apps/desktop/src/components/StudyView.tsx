import React, { useEffect, useState } from "react";
import { Search, Award, Sparkles } from "lucide-react";
import { api } from "../api/client";

export const StudyView: React.FC = () => {
  const [progress, setProgress] = useState<any>(null);
  const [formulas, setFormulas] = useState<any[]>([]);
  const [search, setSearch] = useState("");
  const [activeSubject, setActiveSubject] = useState<string>("Physics");

  useEffect(() => {
    api.getStudyProgress().then((d) => setProgress(d.progress)).catch(() => {});
  }, []);

  useEffect(() => {
    api.searchFormulas(search, activeSubject).then((d) => setFormulas(d.formulas || [])).catch(() => {});
  }, [search, activeSubject]);

  const subjects = ["Physics", "Chemistry", "Higher Mathematics", "Biology"];

  return (
    <div className="h-full bg-obsidian-950 p-6 overflow-y-auto space-y-6">
      <div>
        <h2 className="text-lg font-bold text-slate-100">HSC Science Study Management</h2>
        <p className="text-xs text-slate-400">Formula Vault • Syllabus Mastery • Spaced-Repetition Review</p>
      </div>

      {/* Progress Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {subjects.map((subj) => {
          const stat = progress?.[subj];
          const pct = stat ? stat.avg_mastery_percent : 0;
          return (
            <div
              key={subj}
              onClick={() => setActiveSubject(subj)}
              className={`p-3.5 rounded-xl cursor-pointer transition-all border ${
                activeSubject === subj ? "bg-purple-600/15 border-purple-500/50 shadow-obsidian-glow" : "bg-obsidian-900 border-slate-800"
              }`}
            >
              <div className="flex justify-between items-center mb-1">
                <span className="text-xs text-slate-300 font-semibold">{subj}</span>
                <Award className={`w-3.5 h-3.5 ${activeSubject === subj ? "text-purple-400" : "text-slate-500"}`} />
              </div>
              <div className="text-lg font-bold text-slate-100 font-mono">{pct}%</div>
              <div className="w-full bg-slate-800 h-1.5 rounded-full mt-2 overflow-hidden">
                <div className="bg-gradient-to-r from-purple-500 to-cyan-400 h-full" style={{ width: `${pct}%` }} />
              </div>
            </div>
          );
        })}
      </div>

      {/* Formula Vault Search */}
      <div className="space-y-4">
        <div className="flex items-center space-x-3 bg-obsidian-900 border border-slate-700/80 rounded-xl px-4 py-2.5">
          <Search className="w-4 h-4 text-slate-400" />
          <input
            type="text"
            className="flex-1 bg-transparent text-sm text-slate-100 outline-none placeholder:text-slate-500"
            placeholder={`Search ${activeSubject} formulas by theorem, chapter or keyword...`}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        {/* Formulas List */}
        <div className="space-y-3">
          {formulas.map((f) => (
            <div key={f.formula_id} className="obsidian-glass p-4 rounded-xl border border-slate-800 space-y-2">
              <div className="flex items-center justify-between">
                <h4 className="text-sm font-bold text-slate-100">{f.title}</h4>
                <span className="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-purple-300 font-mono">
                  {f.chapter}
                </span>
              </div>
              <div className="bg-obsidian-950/80 p-3 rounded-lg border border-slate-800 font-mono text-cyan-300 text-xs overflow-x-auto">
                {f.latex_expression}
              </div>
              {f.description && <p className="text-xs text-slate-400">{f.description}</p>}
            </div>
          ))}
          {formulas.length === 0 && (
            <div className="text-xs text-slate-500 p-6 text-center border border-dashed border-slate-800 rounded-xl">
              No formulas matching current filter.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
