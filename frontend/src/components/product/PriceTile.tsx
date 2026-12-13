import { cx, inr, timeAgo } from "@/lib/format";
import type { PlatformPrice } from "@/types";

/** One platform's price. The lowest in-stock price wears the hang-tag; unavailable ones are struck through. */
export function PriceTile({ p }: { p: PlatformPrice }) {
  const out = !p.in_stock;
  return (
    <div
      className={cx(
        "flex min-w-[150px] flex-1 flex-col rounded-lg border p-3",
        p.is_lowest ? "border-tag-deep bg-tag/15" : "border-line bg-surface",
        out && "opacity-70",
      )}
    >
      <div className="flex items-center justify-between gap-2">
        <span className="font-semibold">{p.platform}</span>
        {p.is_lowest && <span className="price-tag px-2 py-0.5 pl-6 text-xs font-extrabold">Lowest</span>}
      </div>

      <div className="mt-2 flex items-baseline gap-2">
        <span className={cx("font-display text-2xl font-extrabold", out && "line-through decoration-tomato")}>{inr(p.price)}</span>
        {p.mrp !== null && p.mrp > p.price && <span className="text-sm text-muted line-through">{inr(p.mrp)}</span>}
      </div>

      <div className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-sm">
        {p.discount_pct ? <span className="font-semibold text-leaf">{Math.round(p.discount_pct)}% off</span> : null}
        {out ? (
          <span className="font-semibold text-tomato">Out of stock</span>
        ) : (
          <span className="text-muted">{p.delivery_minutes ? `${p.delivery_minutes} min delivery` : "In stock"}</span>
        )}
      </div>
      <p className="mt-2 text-xs text-muted">Updated {timeAgo(p.scraped_at)}</p>
    </div>
  );
}
