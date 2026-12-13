"use client";
import { PageHeader, ErrorState, Skeleton } from "@/components/ui/States";
import { Stat } from "@/components/ui/Stat";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { useAuth } from "@/context/AuthContext";
import { useAsync } from "@/hooks/useAsync";
import { inr } from "@/lib/format";
import { vendorService } from "@/services";

export default function VendorOverview() {
  const { user } = useAuth();
  const { data, loading, error, reload } = useAsync(() => vendorService.earnings(), []);
  const status = user?.vendor_status;

  return (
    <>
      <PageHeader title="Overview" subtitle="Your sales and payouts at a glance." actions={status && <StatusBadge status={status} label={`Account ${status}`} />} />
      {status && status !== "approved" && (
        <div role="status" className="mb-6 rounded-xl border border-tag-deep bg-tag/30 px-4 py-3">
          {status === "pending"
            ? "Your shop is waiting for admin approval. You can add products once it is approved."
            : "Your shop was rejected. Contact the marketplace admin for details."}
        </div>
      )}
      {error ? <ErrorState message={error} onRetry={reload} /> : loading || !data ? (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">{[0, 1, 2].map((i) => <Skeleton key={i} className="h-24" />)}</div>
      ) : (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          <Stat label="Gross sales" value={inr(data.gross)} hint="Before commission" />
          <Stat label="Marketplace commission" value={inr(data.commission)} />
          <Stat label="Your payout" value={inr(data.payout)} />
          <Stat label="Paid out" value={inr(data.settled_payout)} hint="Settled by admin" />
          <Stat label="Waiting for payout" value={inr(data.unsettled_payout)} hint="Paid after items are delivered" />
        </div>
      )}
    </>
  );
}
