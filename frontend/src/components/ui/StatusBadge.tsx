import { cx } from "@/lib/format";

const tones = {
  good: "bg-leaf-soft text-leaf",
  warn: "bg-tag/40 text-ink",
  bad: "bg-tomato-soft text-tomato",
  info: "bg-sky-soft text-sky",
  neutral: "bg-ink/8 text-ink-soft",
} as const;

// One map for every status in the app (orders, vendors, payments, stock).
const STATUS_TONE: Record<string, keyof typeof tones> = {
  approved: "good", delivered: "good", paid: "good", active: "good", "in stock": "good",
  pending: "warn", confirmed: "info", shipped: "info",
  rejected: "bad", cancelled: "bad", failed: "bad", inactive: "bad", "out of stock": "bad",
};

export function StatusBadge({ status, label }: { status: string; label?: string }) {
  const tone = STATUS_TONE[status.toLowerCase()] ?? "neutral";
  return (
    <span className={cx("inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize", tones[tone])}>
      {label ?? status}
    </span>
  );
}
