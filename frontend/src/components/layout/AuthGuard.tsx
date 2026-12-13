"use client";
import { useEffect, type ReactNode } from "react";
import { useRouter, usePathname } from "next/navigation";
import { useAuth, homeFor } from "@/context/AuthContext";
import { ButtonLink } from "@/components/ui/Button";
import { EmptyState, Skeleton } from "@/components/ui/States";
import type { Role } from "@/types";

/** Wrap any page/layout: redirects to /login when signed out, blocks the wrong role. */
export function AuthGuard({ roles, children }: { roles: Role[]; children: ReactNode }) {
  const { user, loading } = useAuth();
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    if (!loading && !user) {
      sessionStorage.setItem("qc_next", pathname);
      router.replace("/login");
    }
  }, [loading, user, router, pathname]);

  if (loading || !user) return <div className="mx-auto max-w-6xl p-6"><Skeleton className="h-40" /></div>;
  if (!roles.includes(user.role)) {
    return (
      <div className="mx-auto max-w-xl p-6">
        <EmptyState
          title="You don't have access to this page"
          hint={`This area is for ${roles.join(" or ")} accounts.`}
          action={<ButtonLink href={homeFor(user)}>Go to my area</ButtonLink>}
        />
      </div>
    );
  }
  return <>{children}</>;
}
