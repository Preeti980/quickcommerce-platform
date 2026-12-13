"use client";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Controls";
import { ErrorState, Skeleton } from "@/components/ui/States";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { ProductImage } from "@/components/product/ProductImage";
import { useCart } from "@/context/CartContext";
import { useToast } from "@/context/ToastContext";
import { useAsync } from "@/hooks/useAsync";
import { inr } from "@/lib/format";
import { catalogService } from "@/services";

export default function ProductDetailPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const { add } = useCart();
  const toast = useToast();
  const [qty, setQty] = useState(1);
  const { data: p, loading, error, reload } = useAsync(() => catalogService.product(id), [id]);

  if (loading) return <div className="mx-auto max-w-5xl px-4 py-8"><Skeleton className="h-96" /></div>;
  if (error || !p) return <div className="mx-auto max-w-5xl px-4 py-8"><ErrorState message={error ?? "Product not found"} onRetry={reload} /></div>;

  const soldOut = p.quantity <= 0;
  return (
    <div className="mx-auto max-w-5xl px-4 py-8">
      <Link href="/shop" className="text-sm font-semibold underline">Back to marketplace</Link>
      <div className="mt-4 grid gap-8 md:grid-cols-2">
        <ProductImage src={p.image_url} alt={p.name} className="aspect-square w-full rounded-xl" />
        <div>
          <p className="text-sm text-muted">{p.category_name ?? "Uncategorised"}</p>
          <h1 className="mt-1 text-3xl font-bold">{p.name}</h1>
          <p className="mt-1 text-muted">Sold by {p.vendor_name}</p>
          <p className="mt-4 font-display text-4xl font-extrabold">{inr(p.price)}</p>
          <div className="mt-2"><StatusBadge status={soldOut ? "out of stock" : "in stock"} label={soldOut ? "Out of stock" : `${p.quantity} in stock`} /></div>
          {p.description && <p className="mt-4 max-w-prose">{p.description}</p>}

          <div className="mt-6 flex items-end gap-3">
            <div className="w-24">
              <label htmlFor="qty" className="mb-1 block text-sm font-semibold">Quantity</label>
              <Input id="qty" type="number" min={1} max={Math.max(1, p.quantity)} value={qty} onChange={(e) => setQty(Math.max(1, Number(e.target.value) || 1))} />
            </div>
            <Button size="lg" disabled={soldOut} onClick={() => { add(p, qty); toast.success("Added to cart"); }}>Add to cart</Button>
            <Button size="lg" variant="secondary" disabled={soldOut} onClick={() => { add(p, qty); router.push("/cart"); }}>Buy now</Button>
          </div>
        </div>
      </div>
    </div>
  );
}
