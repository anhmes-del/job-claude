import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { FileUp, Search, Trash2, Upload } from "lucide-react";
import { useRef, useState } from "react";
import { evidence as evApi } from "@/api/endpoints";
import { Empty } from "@/components/widgets/Empty";
import { PageHeader } from "@/components/widgets/PageHeader";
import { Spinner } from "@/components/widgets/Spinner";
import { fmtRel } from "@/lib/format";

export default function EvidencePage() {
  const qc = useQueryClient();
  const fileRef = useRef<HTMLInputElement>(null);
  const [title, setTitle] = useState("");
  const [project, setProject] = useState("");
  const [role, setRole] = useState("");
  const [text, setText] = useState("");
  const [q, setQ] = useState("");

  const list = useQuery({ queryKey: ["evidence"], queryFn: evApi.list });

  const upload = useMutation({
    mutationFn: async (file: File) => evApi.upload(file, { title, project, role }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["evidence"] });
      setTitle("");
      setProject("");
      setRole("");
      if (fileRef.current) fileRef.current.value = "";
    },
  });

  const create = useMutation({
    mutationFn: async () => evApi.create({ title, raw_text: text, project: project || undefined, role: role || undefined }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["evidence"] });
      setTitle("");
      setText("");
      setProject("");
      setRole("");
    },
  });

  const remove = useMutation({
    mutationFn: async (id: number) => evApi.remove(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["evidence"] }),
  });

  const search = useMutation({
    mutationFn: async () => evApi.search(q, 8),
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title="Evidence Brain"
        subtitle="Upload site reports, dispute logs, photos, drawings — extract achievements, leadership actions, savings, risks."
      />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="card card-pad">
          <div className="text-sm text-slate-200 mb-3">Upload file</div>
          <div className="grid grid-cols-2 gap-2">
            <input className="input" placeholder="Title (optional)" value={title} onChange={(e) => setTitle(e.target.value)} />
            <input className="input" placeholder="Project" value={project} onChange={(e) => setProject(e.target.value)} />
            <input className="input col-span-2" placeholder="Role (e.g. Site Manager)" value={role} onChange={(e) => setRole(e.target.value)} />
          </div>
          <div className="mt-3 flex items-center gap-2">
            <input
              ref={fileRef}
              type="file"
              className="block text-xs text-slate-400 file:btn"
              accept=".pdf,.docx,.doc,.xlsx,.xls,.txt,.md,.png,.jpg,.jpeg,.tiff,.bmp"
            />
            <button
              className="btn btn-primary"
              disabled={upload.isPending}
              onClick={() => {
                const f = fileRef.current?.files?.[0];
                if (f) upload.mutate(f);
              }}
            >
              {upload.isPending ? <Spinner /> : <Upload size={14} />} Upload
            </button>
          </div>
          <div className="text-[11px] text-slate-500 mt-2">
            PDF / DOCX / XLSX / images supported · OCR via Tesseract for scanned PDFs and photos.
          </div>
        </div>

        <div className="card card-pad">
          <div className="text-sm text-slate-200 mb-3">Paste text directly</div>
          <input className="input mb-2" placeholder="Title" value={title} onChange={(e) => setTitle(e.target.value)} />
          <textarea
            className="textarea h-32"
            placeholder="Paste a site report, claim letter, OEM correspondence, board memo…"
            value={text}
            onChange={(e) => setText(e.target.value)}
          />
          <div className="mt-3 flex justify-end">
            <button
              className="btn btn-primary"
              disabled={create.isPending || !title || !text}
              onClick={() => create.mutate()}
            >
              {create.isPending ? <Spinner /> : <FileUp size={14} />} Ingest
            </button>
          </div>
        </div>
      </div>

      <div className="card card-pad">
        <div className="text-sm text-slate-200 mb-3 flex items-center gap-2">
          <Search size={14} /> Semantic search
        </div>
        <div className="flex gap-2">
          <input
            className="input"
            placeholder="anchor bolt elongation… COD recovery… contractor claim…"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && q && search.mutate()}
          />
          <button className="btn" disabled={!q || search.isPending} onClick={() => search.mutate()}>
            {search.isPending ? <Spinner /> : "Search"}
          </button>
        </div>
        {search.data && (
          <div className="mt-3 space-y-2">
            {search.data.results.length === 0 && <div className="text-xs text-slate-500">No matches.</div>}
            {search.data.results.map((r) => (
              <div key={r.chunk_id} className="border border-ink-700 rounded-md p-3 bg-ink-900/50">
                <div className="flex items-center justify-between text-xs text-slate-500 mb-1">
                  <span>{r.title || `Evidence #${r.evidence_id}`} · chunk {r.seq}</span>
                  <span className="text-accent">sim {(r.similarity * 100).toFixed(0)}%</span>
                </div>
                <div className="text-sm text-slate-200">{r.content}</div>
              </div>
            ))}
          </div>
        )}
      </div>

      <div>
        <div className="text-sm text-slate-200 mb-3">Library</div>
        {list.isLoading && <div className="text-slate-400 text-sm flex items-center gap-2"><Spinner /> Loading…</div>}
        {list.data && list.data.length === 0 && <Empty title="No evidence yet" hint="Upload a file or paste text above." />}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {(list.data || []).map((e) => (
            <div key={e.id} className="card card-pad">
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <div className="text-sm text-slate-200 truncate">{e.title}</div>
                  <div className="text-[11px] text-slate-500">
                    {e.project || "—"} · {e.role || "—"} · {fmtRel(e.created_at)} · {e.source}
                  </div>
                </div>
                <button
                  className="btn btn-danger"
                  onClick={() => remove.mutate(e.id)}
                  disabled={remove.isPending}
                  title="Delete"
                >
                  <Trash2 size={14} />
                </button>
              </div>
              {e.summary && <div className="text-xs text-slate-400 mt-2 line-clamp-3">{e.summary}</div>}
              <div className="mt-2 flex flex-wrap gap-1.5">
                {e.tags.slice(0, 8).map((t) => (
                  <span key={t} className="pill pill-on">{t}</span>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
