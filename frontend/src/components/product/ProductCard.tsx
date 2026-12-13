"use client";
import Link from "next/link";
import { Button } from "@/components/ui/Button";
import { useCart } from "@/context/CartContext";
import { useToast } from "@/context/ToastContext";
import { inr } from "@/lib/format";
import type { Product } from "@/types";
import { ProductImage } from "./ProductImage";

export function ProductCard({ product }: { product: Product }) {
  const { add } = useCart();
  const toast = useToast();
  const soldOut = product.quantity <= 0;

  return (
    <article className="flex flex-col overflow-hidden rounded-xl border border-line bg-surface">
      <Link href={`/shop/${product.id}`} className="block">
        <ProductImage src={product.image_url} alt={product.name} className="aspect-square w-full" />
      </Link>
      <div className="flex flex-1 flex-col gap-1 p-4">
        <p className="text-xs text-muted">{product.category_name ?? "Uncategorised"}</p>
        <Link href={`/shop/${product.id}`} className="font-display text-lg font-bold leading-snug hover:underline">
          {product.name}
        </Link>
        <p className="text-sm text-muted">Sold by {product.vendor_name}</p>
        <div className="mt-auto flex items-center justify-between gap-2 pt-3">
          <span className="font-display text-xl font-extrabold">{inr(product.price)}</span>
          <Button
            size="sm"
            disabled={soldOut}
            onClick={() => { add(product); toast.success(`${product.name} added to cart`); }}
          >
            {soldOut ? "Sold out" : "Add to cart"}
          </Button>
        </div>
      </div>
    </article>
  );
}
