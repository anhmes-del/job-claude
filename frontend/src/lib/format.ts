export const fmtUsd = (n: number) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n);

export const fmtPct = (n: number, d = 0) =>
  `${(n * 100).toFixed(d)}%`;

export const fmtScore = (n: number) => n.toFixed(1);

export const fmtDate = (s?: string | null) => (s ? new Date(s).toLocaleDateString() : "—");

export const fmtRel = (s?: string | null) => {
  if (!s) return "—";
  const ms = Date.now() - new Date(s).getTime();
  const d = Math.floor(ms / 86400000);
  if (d < 1) return "today";
  if (d === 1) return "1d ago";
  if (d < 30) return `${d}d ago`;
  if (d < 365) return `${Math.floor(d / 30)}mo ago`;
  return `${Math.floor(d / 365)}y ago`;
};

export const scoreColor = (s: number) => {
  if (s >= 80) return "text-signal-high";
  if (s >= 55) return "text-signal-mid";
  return "text-signal-low";
};

export const initials = (s: string) =>
  (s || "?")
    .split(/\s+/)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase() ?? "")
    .join("");
