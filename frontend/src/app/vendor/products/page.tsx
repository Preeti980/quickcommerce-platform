"use client";
import { useState } from "react";
import { ProductFormModal } from "@/components/forms/ProductFormModal";
import { Button } from "@/components/ui/Button";
import { ConfirmModal } from "@/components/ui/ConfirmModal";
import { DataTable, type Column } from "@/components/ui/DataTable";
import { ErrorState, PageHeader } from "@/components/ui/States";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { useAuth } from "@/context/AuthContext";
import { useToast } from "@/context/ToastContext";
import { useAsync } from "@/hooks/useAsync";
import { inr } from "@/lib/format";
import { catalogService, vendorService } from "@/services";
import type { Product } from "@/types";

export default function VendorProducts() {
  const { user } = useAuth();
  const toast = useToast();
  const products = useAsync(() => vendorService.products(), []);
  const categories = useAsync(() => catalogService.categories(), []);
  const [editing, setEditing] = useState<Product | null>(null);
  const [adding, setAdding] = useState(false);
  const [deleting, setDeleting] = useState<Product | null>(null);
  const approved = user?.vendor_status === "approved";

  const columns: Column<Product>[] = [
    { key: "name", header: "Product", render: (p) => <div><p className="font-semibold">{p.name}</p><p className="text-xs text-muted">{p.category_name ?? "Uncategorised"}</p></div> },
    { key: "price", header: "Price", render: (p) => inr(p.price) },
    { key: "quantity", header: "Stock", render: (p) => <StatusBadge status={p.quantity > 0 ? "in stock" : "out of stock"} label={String(p.quantity)} /> },
    { key: "is_active", header: "Visibility", render: (p) => <StatusBadge status={p.is_active ? "active" : "inactive"} label={p.is_active ? "Listed" : "Hidden"} /> },
    {
      key: "actions", header: "", align: "right",
      render: (p) => (
        <div className="flex justify-end gap-1">
          <Button size="sm" variant="secondary" onClick={() => setEditing(p)}>Edit</Button>
          <Button size="sm" variant="ghost" onClick={() => setDeleting(p)}>Delete</Button>
        </div>
      ),
    },
  ];

  return (
    <>
      <PageHeader
        title="Products"
        subtitle="Set prices and stock for what you sell."
        actions={<Button disabled={!approved} onClick={() => setAdding(true)}>Add product</Button>}
      />
      {!approved && <p className="mb-4 rounded-lg bg-tag/30 px-3 py-2 text-sm">You can add and edit products once an admin approves your shop.</p>}
      {products.error ? <ErrorState message={products.error} onRetry={products.reload} /> : (
        <DataTable
          columns={columns}
          rows={products.data?.items ?? []}
          rowKey={(p) => p.id}
          loading={products.loading}
          emptyTitle="No products yet"
          emptyHint="Add your first product to start selling."
        />
      )}

      <ProductFormModal
        open={adding || !!editing}
        product={editing}
        categories={categories.data ?? []}
        onClose={() => { setAdding(false); setEditing(null); }}
        onSubmit={async (data) => {
          try {
            if (editing) await vendorService.update(editing.id, data);
            else await vendorService.create(data);
            toast.success(editing ? "Product updated" : "Product added");
            setAdding(false); setEditing(null); products.reload();
          } catch (e) { toast.error((e as Error).message); }
        }}
      />
      <ConfirmModal
        open={!!deleting}
        title="Delete product?"
        message={`“${deleting?.name}” will be removed from the marketplace. Products that were already ordered are hidden instead, so order history stays intact.`}
        confirmLabel="Delete product"
        onClose={() => setDeleting(null)}
        onConfirm={async () => {
          try { await vendorService.remove(deleting!.id); toast.success("Product deleted"); setDeleting(null); products.reload(); }
          catch (e) { toast.error((e as Error).message); }
        }}
      />
    </>
  );
}
