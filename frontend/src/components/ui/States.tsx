import type { ReactNode } from "react";
import { cx } from "@/lib/format";

export const Skeleton = ({ className }: { className?: string }) => <div className={cx("skeleton", className)} />;

export function EmptyState({ title, hint, action }: { title: string; hint?: string; action?: ReactNode }) {
  return (
    <div className="rounded-xl border border-dashed border-line bg-surface/60 px-6 py-12 text-center">
      <p className="font-display text-lg font-bold">{title}</p>
      {hint && <p className="mx-auto mt-1 max-w-md text-muted">{hint}</p>}
      {action && <div className="mt-4 flex justify-center">{action}</div>}
    </div>
  );
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div role="alert" className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-tomato/40 bg-tomato-soft px-4 py-3 text-tomato">
      <span className="font-medium">{message}</span>
      {onRetry && (
        <button onClick={onRetry} className="rounded-md border border-tomato px-3 py-1 text-sm font-semibold hover:bg-tomato hover:text-white">
          Try again
        </button>
      )}
    </div>
  );
}

export function PageHeader({ title, subtitle, actions }: { title: string; subtitle?: string; actions?: ReactNode }) {
  return (
    <div className="mb-6 flex flex-wrap items-end justify-between gap-3">
      <div>
        <h1 className="text-3xl font-bold">{title}</h1>
        {subtitle && <p className="mt-1 max-w-2xl text-muted">{subtitle}</p>}
      </div>
      {actions}
    </div>
  );
}
