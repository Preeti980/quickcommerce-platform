"use client";
import { AuthGuard } from "@/components/layout/AuthGuard";
import { ButtonLink } from "@/components/ui/Button";
import { EmptyState, ErrorState, PageHeader, Skeleton } from "@/components/ui/States";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { useAsync } from "@/hooks/useAsync";
import { dateTime, inr } from "@/lib/format";
import { orderService } from "@/services";

function OrdersInner() {
  const { data, loading, error, reload } = useAsync(() => orderService.mine(), []);
  if (error) return <ErrorState message={error} onRetry={reload} />;
  if (loading) return <div className="space-y-3">{[0, 1].map((i) => <Skeleton key={i} className="h-36" />)}</div>;
  if (!data?.length) return <EmptyState title="No orders yet" hint="Orders you place will show up here." action={<ButtonLink href="/shop">Start shopping</ButtonLink>} />;

  return (
    <div className="space-y-4">
      {data.map((o) => (
        <article key={o.id} className="rounded-xl border border-line bg-surface p-5">
          <header className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-lg font-bold">Order #{o.id}</h2>
              <p className="text-sm text-muted">{dateTime(o.created_at)}</p>
            </div>
            <div className="flex items-center gap-2">
              <StatusBadge status={o.status} />
              {o.payment_status && <StatusBadge status={o.payment_status} label={`Payment ${o.payment_status}`} />}
            </div>
          </header>
          <ul className="mt-3 divide-y divide-line text-sm">
            {o.items.map((i) => (
              <li key={i.id} className="flex flex-wrap items-center justify-between gap-2 py-2">
                <span>{i.quantity} × {i.product_name} <span className="text-muted">from {i.vendor_name}</span></span>
                <span className="flex items-center gap-3"><StatusBadge status={i.vendor_status} /><strong>{inr(i.line_total)}</strong></span>
              </li>
            ))}
          </ul>
          <p className="mt-3 text-right text-lg font-bold">Total {inr(o.total)}</p>
        </article>
      ))}
    </div>
  );
}

export default function OrdersPage() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-8">
      <PageHeader title="My orders" />
      <AuthGuard roles={["customer"]}><OrdersInner /></AuthGuard>
    </div>
  );
}
