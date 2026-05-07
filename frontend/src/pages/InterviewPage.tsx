import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Mic, MicOff, Sparkles } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { interview as interviewApi } from "@/api/endpoints";
import { Empty } from "@/components/widgets/Empty";
import { PageHeader } from "@/components/widgets/PageHeader";
import { Spinner } from "@/components/widgets/Spinner";

const THEMES = [
  { value: "crisis", label: "Crisis · Foundation OEM challenge" },
  { value: "oem_conflict", label: "OEM conflict · Anchor bolt elongation" },
  { value: "claim", label: "Claim · Contractor advance" },
  { value: "schedule_recovery", label: "Schedule · COD recovery" },
  { value: "exec_comm", label: "Executive · Board briefing" },
];

export default function InterviewPage() {
  const qc = useQueryClient();
  const stories = useQuery({ queryKey: ["interview"], queryFn: interviewApi.list });
  const [theme, setTheme] = useState("crisis");

  const gen = useMutation({
    mutationFn: () => interviewApi.star(theme),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["interview"] }),
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title="Interview War Room"
        subtitle="STAR answers themed for crisis, OEM conflict, claims, schedule recovery, executive comms — with voice practice."
      />

      <div className="card card-pad flex items-center gap-3">
        <select className="select max-w-md" value={theme} onChange={(e) => setTheme(e.target.value)}>
          {THEMES.map((t) => <option key={t.value} value={t.value}>{t.label}</option>)}
        </select>
        <button className="btn btn-primary" onClick={() => gen.mutate()} disabled={gen.isPending}>
          {gen.isPending ? <Spinner /> : <Sparkles size={14} />} Generate STAR
        </button>
      </div>

      {stories.data && stories.data.length === 0 && <Empty title="No stories yet" />}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {(stories.data || []).map((s) => (
          <StarCard key={s.id} title={s.title} situation={s.situation} task={s.task} action={s.action} result={s.result} keywords={s.keywords} theme={s.theme} />
        ))}
      </div>
    </div>
  );
}

function StarCard({
  title,
  situation,
  task,
  action,
  result,
  keywords,
  theme,
}: {
  title: string;
  situation: string;
  task: string;
  action: string;
  result: string;
  keywords: string[];
  theme: string;
}) {
  const [recording, setRecording] = useState(false);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const recRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);

  useEffect(() => () => {
    if (audioUrl) URL.revokeObjectURL(audioUrl);
  }, [audioUrl]);

  const start = async () => {
    if (!navigator.mediaDevices?.getUserMedia) {
      alert("Microphone not available in this browser.");
      return;
    }
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const rec = new MediaRecorder(stream);
    chunksRef.current = [];
    rec.ondataavailable = (ev) => chunksRef.current.push(ev.data);
    rec.onstop = () => {
      const blob = new Blob(chunksRef.current, { type: "audio/webm" });
      setAudioUrl(URL.createObjectURL(blob));
      stream.getTracks().forEach((t) => t.stop());
    };
    rec.start();
    recRef.current = rec;
    setRecording(true);
  };

  const stop = () => {
    recRef.current?.stop();
    setRecording(false);
  };

  return (
    <div className="card card-pad">
      <div className="flex items-center justify-between mb-2">
        <div className="text-sm text-slate-200">{title}</div>
        <span className="pill pill-on">{theme}</span>
      </div>
      <Block label="S" body={situation} />
      <Block label="T" body={task} />
      <Block label="A" body={action} />
      <Block label="R" body={result} />
      <div className="mt-3 flex flex-wrap gap-1.5">
        {keywords.map((k) => <span key={k} className="pill">{k}</span>)}
      </div>
      <div className="mt-3 flex items-center gap-2">
        {recording ? (
          <button className="btn btn-danger" onClick={stop}>
            <MicOff size={14} /> Stop
          </button>
        ) : (
          <button className="btn" onClick={start}>
            <Mic size={14} /> Practice
          </button>
        )}
        {audioUrl && <audio controls src={audioUrl} className="ml-2 h-8" />}
      </div>
    </div>
  );
}

function Block({ label, body }: { label: string; body: string }) {
  return (
    <div className="mt-2">
      <div className="text-[10px] uppercase tracking-widest text-accent">{label}</div>
      <div className="text-sm text-slate-300">{body}</div>
    </div>
  );
}
