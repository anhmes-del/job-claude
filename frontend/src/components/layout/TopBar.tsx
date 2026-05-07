import { LogOut } from "lucide-react";
import { useAuth } from "@/store/auth";
import { initials } from "@/lib/format";

export function TopBar() {
  const { user, logout } = useAuth();
  return (
    <header className="h-12 px-4 border-b border-ink-700 bg-ink-900/60 flex items-center justify-between">
      <div className="flex items-center gap-3 text-xs text-slate-400">
        <span className="kbd">⌘</span>
        <span className="kbd">K</span>
        <span>Quick switch · evidence-first</span>
      </div>
      <div className="flex items-center gap-3">
        <div className="text-right leading-tight">
          <div className="text-sm text-slate-200">{user?.full_name || user?.email}</div>
          <div className="text-[11px] text-slate-500">Senior Site Manager · Wind</div>
        </div>
        <div className="w-8 h-8 rounded-full bg-accent/15 border border-accent/40 text-accent flex items-center justify-center text-xs font-semibold">
          {initials(user?.full_name || user?.email || "?")}
        </div>
        <button className="btn" onClick={logout} title="Sign out">
          <LogOut size={14} /> <span className="hidden sm:inline">Sign out</span>
        </button>
      </div>
    </header>
  );
}
