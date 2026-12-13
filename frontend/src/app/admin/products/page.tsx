"use client";
import { useState } from "react";
import { Button } from "@/components/ui/Button";
import { ConfirmModal } from "@/components/ui/ConfirmModal";
import { DataTable, type Column } from "@/components/ui/DataTable";
import { ErrorState, PageHeader } from "@/components/ui/States";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { useToast } from "@/context/ToastContext";
import { useAsync } from "@/hooks/useAsync";
import { inr } from "@/lib/format";
import { adminService } from "@/services";
import type { Product } from "@/types";

export default function AdminProducts() {
  const toast = useToast();
  const { data, loading, error, reload } = useAsync(() => adminService.products(), []);
  const [deleting, setDeleting] = useState<Product | null>(null);

  const toggle = async (p: Product) => {
    try { await adminService.setProductActive(p.id, !p.is_active); toast.success(p.is_active ? "Product hidden" : "Product listed"); reload(); }
    catch (e) { toast.error((e as Error).message); }
  };

  const columns: Column<Product>[] = [
    { key: "name", header: "Product", render: (p) => <div><p className="font-semibold">{p.name}</p><p className="text-xs text-muted">{p.category_name ?? "Uncategorised"}</p></div> },
    { key: "vendor", header: "Vendor", render: (p) => p.vendor_name },
    { key: "price", header: "Price", render: (p) => inr(p.price) },
    { key: "stock", header: "Stock", render: (p) => p.quantity },
    { key: "status", header: "Status", render: (p) => <StatusBadge status={p.is_active ? "active" : "inactive"} label={p.is_active ? "Listed" : "Hidden"} /> },
    {
      key: "actions", header: "", align: "right",
      render: (p) => (
        <div className="flex justify-end gap-1">
          <Button size="sm" variant="secondary" onClick={() => toggle(p)}>{p.is_active ? "Hide" : "List"}</Button>
          <Button size="sm" variant="ghost" onClick={() => setDeleting(p)}>Delete</Button>
        </div>
      ),
    },
  ];

  return (
    <>
      <PageHeader title="Products" subtitle="Every vendor product on the marketplace." />
      {error ? <ErrorState message={error} onRetry={reload} /> : (
        <DataTable columns={columns} rows={data?.items ?? []} rowKey={(p) => p.id} loading={loading} emptyTitle="No products yet" />
      )}
      <ConfirmModal
        open={!!deleting}
        title="Delete product?"
        message={`“${deleting?.name}” from ${deleting?.vendor_name} will be removed. If it was ordered before, it is hidden instead so order history stays intact.`}
        confirmLabel="Delete product"
        onClose={() => setDeleting(null)}
        onConfirm={async () => {
          try { await adminService.removeProduct(deleting!.id); toast.success("Product deleted"); setDeleting(null); reload(); }
          catch (e) { toast.error((e as Error).message); }
        }}
      />
    </>
  );
}
