"use client";
import { useState } from "react";
import { Input, Select } from "@/components/ui/Controls";
import { Pagination } from "@/components/ui/Pagination";
import { EmptyState, ErrorState, PageHeader, Skeleton } from "@/components/ui/States";
import { ProductCard } from "@/components/product/ProductCard";
import { useAsync } from "@/hooks/useAsync";
import { useDebounce } from "@/hooks/useDebounce";
import { catalogService } from "@/services";

const PAGE_SIZE = 8;

export default function ShopPage() {
  const [q, setQ] = useState("");
  const [categoryId, setCategoryId] = useState("");
  const [sort, setSort] = useState("newest");
  const [maxPrice, setMaxPrice] = useState("");
  const [page, setPage] = useState(1);
  const dq = useDebounce(q);
  const dMax = useDebounce(maxPrice);

  const categories = useAsync(() => catalogService.categories(), []);
  const products = useAsync(
    () =>
      catalogService.products({
        q: dq.trim() || undefined,
        category_id: categoryId || undefined,
        max_price: dMax || undefined,
        sort,
        page,
        page_size: PAGE_SIZE,
      }),
    [dq, categoryId, dMax, sort, page],
  );
  const reset = <T,>(setter: (v: T) => void) => (v: T) => { setter(v); setPage(1); };

  return (
    <div className="mx-auto max-w-6xl px-4 py-8">
      <PageHeader title="Marketplace" subtitle="Products sold by independent, admin-approved vendors." />

      <div className="mb-6 grid gap-3 rounded-xl border border-line bg-surface p-3 sm:grid-cols-2 lg:grid-cols-4">
        <div>
          <label htmlFor="shop-q" className="mb-1 block text-sm font-semibold">Search</label>
          <Input id="shop-q" type="search" value={q} onChange={(e) => reset(setQ)(e.target.value)} placeholder="Rice, chai, cashews…" />
        </div>
        <div>
          <label htmlFor="shop-cat" className="mb-1 block text-sm font-semibold">Category</label>
          <Select id="shop-cat" value={categoryId} onChange={(e) => reset(setCategoryId)(e.target.value)}>
            <option value="">All categories</option>
            {categories.data?.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </Select>
        </div>
        <div>
          <label htmlFor="shop-max" className="mb-1 block text-sm font-semibold">Max price (₹)</label>
          <Input id="shop-max" type="number" min={0} value={maxPrice} onChange={(e) => reset(setMaxPrice)(e.target.value)} placeholder="Any" />
        </div>
        <div>
          <label htmlFor="shop-sort" className="mb-1 block text-sm font-semibold">Sort by</label>
          <Select id="shop-sort" value={sort} onChange={(e) => reset(setSort)(e.target.value)}>
            <option value="newest">Newest</option>
            <option value="price_asc">Price: low to high</option>
            <option value="price_desc">Price: high to low</option>
            <option value="name">Name</option>
          </Select>
        </div>
      </div>

      {products.error ? (
        <ErrorState message={products.error} onRetry={products.reload} />
      ) : products.loading && !products.data ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">{Array.from({ length: 8 }, (_, i) => <Skeleton key={i} className="h-72" />)}</div>
      ) : !products.data?.items.length ? (
        <EmptyState title="No products found" hint="Try another search or clear the filters." />
      ) : (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {products.data.items.map((p) => <ProductCard key={p.id} product={p} />)}
          </div>
          <Pagination page={page} pageSize={PAGE_SIZE} total={products.data.total} onChange={setPage} />
        </>
      )}
    </div>
  );
}
