import { inr } from "@/lib/format";
import type { CompareProduct } from "@/types";
import { PriceTile } from "./PriceTile";
import { ProductImage } from "./ProductImage";

export function CompareCard({ product }: { product: CompareProduct }) {
  const inStock = product.prices.filter((p) => p.in_stock);
  const highest = inStock.length ? Math.max(...inStock.map((p) => p.price)) : null;
  const saving = product.lowest_price !== null && highest !== null ? highest - product.lowest_price : 0;

  return (
    <article className="rounded-xl border border-line bg-surface p-4 sm:p-5">
      <div className="flex flex-col gap-4 sm:flex-row">
        <ProductImage src={product.image_url} alt={product.name} className="size-24 shrink-0 rounded-lg" />
        <div className="min-w-0 flex-1">
          <h2 className="text-xl font-bold">{product.name}</h2>
          <p className="text-sm text-muted">
            {[product.brand, product.size, product.category].filter(Boolean).join(" · ")}
          </p>
          {product.lowest_platform ? (
            <p className="mt-2 font-medium">
              Cheapest on <strong>{product.lowest_platform}</strong> at {inr(product.lowest_price)}
              {saving > 0 && <span className="text-leaf"> — saves {inr(saving)} vs the priciest in-stock option</span>}
            </p>
          ) : (
            <p className="mt-2 font-medium text-tomato">Not available on any platform right now</p>
          )}
        </div>
      </div>
      <div className="mt-4 flex flex-wrap gap-3">
        {product.prices.map((p) => <PriceTile key={p.platform} p={p} />)}
      </div>
    </article>
  );
}
