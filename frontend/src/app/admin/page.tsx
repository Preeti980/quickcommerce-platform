"use client";
import { useState } from "react";
import { Button } from "@/components/ui/Button";
import { DataTable, type Column } from "@/components/ui/DataTable";
import { ErrorState, PageHeader } from "@/components/ui/States";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { useToast } from "@/context/ToastContext";
import { useAsync } from "@/hooks/useAsync";
import { cx, dateTime } from "@/lib/format";
import { adminService } from "@/services";
import type { Vendor, VendorStatus } from "@/types";

const FILTERS: { value: VendorStatus | ""; label: string }[] = [
  { value: "", label: "All" },
  { value: "pending", label: "Pending" },
  { value: "approved", label: "Approved" },
  { value: "rejected", label: "Rejected" },
];

export default function AdminVendors() {
  const toast = useToast();
  const [filter, setFilter] = useState<VendorStatus | "">("pending");
  const { data, loading, error, reload } = useAsync(() => adminService.vendors(filter || undefined), [filter]);

  const decide = async (v: Vendor, action: "approve" | "reject") => {
    try {
      await adminService.setVendor(v.id, action);
      toast.success(`${v.shop_name} ${action === "approve" ? "approved" : "rejected"}`);
      reload();
    } catch (e) { toast.error((e as Error).message); }
  };

  const columns: Column<Vendor>[] = [
    { key: "shop", header: "Shop", render: (v) => <div><p className="font-semibold">{v.shop_name}</p><p className="text-xs text-muted">{v.owner_name} · {v.owner_email}</p></div> },
    { key: "created", header: "Registered", render: (v) => dateTime(v.created_at) },
    { key: "rate", header: "Commission", render: (v) => `${Math.round(v.commission_rate * 100)}%` },
    { key: "status", header: "Status", render: (v) => <StatusBadge status={v.status} /> },
    {
      key: "actions", header: "", align: "right",
      render: (v) => (
        <div className="flex justify-end gap-1">
          {v.status !== "approved" && <Button size="sm" onClick={() => decide(v, "approve")}>Approve</Button>}
          {v.status !== "rejected" && <Button size="sm" variant="ghost" onClick={() => decide(v, "reject")}>Reject</Button>}
        </div>
      ),
    },
  ];

  return (
    <>
      <PageHeader title="Vendors" subtitle="Review registrations and decide who can sell." />
      <div role="tablist" aria-label="Filter vendors" className="mb-4 flex flex-wrap gap-1">
        {FILTERS.map((f) => (
          <button
            key={f.label}
            role="tab"
            aria-selected={filter === f.value}
            onClick={() => setFilter(f.value)}
            className={cx("rounded-full px-4 py-1.5 font-semibold", filter === f.value ? "bg-ink text-white" : "border border-ink/25 bg-surface hover:border-ink")}
          >
            {f.label}
          </button>
        ))}
      </div>
      {error ? <ErrorState message={error} onRetry={reload} /> : (
        <DataTable columns={columns} rows={data ?? []} rowKey={(v) => v.id} loading={loading} emptyTitle="No vendors in this view" emptyHint="Try another filter." />
      )}
    </>
  );
}
