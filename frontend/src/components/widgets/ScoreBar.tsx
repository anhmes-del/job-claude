import clsx from "clsx";

export function ScoreBar({ value }: { value: number }) {
  const v = Math.max(0, Math.min(100, value));
  const tone =
    v >= 80 ? "bg-signal-high" : v >= 55 ? "bg-signal-mid" : "bg-signal-low";
  return (
    <div className="w-full h-1.5 rounded bg-ink-700 overflow-hidden">
      <div className={clsx("h-full transition-[width]", tone)} style={{ width: `${v}%` }} />
    </div>
  );
}
