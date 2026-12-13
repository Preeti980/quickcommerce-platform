"use client";
import { useState, type FormEvent } from "react";
import { Button } from "@/components/ui/Button";
import { Input, Select, Textarea } from "@/components/ui/Controls";

export interface FieldConfig {
  name: string;
  label: string;
  type?: "text" | "email" | "password" | "number" | "textarea" | "select";
  required?: boolean;
  placeholder?: string;
  help?: string;
  min?: number;
  max?: number;
  minLength?: number;
  maxLength?: number;
  step?: number;
  options?: { value: string | number; label: string }[]; // for type "select"
}
export type FormValues = Record<string, string>;

/** Build any form by describing its fields: vendor registration, product add/edit, category, login, checkout. */
export function DynamicForm({ fields, initialValues = {}, submitLabel, onSubmit, onCancel }: {
  fields: FieldConfig[];
  initialValues?: FormValues;
  submitLabel: string;
  onSubmit: (values: FormValues) => Promise<void> | void;
  onCancel?: () => void;
}) {
  const [values, setValues] = useState<FormValues>(() =>
    Object.fromEntries(fields.map((f) => [f.name, initialValues[f.name] ?? ""])),
  );
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);

  const validate = () => {
    const next: Record<string, string> = {};
    for (const f of fields) {
      const v = (values[f.name] ?? "").trim();
      if (f.required && !v) next[f.name] = `${f.label} is required`;
      else if (v) {
        if (f.minLength && v.length < f.minLength) next[f.name] = `${f.label} must be at least ${f.minLength} characters`;
        if (f.type === "email" && !/^\S+@\S+\.\S+$/.test(v)) next[f.name] = "Enter a valid email address";
        if (f.type === "number") {
          const n = Number(v);
          if (Number.isNaN(n)) next[f.name] = `${f.label} must be a number`;
          else if (f.min !== undefined && n < f.min) next[f.name] = `${f.label} must be at least ${f.min}`;
          else if (f.max !== undefined && n > f.max) next[f.name] = `${f.label} must be at most ${f.max}`;
        }
      }
    }
    setErrors(next);
    return Object.keys(next).length === 0;
  };

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    if (!validate()) return;
    setBusy(true);
    try {
      await onSubmit(values);
    } finally {
      setBusy(false);
    }
  };

  return (
    <form onSubmit={submit} noValidate className="space-y-4">
      {fields.map((f) => {
        const id = `field-${f.name}`;
        const common = {
          id, name: f.name, value: values[f.name] ?? "", placeholder: f.placeholder, required: f.required,
          "aria-invalid": !!errors[f.name], "aria-describedby": errors[f.name] ? `${id}-err` : undefined,
          onChange: (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
            setValues((v) => ({ ...v, [f.name]: e.target.value })),
        };
        return (
          <div key={f.name}>
            <label htmlFor={id} className="mb-1 block text-sm font-semibold">{f.label}</label>
            {f.type === "textarea" ? (
              <Textarea {...common} maxLength={f.maxLength} />
            ) : f.type === "select" ? (
              <Select {...common}>
                <option value="">Select…</option>
                {f.options?.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
              </Select>
            ) : (
              <Input {...common} type={f.type ?? "text"} min={f.min} max={f.max} step={f.step} maxLength={f.maxLength} />
            )}
            {f.help && !errors[f.name] && <p className="mt-1 text-xs text-muted">{f.help}</p>}
            {errors[f.name] && <p id={`${id}-err`} className="mt-1 text-xs font-medium text-tomato">{errors[f.name]}</p>}
          </div>
        );
      })}
      <div className="flex justify-end gap-2 pt-2">
        {onCancel && <Button type="button" variant="ghost" onClick={onCancel}>Cancel</Button>}
        <Button type="submit" loading={busy}>{submitLabel}</Button>
      </div>
    </form>
  );
}
