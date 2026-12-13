"use client";
import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import type { CartLine, Product } from "@/types";

const KEY = "qc_cart";
interface CartValue {
  lines: CartLine[];
  count: number;
  total: number;
  add: (p: Product, qty?: number) => void;
  setQuantity: (productId: number, qty: number) => void;
  remove: (productId: number) => void;
  clear: () => void;
}
const CartCtx = createContext<CartValue | null>(null);

export function CartProvider({ children }: { children: ReactNode }) {
  const [lines, setLines] = useState<CartLine[]>([]);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    try { setLines(JSON.parse(window.localStorage.getItem(KEY) ?? "[]")); } catch { /* ignore corrupt cart */ }
    setReady(true);
  }, []);
  useEffect(() => {
    if (ready) window.localStorage.setItem(KEY, JSON.stringify(lines));
  }, [lines, ready]);

  const value = useMemo<CartValue>(() => {
    const cap = (p: Product, q: number) => Math.max(1, Math.min(q, Math.max(1, p.quantity)));
    return {
      lines,
      count: lines.reduce((n, l) => n + l.quantity, 0),
      total: lines.reduce((s, l) => s + (l.product.price ?? 0) * l.quantity, 0),
      add: (product, qty = 1) =>
        setLines((prev) => {
          const found = prev.find((l) => l.product.id === product.id);
          return found
            ? prev.map((l) => (l === found ? { product, quantity: cap(product, l.quantity + qty) } : l))
            : [...prev, { product, quantity: cap(product, qty) }];
        }),
      setQuantity: (id, qty) =>
        setLines((prev) => prev.map((l) => (l.product.id === id ? { ...l, quantity: cap(l.product, qty) } : l))),
      remove: (id) => setLines((prev) => prev.filter((l) => l.product.id !== id)),
      clear: () => setLines([]),
    };
  }, [lines]);

  return <CartCtx.Provider value={value}>{children}</CartCtx.Provider>;
}

export const useCart = () => {
  const ctx = useContext(CartCtx);
  if (!ctx) throw new Error("useCart must be used inside <Providers>");
  return ctx;
};
