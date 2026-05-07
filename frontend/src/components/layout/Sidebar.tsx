import clsx from "clsx";
import {
  Activity,
  Briefcase,
  Building2,
  CircleDollarSign,
  FileText,
  Gauge,
  LayoutDashboard,
  MessageSquareQuote,
  Wind,
} from "lucide-react";
import { NavLink } from "react-router-dom";

const ITEMS = [
  { to: "/", icon: LayoutDashboard, label: "Dashboard" },
  { to: "/evidence", icon: Activity, label: "Evidence Brain" },
  { to: "/jobs", icon: Briefcase, label: "Job Scanner" },
  { to: "/fit", icon: Gauge, label: "Fit Engine" },
  { to: "/resume", icon: FileText, label: "Resume Engine" },
  { to: "/interview", icon: MessageSquareQuote, label: "Interview War Room" },
  { to: "/salary", icon: CircleDollarSign, label: "Salary Intel" },
  { to: "/companies", icon: Building2, label: "Company Intel" },
];

export function Sidebar() {
  return (
    <aside className="w-60 shrink-0 border-r border-ink-700 bg-ink-900/60 flex flex-col">
      <div className="px-4 py-5 border-b border-ink-700 flex items-center gap-2">
        <Wind className="text-accent" size={22} />
        <div>
          <div className="font-semibold tracking-tight text-slate-150">Wind Site Manager</div>
          <div className="text-[11px] uppercase tracking-widest text-slate-500">Ops</div>
        </div>
      </div>
      <nav className="flex-1 py-3 px-2 space-y-1">
        {ITEMS.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            className={({ isActive }) =>
              clsx(
                "flex items-center gap-3 px-3 py-2 rounded-md text-sm transition-colors",
                isActive
                  ? "bg-accent/15 text-accent"
                  : "text-slate-300 hover:bg-ink-800 hover:text-slate-150"
              )
            }
          >
            <Icon size={16} />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>
      <div className="px-4 py-3 border-t border-ink-700 text-[11px] text-slate-500">
        <div>v0.1 · local-only</div>
        <div className="opacity-70">Vietnam · VN/TH/PH/TW/AU</div>
      </div>
    </aside>
  );
}
