"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { DynamicForm, type FieldConfig } from "@/components/forms/DynamicForm";
import { homeFor, useAuth } from "@/context/AuthContext";
import { useToast } from "@/context/ToastContext";
import { cx } from "@/lib/format";

const base: FieldConfig[] = [
  { name: "name", label: "Full name", required: true, minLength: 2 },
  { name: "email", label: "Email", type: "email", required: true },
  { name: "password", label: "Password", type: "password", required: true, minLength: 8, help: "At least 8 characters." },
];
const vendorExtra: FieldConfig[] = [
  { name: "shop_name", label: "Shop name", required: true, minLength: 2 },
];

export default function RegisterPage() {
  const [kind, setKind] = useState<"customer" | "vendor">("customer");
  const { register } = useAuth();
  const router = useRouter();
  const toast = useToast();

  return (
    <div className="mx-auto max-w-md px-4 py-12">
      <h1 className="mb-1 text-3xl font-bold">Create an account</h1>
      <p className="mb-6 text-muted">
        Already registered? <Link href="/login" className="font-semibold underline">Log in</Link>
      </p>

      <div role="tablist" aria-label="Account type" className="mb-4 grid grid-cols-2 gap-1 rounded-lg bg-ink/8 p-1">
        {(["customer", "vendor"] as const).map((k) => (
          <button
            key={k}
            role="tab"
            aria-selected={kind === k}
            onClick={() => setKind(k)}
            className={cx("rounded-md py-2 font-semibold", kind === k ? "bg-surface" : "text-muted")}
          >
            {k === "customer" ? "I want to buy" : "I want to sell"}
          </button>
        ))}
      </div>

      <div className="rounded-xl border border-line bg-surface p-6">
        {kind === "vendor" && (
          <p className="mb-4 rounded-lg bg-tag/30 px-3 py-2 text-sm">
            Vendor accounts are reviewed by an admin before you can list products.
          </p>
        )}
        <DynamicForm
          key={kind}
          fields={kind === "vendor" ? [...base, ...vendorExtra] : base}
          submitLabel={kind === "vendor" ? "Register shop" : "Create account"}
          onSubmit={async (v) => {
            try {
              const user = await register({ name: v.name, email: v.email, password: v.password, shop_name: kind === "vendor" ? v.shop_name : undefined });
              toast.success("Account created");
              router.push(homeFor(user));
            } catch (e) {
              toast.error((e as Error).message);
            }
          }}
        />
      </div>
    </div>
  );
}
