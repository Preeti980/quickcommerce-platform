"use client";
import { Button } from "@/components/ui/Button";
import { DataTable, type Column } from "@/components/ui/DataTable";
import { ErrorState, PageHeader } from "@/components/ui/States";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { useToast } from "@/context/ToastContext";
import { useAsync } from "@/hooks/useAsync";
import { dateTime, inr } from "@/lib/format";
import { vendorService } from "@/services";
import type { ItemStatus, VendorOrderItem } from "@/types";

// The same transition rules the API enforces, so the UI only offers valid actions.
const NEXT: Record<ItemStatus, { to: ItemStatus; label: string; danger?: boolean }[]> = {
  pending: [{ to: "confirmed", label: "Confirm" }, { to: "cancelled", label: "Cancel", danger: true }],
  confirmed: [{ to: "shipped", label: "Mark shipped" }, { to: "cancelled", label: "Cancel", danger: true }],
  shipped: [{ to: "delivered", label: "Mark delivered" }],
  delivered: [],
  cancelled: [],
};

export default function VendorOrders() {
  const toast = useToast();
  const { data, loading, error, reload } = useAsync(() => vendorService.orders(), []);

  const change = async (item: VendorOrderItem, to: ItemStatus) => {
    try { await vendorService.setStatus(item.id, to); toast.success(`Order #${item.order_id} marked ${to}`); reload(); }
    catch (e) { toast.error((e as Error).message); }
  };

  const columns: Column<VendorOrderItem>[] = [
    { key: "order_id", header: "Order", render: (i) => <div><p className="font-semibold">#{i.order_id}</p><p className="text-xs text-muted">{dateTime(i.created_at)}</p></div> },
    { key: "product", header: "Item", render: (i) => `${i.quantity} × ${i.product_name}` },
    { key: "customer", header: "Customer", render: (i) => <div><p>{i.customer_name}</p><p className="max-w-48 truncate text-xs text-muted" title={i.shipping_address}>{i.shipping_address}</p></div> },
    { key: "total", header: "Total / payout", render: (i) => <div><p className="font-semibold">{inr(i.line_total)}</p><p className="text-xs text-muted">You get {inr(i.vendor_payout)}</p></div> },
    { key: "status", header: "Status", render: (i) => <StatusBadge status={i.vendor_status} /> },
    {
      key: "actions", header: "", align: "right",
      render: (i) => (
        <div className="flex justify-end gap-1">
          {NEXT[i.vendor_status].map((a) => (
            <Button key={a.to} size="sm" variant={a.danger ? "ghost" : "secondary"} onClick={() => change(i, a.to)}>{a.label}</Button>
          ))}
        </div>
      ),
    },
  ];

  return (
    <>
      <PageHeader title="Orders" subtitle="Items customers bought from your shop." />
      {error ? <ErrorState message={error} onRetry={reload} /> : (
        <DataTable columns={columns} rows={data ?? []} rowKey={(i) => i.id} loading={loading} emptyTitle="No orders yet" emptyHint="When customers buy your products, they appear here." />
      )}
    </>
  );
}
