import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Copy, Sparkles } from "lucide-react";
import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { jobs as jobsApi, resume as resumeApi } from "@/api/endpoints";
import { Empty } from "@/components/widgets/Empty";
import { PageHeader } from "@/components/widgets/PageHeader";
import { Spinner } from "@/components/widgets/Spinner";
import { fmtRel } from "@/lib/format";
import type { GeneratedDoc } from "@/types/api";

const KINDS: GeneratedDoc["kind"][] = ["resume", "cover_letter", "pitch", "linkedin"];
const TONES = ["executive", "technical", "concise"];
const ROLES = [
  "Site Manager",
  "Construction Manager",
  "Project Manager",
  "Owner Engineer",
  "Commissioning Manager",
  "QAQC Manager",
  "O&M Manager",
];

export default function ResumePage() {
  const qc = useQueryClient();
  const [kind, setKind] = useState<GeneratedDoc["kind"]>("resume");
  const [tone, setTone] = useState("executive");
  const [role, setRole] = useState("Site Manager");
  const [jobId, setJobId] = useState<number | "">("");
  const [active, setActive] = useState<GeneratedDoc | null>(null);

  const docs = useQuery({ queryKey: ["resume"], queryFn: resumeApi.list });
  const jobsList = useQuery({ queryKey: ["jobs"], queryFn: jobsApi.list });

  const gen = useMutation({
    mutationFn: () => resumeApi.generate({
      kind,
      job_id: jobId === "" ? undefined : Number(jobId),
      target_role: role,
      tone,
      language: "en",
    }),
    onSuccess: (d) => {
      qc.invalidateQueries({ queryKey: ["resume"] });
      setActive(d);
    },
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title="Resume Engine"
        subtitle="ATS resume · cover letter · recruiter pitch · LinkedIn — built from your evidence."
      />

      <div className="card card-pad">
        <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
          <div>
            <div className="label">Kind</div>
            <select className="select" value={kind} onChange={(e) => setKind(e.target.value as GeneratedDoc["kind"])}>
              {KINDS.map((k) => <option key={k} value={k}>{k}</option>)}
            </select>
          </div>
          <div>
            <div className="label">Target role</div>
            <select className="select" value={role} onChange={(e) => setRole(e.target.value)}>
              {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
            </select>
          </div>
          <div>
            <div className="label">Tone</div>
            <select className="select" value={tone} onChange={(e) => setTone(e.target.value)}>
              {TONES.map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <div className="md:col-span-2">
            <div className="label">Tailor to job (optional)</div>
            <select className="select" value={jobId} onChange={(e) => setJobId(e.target.value === "" ? "" : Number(e.target.value))}>
              <option value="">— None —</option>
              {(jobsList.data || []).map((j) => (
                <option key={j.id} value={j.id}>
                  {j.title} — {j.company_name} ({j.country})
                </option>
              ))}
            </select>
          </div>
        </div>
        <div className="mt-3 flex justify-end">
          <button className="btn btn-primary" disabled={gen.isPending} onClick={() => gen.mutate()}>
            {gen.isPending ? <Spinner /> : <Sparkles size={14} />} Generate
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-1">
          <div className="text-sm text-slate-200 mb-2">History</div>
          {docs.isLoading && <Spinner />}
          {docs.data && docs.data.length === 0 && <Empty title="No documents yet" />}
          <div className="space-y-2">
            {(docs.data || []).map((d) => (
              <button
                key={d.id}
                className={`w-full text-left card card-pad hover:border-accent/50 ${active?.id === d.id ? "border-accent/60" : ""}`}
                onClick={() => setActive(d)}
              >
                <div className="flex items-center justify-between">
                  <div className="text-sm text-slate-200 truncate">{d.title || d.kind}</div>
                  <div className="text-[11px] text-slate-500">{fmtRel(d.created_at)}</div>
                </div>
                <div className="text-[11px] text-slate-500">{d.kind}</div>
              </button>
            ))}
          </div>
        </div>

        <div className="lg:col-span-2">
          <div className="card card-pad min-h-[60vh]">
            {!active ? (
              <Empty title="Generate or pick a document" hint="Output appears here as Markdown." />
            ) : (
              <>
                <div className="flex items-center justify-between mb-3">
                  <div className="text-sm text-slate-200 truncate">{active.title}</div>
                  <button
                    className="btn"
                    onClick={() => navigator.clipboard.writeText(active.content_md)}
                  >
                    <Copy size={14} /> Copy markdown
                  </button>
                </div>
                <div className="prose prose-invert prose-sm max-w-none">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>{active.content_md}</ReactMarkdown>
                </div>
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
