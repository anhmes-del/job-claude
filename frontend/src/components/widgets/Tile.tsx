import clsx from "clsx";
import { type ReactNode } from "react";

interface TileProps {
  title: string;
  value: ReactNode;
  hint?: ReactNode;
  trend?: "up" | "down" | "flat";
  className?: string;
}

export function Tile({ title, value, hint, trend = "flat", className }: TileProps) {
  return (
    <div className={clsx("card card-pad min-h-[88px] flex flex-col justify-between", className)}>
      <div className="tile-title">{title}</div>
      <div className="flex items-baseline gap-3">
        <div className="tile-value">{value}</div>
        {hint && (
          <div
            className={clsx(
              "text-xs",
              trend === "up" && "text-signal-high",
              trend === "down" && "text-signal-low",
              trend === "flat" && "text-slate-400"
            )}
          >
            {hint}
          </div>
        )}
      </div>
    </div>
  );
}
