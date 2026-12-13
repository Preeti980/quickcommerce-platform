"use client";
import Link from "next/link";
import { Button, ButtonLink } from "@/components/ui/Button";
import { Input } from "@/components/ui/Controls";
import { EmptyState, PageHeader } from "@/components/ui/States";
import { ProductImage } from "@/components/product/ProductImage";
import { useCart } from "@/context/CartContext";
import { inr } from "@/lib/format";

export default function CartPage() {
  const { lines, total, setQuantity, remove } = useCart();

  if (!lines.length) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-10">
        <EmptyState title="Your cart is empty" hint="Add something from the marketplace to get started." action={<ButtonLink href="/shop">Browse marketplace</ButtonLink>} />
      </div>
    );
  }
  return (
    <div className="mx-auto max-w-4xl px-4 py-8">
      <PageHeader title="Your cart" />
      <ul className="divide-y divide-line rounded-xl border border-line bg-surface">
        {lines.map(({ product, quantity }) => (
          <li key={product.id} className="flex flex-wrap items-center gap-4 p-4">
            <ProductImage src={product.image_url} alt={product.name} className="size-16 rounded-lg" />
            <div className="min-w-0 flex-1">
              <Link href={`/shop/${product.id}`} className="font-display font-bold hover:underline">{product.name}</Link>
              <p className="text-sm text-muted">Sold by {product.vendor_name} · {inr(product.price)} each</p>
            </div>
            <div className="w-20">
              <label htmlFor={`q-${product.id}`} className="sr-only">Quantity for {product.name}</label>
              <Input id={`q-${product.id}`} type="number" min={1} max={Math.max(1, product.quantity)} value={quantity} onChange={(e) => setQuantity(product.id, Number(e.target.value) || 1)} />
            </div>
            <p className="w-24 text-right font-bold">{inr((product.price ?? 0) * quantity)}</p>
            <Button variant="ghost" size="sm" onClick={() => remove(product.id)} aria-label={`Remove ${product.name}`}>Remove</Button>
          </li>
        ))}
      </ul>
      <div className="mt-6 flex flex-wrap items-center justify-between gap-4">
        <p className="text-xl">Total <strong className="font-display text-3xl font-extrabold">{inr(total)}</strong></p>
        <ButtonLink href="/checkout" size="lg">Go to checkout</ButtonLink>
      </div>
    </div>
  );
}
