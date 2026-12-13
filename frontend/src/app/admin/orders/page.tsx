"use client";
import { DataTable, type Column } from "@/components/ui/DataTable";
import { ErrorState, PageHeader } from "@/components/ui/States";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { useAsync } from "@/hooks/useAsync";
import { dateTime, inr } from "@/lib/format";
import { adminService } from "@/services";
import type { Order } from "@/types";

export default function AdminOrders() {
  const { data, loading, error, reload } = useAsync(() => adminService.orders(), []);

  const columns: Column<Order>[] = [
    { key: "id", header: "Order", render: (o) => <div><p className="font-semibold">#{o.id}</p><p className="text-xs text-muted">{dateTime(o.created_at)}</p></div> },
    { key: "customer", header: "Customer", render: (o) => o.customer_name },
    {
      key: "items", header: "Items by vendor",
      render: (o) => (
        <ul className="space-y-1">
          {o.items.map((i) => (
            <li key={i.id} className="flex items-center gap-2 text-xs">
              <span>{i.quantity} × {i.product_name} <span className="text-muted">({i.vendor_name})</span></span>
              <StatusBadge status={i.vendor_status} />
            </li>
          ))}
        </ul>
      ),
    },
    { key: "total", header: "Total", align: "right", render: (o) => <span className="font-semibold">{inr(o.total)}</span> },
    { key: "payment", header: "Payment", render: (o) => o.payment_status ? <StatusBadge status={o.payment_status} /> : "–" },
    { key: "status", header: "Status", render: (o) => <StatusBadge status={o.status} /> },
  ];

  return (
    <>
      <PageHeader title="Orders" subtitle="All orders across vendors. One order can be fulfilled by several shops." />
      {error ? <ErrorState message={error} onRetry={reload} /> : (
        <DataTable columns={columns} rows={data ?? []} rowKey={(o) => o.id} loading={loading} emptyTitle="No orders yet" />
      )}
    </>
  );
}
