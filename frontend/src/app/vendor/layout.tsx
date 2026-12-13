import type { ReactNode } from "react";
import { DashboardShell } from "@/components/layout/DashboardShell";

const nav = [
  { href: "/vendor", label: "Overview" },
  { href: "/vendor/products", label: "Products" },
  { href: "/vendor/orders", label: "Orders" },
];

export default function VendorLayout({ children }: { children: ReactNode }) {
  return <DashboardShell role="vendor" title="Seller area" nav={nav}>{children}</DashboardShell>;
}
