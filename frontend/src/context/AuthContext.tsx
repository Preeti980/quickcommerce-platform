"use client";
import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { tokenStore } from "@/lib/api";
import { authService } from "@/services";
import type { TokenOut, User } from "@/types";

interface AuthValue {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<User>;
  register: (data: { name: string; email: string; password: string; shop_name?: string }) => Promise<User>;
  logout: () => void;
  refresh: () => Promise<void>;
}
const AuthCtx = createContext<AuthValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const accept = (t: TokenOut) => {
    tokenStore.set(t.access_token);
    setUser(t.user);
    return t.user;
  };
  const logout = useCallback(() => {
    tokenStore.clear();
    setUser(null);
  }, []);
  const refresh = useCallback(async () => {
    if (!tokenStore.get()) return;
    try { setUser(await authService.me()); } catch { logout(); }
  }, [logout]);

  useEffect(() => {
    refresh().finally(() => setLoading(false));
    window.addEventListener("auth:expired", logout);
    return () => window.removeEventListener("auth:expired", logout);
  }, [refresh, logout]);

  const value: AuthValue = {
    user, loading, logout, refresh,
    login: async (email, password) => accept(await authService.login(email, password)),
    register: async ({ name, email, password, shop_name }) =>
      accept(shop_name ? await authService.registerVendor(name, email, password, shop_name) : await authService.register(name, email, password)),
  };
  return <AuthCtx.Provider value={value}>{children}</AuthCtx.Provider>;
}

export const useAuth = () => {
  const ctx = useContext(AuthCtx);
  if (!ctx) throw new Error("useAuth must be used inside <Providers>");
  return ctx;
};

export const homeFor = (user: User) => (user.role === "admin" ? "/admin" : user.role === "vendor" ? "/vendor" : "/shop");
