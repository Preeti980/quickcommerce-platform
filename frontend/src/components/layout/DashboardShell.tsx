"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { cx } from "@/lib/format";
import { AuthGuard } from "./AuthGuard";
import type { Role } from "@/types";

export interface NavItem { href: string; label: string }

/** One shell for vendor and admin areas. Only the role and nav list differ. */
export function DashboardShell({ role, title, nav, children }: { role: Role; title: string; nav: NavItem[]; children: ReactNode }) {
  const pathname = usePathname();
  return (
    <AuthGuard roles={[role]}>
      <div className="mx-auto grid max-w-6xl gap-6 px-4 py-6 lg:grid-cols-[210px_1fr]">
        <aside>
          <p className="mb-2 font-display text-lg font-bold">{title}</p>
          <nav className="flex gap-1 overflow-x-auto lg:flex-col" aria-label={`${title} navigation`}>
            {nav.map((n) => {
              const active = n.href === nav[0].href ? pathname === n.href : pathname.startsWith(n.href);
              return (
                <Link
                  key={n.href}
                  href={n.href}
                  aria-current={active ? "page" : undefined}
                  className={cx(
                    "whitespace-nowrap rounded-md px-3 py-2 font-semibold",
                    active ? "bg-ink text-white" : "hover:bg-ink/8",
                  )}
                >
                  {n.label}
                </Link>
              );
            })}
          </nav>
        </aside>
        <section className="min-w-0">{children}</section>
      </div>
    </AuthGuard>
  );
}
