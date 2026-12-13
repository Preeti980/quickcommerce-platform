"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { DynamicForm, type FieldConfig } from "@/components/forms/DynamicForm";
import { homeFor, useAuth } from "@/context/AuthContext";
import { useToast } from "@/context/ToastContext";

const fields: FieldConfig[] = [
  { name: "email", label: "Email", type: "email", required: true },
  { name: "password", label: "Password", type: "password", required: true },
];

export default function LoginPage() {
  const { login } = useAuth();
  const router = useRouter();
  const toast = useToast();

  return (
    <div className="mx-auto max-w-md px-4 py-12">
      <h1 className="mb-1 text-3xl font-bold">Log in</h1>
      <p className="mb-6 text-muted">
        New here? <Link href="/register" className="font-semibold underline">Create an account</Link>
      </p>
      <div className="rounded-xl border border-line bg-surface p-6">
        <DynamicForm
          fields={fields}
          submitLabel="Log in"
          onSubmit={async (v) => {
            try {
              const user = await login(v.email, v.password);
              const next = sessionStorage.getItem("qc_next");
              sessionStorage.removeItem("qc_next");
              router.push(next ?? homeFor(user));
            } catch (e) {
              toast.error((e as Error).message);
            }
          }}
        />
      </div>
    </div>
  );
}
