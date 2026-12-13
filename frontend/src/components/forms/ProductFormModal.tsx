"use client";
import { DynamicForm, type FieldConfig, type FormValues } from "./DynamicForm";
import { Modal } from "@/components/ui/Modal";
import type { Category, Product, ProductInput } from "@/types";

const fieldsFor = (categories: Category[]): FieldConfig[] => [
  { name: "name", label: "Product name", required: true, minLength: 2, maxLength: 255 },
  { name: "category_id", label: "Category", type: "select", options: categories.map((c) => ({ value: c.id, label: c.name })) },
  { name: "brand", label: "Brand" },
  { name: "size", label: "Size / pack", placeholder: "e.g. 500g", help: "Shown next to the name." },
  { name: "price", label: "Price (₹)", type: "number", required: true, min: 0.01, step: 0.01 },
  { name: "quantity", label: "Stock quantity", type: "number", required: true, min: 0, step: 1 },
  { name: "image_url", label: "Image URL", placeholder: "https://…" },
  { name: "description", label: "Description", type: "textarea", maxLength: 5000 },
];

/** Add and edit share one modal: pass `product` to edit, omit it to create. */
export function ProductFormModal({ open, product, categories, onSubmit, onClose }: {
  open: boolean; product?: Product | null; categories: Category[];
  onSubmit: (data: ProductInput) => Promise<void>; onClose: () => void;
}) {
  const initial: FormValues = product
    ? {
        name: product.name, category_id: String(product.category_id ?? ""), brand: product.brand ?? "", size: product.size ?? "",
        price: String(product.price ?? ""), quantity: String(product.quantity), image_url: product.image_url ?? "",
        description: product.description ?? "",
      }
    : {};
  return (
    <Modal open={open} title={product ? "Edit product" : "Add product"} onClose={onClose}>
      <DynamicForm
        key={product?.id ?? "new"}
        fields={fieldsFor(categories)}
        initialValues={initial}
        submitLabel={product ? "Save changes" : "Add product"}
        onCancel={onClose}
        onSubmit={(v) =>
          onSubmit({
            name: v.name.trim(),
            category_id: v.category_id ? Number(v.category_id) : null,
            brand: v.brand.trim() || null,
            size: v.size.trim() || null,
            price: Number(v.price),
            quantity: Number(v.quantity),
            image_url: v.image_url.trim() || null,
            description: v.description.trim() || null,
          })
        }
      />
    </Modal>
  );
}
