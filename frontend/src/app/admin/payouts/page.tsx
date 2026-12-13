"use client";
import { useState } from "react";
import { Button } from "@/components/ui/Button";
import { Select } from "@/components/ui/Controls";
import { PageHeader } from "@/components/ui/States";
import { useToast } from "@/context/ToastContext";
import { useAsync } from "@/hooks/useAsync";
import { inr } from "@/lib/format";
import { adminService } from "@/services";

export default function AdminPayouts() {
  const toast = useToast();
  const vendors = useAsync(() => adminService.vendors("approved"), []);
  const [vendorId, setVendorId] = useState("");
  const [busy, setBusy] = useState(false);

  const settle = async () => {
    setBusy(true);
    try {
      const r = await adminService.settle(vendorId ? Number(vendorId) : undefined);
      toast.success(r.settled_items ? `Paid out ${inr(r.total_payout)} for ${r.settled_items} delivered item(s)` : "Nothing to settle: no delivered, unpaid items");
    } catch (e) { toast.error((e as Error).message); }
    finally { setBusy(false); }
  };

  return (
    <>
      <PageHeader title="Vendor payouts" subtitle="Pay vendors for delivered items. The marketplace commission is kept." />
      <div className="max-w-md rounded-xl border border-line bg-surface p-6">
        <label htmlFor="vendor" className="mb-1 block text-sm font-semibold">Vendor</label>
        <Select id="vendor" value={vendorId} onChange={(e) => setVendorId(e.target.value)}>
          <option value="">All approved vendors</option>
          {vendors.data?.map((v) => <option key={v.id} value={v.id}>{v.shop_name}</option>)}
        </Select>
        <p className="mt-2 text-sm text-muted">Only items marked delivered are paid. Cancelled items never create a payout.</p>
        <Button className="mt-4" loading={busy} onClick={settle}>Settle payouts</Button>
      </div>
    </>
  );
}
