import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ExternalLink, Gauge, Plus, RefreshCw, Search, Trash2 } from "lucide-react";
import { useState } from "react";
import { fit as fitApi, jobs as jobsApi } from "@/api/endpoints";
import { Empty } from "@/components/widgets/Empty";
import { PageHeader } from "@/components/widgets/PageHeader";
import { ScoreBar } from "@/components/widgets/ScoreBar";
import { Spinner } from "@/components/widgets/Spinner";
import { fmtRel, scoreColor } from "@/lib/format";

const COUNTRIES = ["VN", "TH", "PH", "TW", "AU"];
const SOURCES = ["linkedin", "vietnamworks", "topcv", "careerbuilder", "company_pages"];

export default function JobsPage() {
  const qc = useQueryClient();
  const [role, setRole] = useState("site manager");
  const [country, setCountry] = useState<string>("");
  const [keyword, setKeyword] = useState("");
  const [chosenSources, setChosenSources] = useState<string[]>(["linkedin", "vietnamworks"]);
  const [chosenCountries, setChosenCountries] = useState<string[]>(["VN"]);

  const list = useQuery({
    queryKey: ["jobs", role, country, keyword],
    queryFn: () => jobsApi.search({ role: role || undefined, country: country || undefined, keyword: keyword || undefined, limit: 100 }),
  });

  const scrape = useMutation({
    mutationFn: () =>
      jobsApi.scrape({ sources: chosenSources, role, countries: chosenCountries, max_per_source: 25 }),
  });

  const score = useMutation({
    mutationFn: (job_id: number) => fitApi.score(job_id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["fit"] }),
  });

  const remove = useMutation({
    mutationFn: (id: number) => jobsApi.remove(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["jobs"] }),
  });

  const fitTop = useQuery({ queryKey: ["fit", "top"], queryFn: () => fitApi.top(50) });
  const fitMap = new Map((fitTop.data || []).map((f) => [f.job_id, f]));

  return (
    <div className="space-y-6">
      <PageHeader
        title="Job Scanner"
        subtitle="LinkedIn · VietnamWorks · TopCV · CareerBuilder · OEM/EPC career pages"
        right={
          <button
            className="btn btn-primary"
            onClick={() => scrape.mutate()}
            disabled={scrape.isPending}
          >
            {scrape.isPending ? <Spinner /> : <RefreshCw size={14} />} Scrape now
          </button>
        }
      />

      <div className="card card-pad">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
          <div>
            <div className="label">Role</div>
            <input className="input" value={role} onChange={(e) => setRole(e.target.value)} />
          </div>
          <div>
            <div className="label">Country</div>
            <select className="select" value={country} onChange={(e) => setCountry(e.target.value)}>
              <option value="">Any</option>
              {COUNTRIES.map((c) => (<option key={c} value={c}>{c}</option>))}
            </select>
          </div>
          <div className="md:col-span-2">
            <div className="label">Keyword</div>
            <div className="flex gap-2">
              <input className="input" placeholder="anchor bolt, COD, OEM, foundation…" value={keyword} onChange={(e) => setKeyword(e.target.value)} />
              <button className="btn" onClick={() => list.refetch()}><Search size={14} /></button>
            </div>
          </div>
        </div>
        <div className="mt-3 flex flex-wrap gap-2 items-center text-xs">
          <span className="text-slate-500">Sources:</span>
          {SOURCES.map((s) => (
            <button
              key={s}
              className={`pill ${chosenSources.includes(s) ? "pill-on" : ""}`}
              onClick={() =>
                setChosenSources((cur) => (cur.includes(s) ? cur.filter((x) => x !== s) : [...cur, s]))
              }
            >
              {s}
            </button>
          ))}
          <span className="text-slate-500 ml-3">Countries:</span>
          {COUNTRIES.map((c) => (
            <button
              key={c}
              className={`pill ${chosenCountries.includes(c) ? "pill-on" : ""}`}
              onClick={() =>
                setChosenCountries((cur) => (cur.includes(c) ? cur.filter((x) => x !== c) : [...cur, c]))
              }
            >
              {c}
            </button>
          ))}
        </div>
      </div>

      {list.isLoading && (
        <div className="text-slate-400 text-sm flex items-center gap-2"><Spinner /> Loading…</div>
      )}
      {list.data && list.data.length === 0 && (
        <Empty
          title="No jobs in store"
          hint="Run a scrape, or paste one manually below."
          action={
            <button className="btn" onClick={() => scrape.mutate()}>
              <RefreshCw size={14} /> Scrape
            </button>
          }
        />
      )}

      <div className="space-y-2">
        {(list.data || []).map((j) => {
          const f = fitMap.get(j.id);
          return (
            <div key={j.id} className="card card-pad">
              <div className="flex items-start gap-4">
                <div className="w-12 text-right tabular-nums font-mono text-sm">
                  {f ? <span className={scoreColor(f.score)}>{f.score.toFixed(0)}</span> : <span className="text-slate-500">—</span>}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <div className="text-sm text-slate-150 font-medium truncate">{j.title}</div>
                    {j.url && (
                      <a className="text-slate-500 hover:text-accent" href={j.url} target="_blank" rel="noreferrer">
                        <ExternalLink size={12} />
                      </a>
                    )}
                  </div>
                  <div className="text-xs text-slate-500 truncate">
                    {j.company_name} · {j.country || "—"} · {j.location || "remote/unknown"} · {j.source} · {fmtRel(j.posted_at || j.created_at)}
                  </div>
                  <div className="mt-1.5 flex flex-wrap gap-1.5">
                    {(j.keywords || []).slice(0, 8).map((k) => (
                      <span key={k} className="pill">{k}</span>
                    ))}
                  </div>
                  <div className="mt-2"><ScoreBar value={f?.score ?? 0} /></div>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    className="btn"
                    onClick={() => score.mutate(j.id)}
                    disabled={score.isPending}
                    title="Compute fit"
                  >
                    {score.isPending ? <Spinner /> : <Gauge size={14} />} Fit
                  </button>
                  <button
                    className="btn btn-danger"
                    onClick={() => remove.mutate(j.id)}
                    disabled={remove.isPending}
                    title="Remove"
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              </div>
              {j.description && <div className="text-xs text-slate-400 mt-2 line-clamp-3">{j.description}</div>}
            </div>
          );
        })}
      </div>

      <ManualJob onCreated={() => qc.invalidateQueries({ queryKey: ["jobs"] })} />
    </div>
  );
}

function ManualJob({ onCreated }: { onCreated: () => void }) {
  const [title, setTitle] = useState("");
  const [company, setCompany] = useState("");
  const [country, setCountry] = useState("VN");
  const [desc, setDesc] = useState("");

  const create = useMutation({
    mutationFn: () =>
      jobsApi.create({
        source: "manual",
        external_id: `manual-${Date.now()}`,
        title,
        company_name: company,
        country,
        description: desc,
        keywords: [],
      }),
    onSuccess: () => {
      setTitle(""); setCompany(""); setDesc("");
      onCreated();
    },
  });

  return (
    <div className="card card-pad">
      <div className="text-sm text-slate-200 mb-3 flex items-center gap-2">
        <Plus size={14} /> Add a job manually
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-2">
        <input className="input" placeholder="Title" value={title} onChange={(e) => setTitle(e.target.value)} />
        <input className="input" placeholder="Company" value={company} onChange={(e) => setCompany(e.target.value)} />
        <select className="select" value={country} onChange={(e) => setCountry(e.target.value)}>
          {COUNTRIES.map((c) => (<option key={c} value={c}>{c}</option>))}
        </select>
        <textarea className="textarea md:col-span-3" placeholder="Paste the JD here" value={desc} onChange={(e) => setDesc(e.target.value)} />
      </div>
      <div className="mt-2 flex justify-end">
        <button className="btn btn-primary" disabled={!title || create.isPending} onClick={() => create.mutate()}>
          {create.isPending ? <Spinner /> : "Save"}
        </button>
      </div>
    </div>
  );
}
