"use client";
import { useState } from "react";
import { DynamicForm, type FieldConfig } from "@/components/forms/DynamicForm";
import { Button } from "@/components/ui/Button";
import { ConfirmModal } from "@/components/ui/ConfirmModal";
import { DataTable, type Column } from "@/components/ui/DataTable";
import { Modal } from "@/components/ui/Modal";
import { ErrorState, PageHeader } from "@/components/ui/States";
import { useToast } from "@/context/ToastContext";
import { useAsync } from "@/hooks/useAsync";
import { adminService, catalogService } from "@/services";
import type { Category } from "@/types";

const fields: FieldConfig[] = [{ name: "name", label: "Category name", required: true, minLength: 2, maxLength: 100 }];

export default function AdminCategories() {
  const toast = useToast();
  const { data, loading, error, reload } = useAsync(() => catalogService.categories(), []);
  const [editing, setEditing] = useState<Category | null>(null);
  const [adding, setAdding] = useState(false);
  const [deleting, setDeleting] = useState<Category | null>(null);

  const columns: Column<Category>[] = [
    { key: "name", header: "Category", render: (c) => <span className="font-semibold">{c.name}</span> },
    {
      key: "actions", header: "", align: "right",
      render: (c) => (
        <div className="flex justify-end gap-1">
          <Button size="sm" variant="secondary" onClick={() => setEditing(c)}>Rename</Button>
          <Button size="sm" variant="ghost" onClick={() => setDeleting(c)}>Delete</Button>
        </div>
      ),
    },
  ];

  return (
    <>
      <PageHeader title="Categories" subtitle="How products are grouped in the marketplace." actions={<Button onClick={() => setAdding(true)}>Add category</Button>} />
      {error ? <ErrorState message={error} onRetry={reload} /> : (
        <DataTable columns={columns} rows={data ?? []} rowKey={(c) => c.id} loading={loading} emptyTitle="No categories" emptyHint="Add one so vendors can organise their products." />
      )}

      <Modal open={adding || !!editing} title={editing ? "Rename category" : "Add category"} onClose={() => { setAdding(false); setEditing(null); }}>
        <DynamicForm
          key={editing?.id ?? "new"}
          fields={fields}
          initialValues={{ name: editing?.name ?? "" }}
          submitLabel={editing ? "Save name" : "Add category"}
          onCancel={() => { setAdding(false); setEditing(null); }}
          onSubmit={async (v) => {
            try {
              if (editing) await adminService.updateCategory(editing.id, v.name.trim());
              else await adminService.createCategory(v.name.trim());
              toast.success(editing ? "Category renamed" : "Category added");
              setAdding(false); setEditing(null); reload();
            } catch (e) { toast.error((e as Error).message); }
          }}
        />
      </Modal>
      <ConfirmModal
        open={!!deleting}
        title="Delete category?"
        message={`Products in “${deleting?.name}” will become uncategorised.`}
        confirmLabel="Delete category"
        onClose={() => setDeleting(null)}
        onConfirm={async () => {
          try { await adminService.removeCategory(deleting!.id); toast.success("Category deleted"); setDeleting(null); reload(); }
          catch (e) { toast.error((e as Error).message); }
        }}
      />
    </>
  );
}
