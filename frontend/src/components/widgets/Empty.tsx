import type { ReactNode } from "react";

export function Empty({ title, hint, action }: { title: string; hint?: string; action?: ReactNode }) {
  return (
    <div className="card card-pad text-center py-10">
      <div className="text-slate-200 text-sm">{title}</div>
      {hint && <div className="text-slate-500 text-xs mt-1">{hint}</div>}
      {action && <div className="mt-3">{action}</div>}
    </div>
  );
}
