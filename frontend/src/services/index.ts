import { api } from "@/lib/api";
import type {
  Category, CompareFilters, CompareProduct, Earnings, Order, Page, Product, ProductInput, TokenOut,
  User, Vendor, VendorOrderItem, VendorStatus, ItemStatus,
} from "@/types";

export const authService = {
  login: (email: string, password: string) => api<TokenOut>("/auth/login", { method: "POST", body: { email, password } }),
  register: (name: string, email: string, password: string) =>
    api<TokenOut>("/auth/register", { method: "POST", body: { name, email, password } }),
  registerVendor: (name: string, email: string, password: string, shop_name: string) =>
    api<TokenOut>("/auth/register-vendor", { method: "POST", body: { name, email, password, shop_name } }),
  me: () => api<User>("/auth/me"),
};

export const compareService = {
  search: (f: CompareFilters) => api<CompareProduct[]>("/compare", { params: { ...f } }),
  platforms: () => api<{ id: number; name: string; is_active: boolean }[]>("/compare/platforms"),
};

export const catalogService = {
  categories: () => api<Category[]>("/categories"),
  products: (params: Record<string, string | number | undefined>) => api<Page<Product>>("/products", { params }),
  product: (id: number | string) => api<Product>(`/products/${id}`),
};

export const orderService = {
  place: (items: { product_id: number; quantity: number }[], shipping_address: string, payment_method: string) =>
    api<Order>("/orders", { method: "POST", body: { items, shipping_address, payment_method } }),
  mine: () => api<Order[]>("/orders"),
};

export const vendorService = {
  products: () => api<Page<Product>>("/vendor/products", { params: { page_size: 100 } }),
  create: (data: ProductInput) => api<Product>("/vendor/products", { method: "POST", body: data }),
  update: (id: number, data: Partial<ProductInput>) => api<Product>(`/vendor/products/${id}`, { method: "PUT", body: data }),
  remove: (id: number) => api<void>(`/vendor/products/${id}`, { method: "DELETE" }),
  orders: () => api<VendorOrderItem[]>("/vendor/orders"),
  setStatus: (itemId: number, status: ItemStatus) =>
    api<VendorOrderItem>(`/vendor/orders/items/${itemId}/status`, { method: "PATCH", body: { status } }),
  earnings: () => api<Earnings>("/vendor/earnings"),
};

export const adminService = {
  vendors: (status?: VendorStatus) => api<Vendor[]>("/admin/vendors", { params: { status } }),
  setVendor: (id: number, action: "approve" | "reject") => api<Vendor>(`/admin/vendors/${id}/${action}`, { method: "POST" }),
  products: () => api<Page<Product>>("/admin/products", { params: { page_size: 100 } }),
  setProductActive: (id: number, is_active: boolean) =>
    api<Product>(`/admin/products/${id}/active`, { method: "PATCH", body: { is_active } }),
  removeProduct: (id: number) => api<void>(`/admin/products/${id}`, { method: "DELETE" }),
  createCategory: (name: string) => api<Category>("/admin/categories", { method: "POST", body: { name } }),
  updateCategory: (id: number, name: string) => api<Category>(`/admin/categories/${id}`, { method: "PUT", body: { name } }),
  removeCategory: (id: number) => api<void>(`/admin/categories/${id}`, { method: "DELETE" }),
  orders: () => api<Order[]>("/admin/orders"),
  settle: (vendor_id?: number) =>
    api<{ settled_items: number; total_payout: number }>("/admin/commissions/settle", { method: "POST", body: { vendor_id } }),
  refreshPrices: (query: string) => api<{ message: string }>("/admin/prices/refresh", { method: "POST", body: { query } }),
};
