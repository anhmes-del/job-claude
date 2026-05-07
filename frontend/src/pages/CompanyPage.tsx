import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ExternalLink, RefreshCw } from "lucide-react";
import { companies as companiesApi } from "@/api/endpoints";
import { Empty } from "@/components/widgets/Empty";
import { PageHeader } from "@/components/widgets/PageHeader";
import { ScoreBar } from "@/components/widgets/ScoreBar";
import { Spinner } from "@/components/widgets/Spinner";

export default function CompanyPage() {
  const qc = useQueryClient();
  const list = useQuery({ queryKey: ["companies"], queryFn: companiesApi.list });
  const refresh = useMutation({
    mutationFn: (id: number) => companiesApi.refresh(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["companies"] }),
  });

  return (
    <div className="space-y-6">
      <PageHeader title="Company Intelligence" subtitle="Developers · EPC contractors · OEMs — hiring, financial, expansion, risk signals." />
      {list.isLoading && <Spinner />}
      {list.data && list.data.length === 0 && <Empty title="No companies in store" hint="Seed via scripts/seed.py or POST /api/companies" />}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {(list.data || []).map((c) => (
          <div key={c.id} className="card card-pad">
            <div className="flex items-start justify-between gap-3">
              <div className="min-w-0">
                <div className="flex items-center gap-2">
                  <div className="text-sm text-slate-200 font-medium truncate">{c.name}</div>
                  {c.website && (
                    <a className="text-slate-500 hover:text-accent" href={c.website} target="_blank" rel="noreferrer">
                      <ExternalLink size={12} />
                    </a>
                  )}
                </div>
                <div className="text-[11px] text-slate-500">{c.kind} · {c.country || "—"}</div>
              </div>
              <button className="btn" onClick={() => refresh.mutate(c.id)} disabled={refresh.isPending}>
                {refresh.isPending ? <Spinner /> : <RefreshCw size={14} />} Refresh
              </button>
            </div>
            {c.description && <div className="text-xs text-slate-400 mt-2 line-clamp-3">{c.description}</div>}
            <div className="grid grid-cols-2 gap-3 mt-3">
              <Signal label="Hiring" v={c.hiring_signal} />
              <Signal label="Expansion" v={c.expansion_signal} />
              <Signal label="Financial" v={c.financial_signal} />
              <Signal label="Risk" v={c.risk_signal} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function Signal({ label, v }: { label: string; v: number }) {
  return (
    <div>
      <div className="flex items-center justify-between text-[11px] text-slate-500">
        <span>{label}</span>
        <span className="tabular-nums">{(v * 100).toFixed(0)}%</span>
      </div>
      <ScoreBar value={v * 100} />
    </div>
  );
}
