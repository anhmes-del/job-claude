import { useQuery } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { salary as salaryApi } from "@/api/endpoints";
import { Empty } from "@/components/widgets/Empty";
import { PageHeader } from "@/components/widgets/PageHeader";
import { Spinner } from "@/components/widgets/Spinner";
import { fmtUsd } from "@/lib/format";

export default function SalaryPage() {
  const list = useQuery({ queryKey: ["salary"], queryFn: salaryApi.list });
  const [role, setRole] = useState<string>("site_manager");
  const [seniority, setSeniority] = useState<string>("senior");

  const filtered = useMemo(() => {
    return (list.data || []).filter((r) => r.role_family === role && r.seniority === seniority);
  }, [list.data, role, seniority]);

  const roles = useMemo(() => Array.from(new Set((list.data || []).map((r) => r.role_family))).sort(), [list.data]);
  const seniorities = useMemo(() => Array.from(new Set((list.data || []).map((r) => r.seniority))).sort(), [list.data]);

  if (list.isLoading) return <div className="text-slate-400 text-sm flex items-center gap-2"><Spinner /> Loading…</div>;
  if (!list.data || list.data.length === 0) {
    return (
      <div className="space-y-4">
        <PageHeader title="Salary Intelligence" subtitle="VN · TH · PH · TW · AU benchmarks for senior wind EPC roles" />
        <Empty title="No salary data" hint="Run the seeder to populate benchmark records." />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader title="Salary Intelligence" subtitle="VN · TH · PH · TW · AU benchmarks (USD/month, P25 / P50 / P75)" />

      <div className="card card-pad flex flex-wrap gap-3 items-end">
        <div>
          <div className="label">Role family</div>
          <select className="select" value={role} onChange={(e) => setRole(e.target.value)}>
            {roles.map((r) => <option key={r} value={r}>{r}</option>)}
          </select>
        </div>
        <div>
          <div className="label">Seniority</div>
          <select className="select" value={seniority} onChange={(e) => setSeniority(e.target.value)}>
            {seniorities.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
      </div>

      <div className="card card-pad">
        <div className="text-sm text-slate-200 mb-2">By country (P25 / P50 / P75)</div>
        <div className="h-72">
          <ResponsiveContainer>
            <BarChart data={filtered.map((r) => ({ country: r.country, P25: r.p25, P50: r.p50, P75: r.p75 }))}>
              <CartesianGrid stroke="#1d3040" strokeDasharray="3 3" />
              <XAxis dataKey="country" tick={{ fill: "#94a3b8", fontSize: 11 }} />
              <YAxis tick={{ fill: "#94a3b8", fontSize: 11 }} tickFormatter={(v) => fmtUsd(Number(v))} width={70} />
              <Tooltip
                formatter={(v: number) => fmtUsd(v)}
                contentStyle={{ background: "#0f1a23", border: "1px solid #243a4d", color: "#dde6ef", fontSize: 12 }}
              />
              <Bar dataKey="P25" fill="#3aa6dd" radius={[3, 3, 0, 0]} />
              <Bar dataKey="P50" fill="#5cc8ff" radius={[3, 3, 0, 0]} />
              <Bar dataKey="P75" fill="#9d8ef2" radius={[3, 3, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card card-pad">
        <div className="text-sm text-slate-200 mb-2">Records</div>
        <div className="overflow-x-auto">
          <table className="w-full text-xs">
            <thead className="text-slate-500">
              <tr>
                <th className="text-left py-1">Country</th>
                <th className="text-left py-1">Role</th>
                <th className="text-left py-1">Seniority</th>
                <th className="text-right py-1">P25</th>
                <th className="text-right py-1">P50</th>
                <th className="text-right py-1">P75</th>
              </tr>
            </thead>
            <tbody>
              {(list.data || []).map((r) => (
                <tr key={r.id} className="border-t border-ink-700">
                  <td className="py-1">{r.country}</td>
                  <td className="py-1">{r.role_family}</td>
                  <td className="py-1">{r.seniority}</td>
                  <td className="py-1 text-right tabular-nums">{fmtUsd(r.p25)}</td>
                  <td className="py-1 text-right tabular-nums">{fmtUsd(r.p50)}</td>
                  <td className="py-1 text-right tabular-nums">{fmtUsd(r.p75)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
