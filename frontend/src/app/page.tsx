"use client";
import { useState } from "react";
import { Button } from "@/components/ui/Button";
import { Input, Select } from "@/components/ui/Controls";
import { EmptyState, ErrorState, Skeleton } from "@/components/ui/States";
import { CompareCard } from "@/components/product/CompareCard";
import { useToast } from "@/context/ToastContext";
import { useAsync } from "@/hooks/useAsync";
import { useDebounce } from "@/hooks/useDebounce";
import { compareService } from "@/services";
import type { CompareFilters } from "@/types";

const SUGGESTIONS = ["Amul milk", "Tata salt", "Aashirvaad atta", "Fortune oil", "Maggi"];

export default function ComparePage() {
  const toast = useToast();
  const [q, setQ] = useState("");
  const [platform, setPlatform] = useState("");
  const [inStockOnly, setInStockOnly] = useState(false);
  const [maxPrice, setMaxPrice] = useState("");
  const [sort, setSort] = useState<NonNullable<CompareFilters["sort"]>>("price_asc");
  const [refreshing, setRefreshing] = useState(false);

  const dq = useDebounce(q);
  const dMax = useDebounce(maxPrice);

  const platforms = useAsync(() => compareService.platforms(), []);
  const results = useAsync(
    () =>
      compareService.search({
        q: dq.trim() || undefined,
        platform: platform || undefined,
        in_stock: inStockOnly || undefined,
        max_price: dMax ? Number(dMax) : undefined,
        sort,
      }),
    [dq, platform, inStockOnly, dMax, sort],
  );

  const fetchFresh = async () => {
    setRefreshing(true);
    try {
      await compareService.search({ q: q.trim() || undefined, live: true });
      results.reload();
      toast.success("Prices refreshed");
    } catch (e) {
      toast.error((e as Error).message);
    } finally {
      setRefreshing(false);
    }
  };

  const list = results.data ?? [];

  return (
    <div className="mx-auto max-w-6xl px-4 py-8">
      <section className="mb-8 max-w-3xl">
        <h1 className="text-4xl font-extrabold leading-tight sm:text-5xl">Same groceries. Different prices.</h1>
        <p className="mt-3 text-lg text-muted">
          Search a product and see what Blinkit, Zepto and others charge right now, including delivery time and stock.
        </p>
        <label htmlFor="search" className="sr-only">Search products</label>
        <Input
          id="search"
          type="search"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Try “amul milk” or “atta”"
          className="mt-5 h-14 text-lg"
          autoComplete="off"
        />
        <div className="mt-3 flex flex-wrap gap-2">
          {SUGGESTIONS.map((s) => (
            <button
              key={s}
              onClick={() => setQ(s)}
              className="rounded-full border border-ink/25 bg-surface px-3 py-1 text-sm font-medium hover:border-ink"
            >
              {s}
            </button>
          ))}
        </div>
      </section>

      <section aria-label="Filters" className="mb-5 flex flex-wrap items-end gap-3 rounded-xl border border-line bg-surface p-3">
        <div className="w-40">
          <label htmlFor="platform" className="mb-1 block text-sm font-semibold">Platform</label>
          <Select id="platform" value={platform} onChange={(e) => setPlatform(e.target.value)}>
            <option value="">All platforms</option>
            {platforms.data?.map((p) => <option key={p.id} value={p.name}>{p.name}</option>)}
          </Select>
        </div>
        <div className="w-36">
          <label htmlFor="max" className="mb-1 block text-sm font-semibold">Max price (₹)</label>
          <Input id="max" type="number" min={0} inputMode="numeric" value={maxPrice} onChange={(e) => setMaxPrice(e.target.value)} placeholder="Any" />
        </div>
        <div className="w-48">
          <label htmlFor="sort" className="mb-1 block text-sm font-semibold">Sort by</label>
          <Select id="sort" value={sort} onChange={(e) => setSort(e.target.value as typeof sort)}>
            <option value="price_asc">Price: low to high</option>
            <option value="price_desc">Price: high to low</option>
            <option value="discount_desc">Biggest discount</option>
            <option value="name">Name</option>
          </Select>
        </div>
        <label className="flex h-10 items-center gap-2 font-medium">
          <input type="checkbox" className="size-4 accent-ink" checked={inStockOnly} onChange={(e) => setInStockOnly(e.target.checked)} />
          In stock only
        </label>
        <Button variant="secondary" className="ml-auto" onClick={fetchFresh} loading={refreshing}>
          Fetch fresh prices
        </Button>
      </section>

      {results.error ? (
        <ErrorState message={results.error} onRetry={results.reload} />
      ) : results.loading && !results.data ? (
        <div className="space-y-4">{[0, 1, 2].map((i) => <Skeleton key={i} className="h-52" />)}</div>
      ) : list.length === 0 ? (
        <EmptyState
          title="No matching products"
          hint="Try a shorter name, remove a filter, or fetch fresh prices to ask the platforms directly."
        />
      ) : (
        <>
          <p className="mb-3 text-sm text-muted" aria-live="polite">
            {list.length} product{list.length === 1 ? "" : "s"}
            {results.loading && " · updating…"}
          </p>
          <div className="space-y-4">{list.map((p) => <CompareCard key={p.id} product={p} />)}</div>
        </>
      )}
    </div>
  );
}
