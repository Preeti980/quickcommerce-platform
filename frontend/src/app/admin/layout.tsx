import type { ReactNode } from "react";
import { DashboardShell } from "@/components/layout/DashboardShell";

const nav = [
  { href: "/admin", label: "Vendors" },
  { href: "/admin/products", label: "Products" },
  { href: "/admin/categories", label: "Categories" },
  { href: "/admin/orders", label: "Orders" },
  { href: "/admin/payouts", label: "Vendor payouts" },
  { href: "/admin/prices", label: "Price data" },
];

export default function AdminLayout({ children }: { children: ReactNode }) {
  return <DashboardShell role="admin" title="Admin" nav={nav}>{children}</DashboardShell>;
}
