import { useQuery } from "@tanstack/react-query";
import { ArrowUpRight, Briefcase, ClipboardCheck, ShieldCheck, Sparkles, Target, Wind } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { dashboard as dashApi } from "@/api/endpoints";
import { Empty } from "@/components/widgets/Empty";
import { PageHeader } from "@/components/widgets/PageHeader";
import { ScoreBar } from "@/components/widgets/ScoreBar";
import { Spinner } from "@/components/widgets/Spinner";
import { Tile } from "@/components/widgets/Tile";
import { fmtPct, fmtScore, fmtUsd, scoreColor } from "@/lib/format";

const PIE_COLORS = ["#3ddc84", "#5cc8ff", "#f4b400", "#ff5b5b", "#9d8ef2", "#3aa6dd"];

export default function DashboardPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["dashboard"],
    queryFn: dashApi.overview,
  });

  if (isLoading)
    return (
      <div className="flex items-center gap-2 text-slate-400">
        <Spinner /> Loading mission overview…
      </div>
    );
  if (error || !data) return <Empty title="Could not load dashboard" hint={String(error)} />;

  const coverageData = Object.entries(data.evidence_coverage).map(([k, v]) => ({ name: k, value: Math.round(v * 100) }));

  return (
    <div className="space-y-6">
      <PageHeader
        title="Mission Overview"
        subtitle="Personal AI career operating system · Evidence-first wind EPC."
      />

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <Tile
          title="Average Fit"
          value={<span className={scoreColor(data.avg_fit)}>{fmtScore(data.avg_fit)}</span>}
          hint={<><Sparkles className="inline" size={12} /> across scored jobs</>}
        />
        <Tile
          title="Active Pipeline"
          value={data.application_count}
          hint={<><Briefcase className="inline" size={12} /> applications</>}
        />
        <Tile
          title="New Jobs (7d)"
          value={data.new_jobs_7d}
          hint={<><ArrowUpRight className="inline" size={12} /> last 7 days</>}
          trend="up"
        />
        <Tile
          title="Interview Readiness"
          value={fmtPct(data.interview_readiness)}
          hint={<><ClipboardCheck className="inline" size={12} /> STAR coverage</>}
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="card card-pad lg:col-span-2">
          <div className="flex items-center justify-between mb-3">
            <div className="text-sm text-slate-200">Top jobs by Fit</div>
            <Target size={14} className="text-slate-500" />
          </div>
          {data.top_jobs.length === 0 ? (
            <Empty title="No fit scores yet" hint="Run Fit Engine on a few jobs to see them ranked here." />
          ) : (
            <div className="space-y-2">
              {data.top_jobs.map((j) => (
                <div key={j.job_id} className="flex items-center gap-3">
                  <div className={`w-12 text-right tabular-nums font-mono ${scoreColor(j.score)}`}>{fmtScore(j.score)}</div>
                  <div className="flex-1 min-w-0">
                    <div className="text-sm text-slate-200 truncate">{j.title}</div>
                    <div className="text-xs text-slate-500 truncate">{j.company} · {j.country || "—"}</div>
                  </div>
                  <div className="w-40">
                    <ScoreBar value={j.score} />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card card-pad">
          <div className="flex items-center justify-between mb-3">
            <div className="text-sm text-slate-200">Application Pipeline</div>
            <ShieldCheck size={14} className="text-slate-500" />
          </div>
          <div className="h-44">
            {data.pipeline.length === 0 ? (
              <Empty title="No applications" hint="Track jobs from the Jobs tab." />
            ) : (
              <ResponsiveContainer>
                <PieChart>
                  <Pie data={data.pipeline} dataKey="count" nameKey="stage" innerRadius={40} outerRadius={70}>
                    {data.pipeline.map((_, i) => (
                      <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Legend wrapperStyle={{ fontSize: 11, color: "#a8b3bf" }} />
                  <Tooltip contentStyle={{ background: "#0f1a23", border: "1px solid #243a4d", color: "#dde6ef", fontSize: 12 }} />
                </PieChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="card card-pad">
          <div className="flex items-center justify-between mb-3">
            <div className="text-sm text-slate-200">Evidence coverage</div>
            <Wind size={14} className="text-slate-500" />
          </div>
          <div className="h-56">
            <ResponsiveContainer>
              <BarChart data={coverageData} margin={{ top: 8, right: 16, left: -8, bottom: 8 }}>
                <CartesianGrid stroke="#1d3040" strokeDasharray="3 3" />
                <XAxis dataKey="name" tick={{ fill: "#94a3b8", fontSize: 11 }} />
                <YAxis tick={{ fill: "#94a3b8", fontSize: 11 }} unit="%" />
                <Tooltip contentStyle={{ background: "#0f1a23", border: "1px solid #243a4d", color: "#dde6ef", fontSize: 12 }} />
                <Bar dataKey="value" fill="#5cc8ff" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card card-pad">
          <div className="flex items-center justify-between mb-3">
            <div className="text-sm text-slate-200">Salary trend (median, USD/month)</div>
            <span className="text-[11px] text-slate-500">VN · TH · PH · TW · AU</span>
          </div>
          <div className="h-56">
            {data.salary_trend.length === 0 ? (
              <Empty title="No salary data" />
            ) : (
              <ResponsiveContainer>
                <LineChart data={data.salary_trend}>
                  <CartesianGrid stroke="#1d3040" strokeDasharray="3 3" />
                  <XAxis dataKey="country" tick={{ fill: "#94a3b8", fontSize: 11 }} />
                  <YAxis tick={{ fill: "#94a3b8", fontSize: 11 }} tickFormatter={(v) => fmtUsd(Number(v))} width={70} />
                  <Tooltip
                    formatter={(v: number) => fmtUsd(v)}
                    contentStyle={{ background: "#0f1a23", border: "1px solid #243a4d", color: "#dde6ef", fontSize: 12 }}
                  />
                  <Line type="monotone" dataKey="median_usd" stroke="#5cc8ff" strokeWidth={2} dot={{ fill: "#5cc8ff" }} />
                </LineChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>
      </div>

      <div className="card card-pad">
        <div className="flex items-center justify-between mb-3">
          <div className="text-sm text-slate-200">Leadership portfolio</div>
          <span className="text-[11px] text-slate-500">Disputes · Risk · Leadership</span>
        </div>
        {data.leadership_portfolio.length === 0 ? (
          <Empty title="No leadership cases yet" hint="Upload evidence to populate this." />
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {data.leadership_portfolio.map((a, i) => (
              <div key={i} className="border border-ink-700 rounded-md p-3 bg-ink-900/50">
                <div className="text-[11px] uppercase tracking-wider text-slate-500">{a.category}</div>
                <div className="text-sm text-slate-200">{a.title}</div>
                {a.impact && <div className="text-xs text-slate-400 mt-1">{a.impact}</div>}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
