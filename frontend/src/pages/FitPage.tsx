import { useQuery } from "@tanstack/react-query";
import { Gauge, MinusCircle, PlusCircle } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { fit as fitApi, jobs as jobsApi } from "@/api/endpoints";
import { Empty } from "@/components/widgets/Empty";
import { PageHeader } from "@/components/widgets/PageHeader";
import { ScoreBar } from "@/components/widgets/ScoreBar";
import { Spinner } from "@/components/widgets/Spinner";
import { scoreColor } from "@/lib/format";

export default function FitPage() {
  const top = useQuery({ queryKey: ["fit", "top"], queryFn: () => fitApi.top(20) });
  const allJobs = useQuery({ queryKey: ["jobs"], queryFn: jobsApi.list });

  if (top.isLoading) return <div className="text-slate-400 text-sm flex items-center gap-2"><Spinner /> Loading…</div>;
  if (!top.data || top.data.length === 0) {
    return (
      <div className="space-y-6">
        <PageHeader title="Fit Engine" subtitle="Weighted EPC evidence vs. job demand · 0–100 score with explanation" />
        <Empty title="No scores yet" hint="Score jobs from the Job Scanner page." />
      </div>
    );
  }

  const jobMap = new Map((allJobs.data || []).map((j) => [j.id, j]));
  const chartData = top.data
    .slice(0, 10)
    .map((f) => ({
      name: jobMap.get(f.job_id)?.title || `#${f.job_id}`,
      score: f.score,
      tone: f.score >= 80 ? "#3ddc84" : f.score >= 55 ? "#f4b400" : "#ff5b5b",
    }));

  return (
    <div className="space-y-6">
      <PageHeader
        title="Fit Engine"
        subtitle="Weighted EPC evidence vs. job demand · 0–100 score with explanation"
      />

      <div className="card card-pad">
        <div className="text-sm text-slate-200 mb-3">Top 10 fits</div>
        <div className="h-72">
          <ResponsiveContainer>
            <BarChart data={chartData} margin={{ top: 8, right: 16, left: -10, bottom: 60 }}>
              <CartesianGrid stroke="#1d3040" strokeDasharray="3 3" />
              <XAxis dataKey="name" tick={{ fill: "#94a3b8", fontSize: 10 }} interval={0} angle={-25} textAnchor="end" height={60} />
              <YAxis tick={{ fill: "#94a3b8", fontSize: 11 }} domain={[0, 100]} />
              <Tooltip contentStyle={{ background: "#0f1a23", border: "1px solid #243a4d", color: "#dde6ef", fontSize: 12 }} />
              <Bar dataKey="score" radius={[4, 4, 0, 0]}>
                {chartData.map((d, i) => <Cell key={i} fill={d.tone} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="space-y-3">
        {top.data.map((f) => {
          const j = jobMap.get(f.job_id);
          return (
            <div key={f.id} className="card card-pad">
              <div className="flex items-start gap-4">
                <div className="w-16 text-right">
                  <div className={`text-2xl font-semibold tabular-nums ${scoreColor(f.score)}`}>{f.score.toFixed(0)}</div>
                  <div className="text-[10px] text-slate-500 uppercase tracking-wider">fit</div>
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <Gauge size={14} className="text-accent" />
                    <div className="text-sm text-slate-200 font-medium truncate">
                      {j?.title || `Job #${f.job_id}`}
                    </div>
                    <span className="text-xs text-slate-500">{j?.company_name} · {j?.country}</span>
                  </div>
                  <div className="mt-2"><ScoreBar value={f.score} /></div>
                  <div className="text-xs text-slate-300 mt-3 whitespace-pre-line">{f.explanation}</div>
                  <div className="mt-3 grid grid-cols-1 md:grid-cols-2 gap-3">
                    <div>
                      <div className="text-[11px] uppercase tracking-wider text-slate-500 flex items-center gap-1 mb-1"><PlusCircle size={11} /> Matched</div>
                      <div className="flex flex-wrap gap-1">
                        {Object.keys(f.breakdown.matched).map((m) => (
                          <span key={m} className="pill pill-on">{m}</span>
                        ))}
                        {Object.keys(f.breakdown.matched).length === 0 && (
                          <span className="text-xs text-slate-500">none</span>
                        )}
                      </div>
                    </div>
                    <div>
                      <div className="text-[11px] uppercase tracking-wider text-slate-500 flex items-center gap-1 mb-1"><MinusCircle size={11} /> Missing</div>
                      <div className="flex flex-wrap gap-1">
                        {(f.breakdown.missing || []).slice(0, 12).map((m) => (
                          <span key={m} className="pill">{m}</span>
                        ))}
                        {(f.breakdown.missing || []).length === 0 && (
                          <span className="text-xs text-slate-500">none</span>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
