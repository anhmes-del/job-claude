import { useMutation } from "@tanstack/react-query";
import { Wind } from "lucide-react";
import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { auth as authApi } from "@/api/endpoints";
import { Spinner } from "@/components/widgets/Spinner";
import { useAuth } from "@/store/auth";

export default function LoginPage() {
  const setAuth = useAuth((s) => s.setAuth);
  const token = useAuth((s) => s.token);
  const nav = useNavigate();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("anh@windsiteops.local");
  const [password, setPassword] = useState("wsmo-change-me");
  const [name, setName] = useState("Doan Thuy Anh");
  const [err, setErr] = useState<string | null>(null);

  const m = useMutation({
    mutationFn: async () => {
      setErr(null);
      return mode === "login"
        ? authApi.login(email, password)
        : authApi.register(email, password, name);
    },
    onSuccess: (t) => {
      setAuth(t.access_token, t.user);
      nav("/", { replace: true });
    },
    onError: (e: Error) => setErr(e.message),
  });

  if (token) return <Navigate to="/" replace />;

  return (
    <div className="min-h-full flex items-center justify-center grid-rule">
      <div className="card card-pad w-full max-w-sm">
        <div className="flex items-center gap-2 mb-4">
          <Wind className="text-accent" size={20} />
          <div>
            <div className="font-semibold">Wind Site Manager Ops</div>
            <div className="text-xs text-slate-500">{mode === "login" ? "Sign in" : "Create your local account"}</div>
          </div>
        </div>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            m.mutate();
          }}
          className="space-y-3"
        >
          {mode === "register" && (
            <div>
              <div className="label">Full name</div>
              <input className="input" value={name} onChange={(e) => setName(e.target.value)} />
            </div>
          )}
          <div>
            <div className="label">Email</div>
            <input
              className="input"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>
          <div>
            <div className="label">Password</div>
            <input
              className="input"
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>
          {err && <div className="text-xs text-signal-low">{err}</div>}
          <button className="btn btn-primary w-full justify-center" disabled={m.isPending}>
            {m.isPending ? <Spinner /> : mode === "login" ? "Sign in" : "Create account"}
          </button>
          <button
            type="button"
            className="text-xs text-slate-400 hover:text-slate-200 w-full"
            onClick={() => setMode((m) => (m === "login" ? "register" : "login"))}
          >
            {mode === "login" ? "Need an account? Register" : "Already registered? Sign in"}
          </button>
        </form>
      </div>
    </div>
  );
}
