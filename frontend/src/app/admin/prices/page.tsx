"use client";
import { DynamicForm, type FieldConfig } from "@/components/forms/DynamicForm";
import { PageHeader } from "@/components/ui/States";
import { useToast } from "@/context/ToastContext";
import { adminService } from "@/services";

const fields: FieldConfig[] = [
  { name: "query", label: "Product search term", required: true, maxLength: 100, placeholder: "e.g. milk", help: "Asks every configured platform adapter and stores a new price snapshot." },
];

export default function AdminPrices() {
  const toast = useToast();
  return (
    <>
      <PageHeader title="Price data" subtitle="Refresh comparison prices on demand. A scheduler also does this automatically." />
      <div className="max-w-md rounded-xl border border-line bg-surface p-6">
        <DynamicForm
          fields={fields}
          submitLabel="Refresh prices"
          onSubmit={async (v) => {
            try { toast.success((await adminService.refreshPrices(v.query.trim())).message); }
            catch (e) { toast.error((e as Error).message); }
          }}
        />
      </div>
    </>
  );
}
