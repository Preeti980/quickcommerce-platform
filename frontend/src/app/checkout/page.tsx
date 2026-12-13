"use client";
import { useRouter } from "next/navigation";
import { DynamicForm, type FieldConfig } from "@/components/forms/DynamicForm";
import { AuthGuard } from "@/components/layout/AuthGuard";
import { ButtonLink } from "@/components/ui/Button";
import { EmptyState, PageHeader } from "@/components/ui/States";
import { useCart } from "@/context/CartContext";
import { useToast } from "@/context/ToastContext";
import { inr } from "@/lib/format";
import { orderService } from "@/services";

const fields: FieldConfig[] = [
  { name: "shipping_address", label: "Delivery address", type: "textarea", required: true, minLength: 5, maxLength: 500 },
  {
    name: "payment_method", label: "Payment method", type: "select", required: true,
    options: [
      { value: "cod", label: "Cash on delivery" },
      { value: "upi", label: "UPI (demo)" },
      { value: "card", label: "Card (demo)" },
    ],
  },
];

function CheckoutInner() {
  const { lines, total, clear } = useCart();
  const router = useRouter();
  const toast = useToast();

  if (!lines.length) {
    return <EmptyState title="Nothing to check out" hint="Your cart is empty." action={<ButtonLink href="/shop">Browse marketplace</ButtonLink>} />;
  }
  const vendors = new Set(lines.map((l) => l.product.vendor_name)).size;

  return (
    <div className="grid gap-8 md:grid-cols-[1fr_340px]">
      <div className="rounded-xl border border-line bg-surface p-6">
        <h2 className="mb-4 text-xl font-bold">Delivery and payment</h2>
        <DynamicForm
          fields={fields}
          initialValues={{ payment_method: "cod" }}
          submitLabel={`Place order · ${inr(total)}`}
          onSubmit={async (v) => {
            try {
              await orderService.place(lines.map((l) => ({ product_id: l.product.id, quantity: l.quantity })), v.shipping_address, v.payment_method);
              clear();
              toast.success("Order placed");
              router.push("/orders");
            } catch (e) {
              toast.error((e as Error).message);
            }
          }}
        />
      </div>
      <aside className="h-fit rounded-xl border border-line bg-surface p-6">
        <h2 className="mb-3 text-xl font-bold">Order summary</h2>
        <ul className="space-y-2 text-sm">
          {lines.map((l) => (
            <li key={l.product.id} className="flex justify-between gap-3">
              <span>{l.quantity} × {l.product.name}</span>
              <span className="font-semibold">{inr((l.product.price ?? 0) * l.quantity)}</span>
            </li>
          ))}
        </ul>
        <p className="mt-4 flex justify-between border-t border-line pt-3 text-lg font-bold"><span>Total</span><span>{inr(total)}</span></p>
        {vendors > 1 && <p className="mt-3 text-sm text-muted">Your items come from {vendors} shops, so they may arrive separately.</p>}
      </aside>
    </div>
  );
}

export default function CheckoutPage() {
  return (
    <div className="mx-auto max-w-5xl px-4 py-8">
      <PageHeader title="Checkout" />
      <AuthGuard roles={["customer"]}><CheckoutInner /></AuthGuard>
    </div>
  );
}
