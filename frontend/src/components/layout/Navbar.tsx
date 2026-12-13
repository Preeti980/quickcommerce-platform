"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth, homeFor } from "@/context/AuthContext";
import { useCart } from "@/context/CartContext";
import { cx } from "@/lib/format";
import { Button, ButtonLink } from "@/components/ui/Button";

const links = [
  { href: "/", label: "Compare prices" },
  { href: "/shop", label: "Marketplace" },
];

export function Navbar() {
  const pathname = usePathname();
  const { user, logout, loading } = useAuth();
  const { count } = useCart();

  return (
    <header className="border-b border-line bg-surface">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
        <Link href="/" className="flex items-center gap-2 font-display text-xl font-extrabold">
          <span className="price-tag inline-block h-6 w-9" aria-hidden />
          Shelfwise
        </Link>
        <nav className="flex flex-1 flex-wrap items-center gap-1" aria-label="Main">
          {links.map((l) => {
            const active = l.href === "/" ? pathname === "/" : pathname.startsWith(l.href);
            return (
              <Link
                key={l.href}
                href={l.href}
                aria-current={active ? "page" : undefined}
                className={cx("rounded-md px-3 py-1.5 font-semibold", active ? "bg-ink text-white" : "hover:bg-ink/8")}
              >
                {l.label}
              </Link>
            );
          })}
        </nav>
        <div className="flex items-center gap-2">
          {(!user || user.role === "customer") && (
            <>
              <Link href="/cart" className="rounded-md px-3 py-1.5 font-semibold hover:bg-ink/8">
                Cart{count > 0 && <span className="ml-1.5 rounded-full bg-tag px-2 py-0.5 text-xs font-bold">{count}</span>}
              </Link>
              {user && <Link href="/orders" className="rounded-md px-3 py-1.5 font-semibold hover:bg-ink/8">My orders</Link>}
            </>
          )}
          {!loading && user && (
            <>
              {user.role !== "customer" && <ButtonLink href={homeFor(user)} variant="secondary" size="sm">Dashboard</ButtonLink>}
              <span className="hidden text-sm text-muted sm:inline">{user.name}</span>
              <Button variant="ghost" size="sm" onClick={logout}>Log out</Button>
            </>
          )}
          {!loading && !user && (
            <>
              <ButtonLink href="/login" variant="ghost" size="sm">Log in</ButtonLink>
              <ButtonLink href="/register" size="sm">Sign up</ButtonLink>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
