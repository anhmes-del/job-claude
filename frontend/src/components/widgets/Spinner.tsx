import clsx from "clsx";

export function Spinner({ className }: { className?: string }) {
  return (
    <span
      className={clsx(
        "inline-block w-4 h-4 rounded-full border-2 border-accent/40 border-t-accent animate-spin",
        className
      )}
    />
  );
}
