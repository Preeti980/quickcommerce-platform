export type Role = "customer" | "vendor" | "admin";
export type VendorStatus = "pending" | "approved" | "rejected";
export type ItemStatus = "pending" | "confirmed" | "shipped" | "delivered" | "cancelled";

export interface User {
  id: number;
  name: string;
  email: string;
  role: Role;
  vendor_id: number | null;
  vendor_status: VendorStatus | null;
}
export interface TokenOut { access_token: string; token_type: string; user: User }

export interface Page<T> { items: T[]; total: number; page: number; page_size: number }
export interface Category { id: number; name: string; parent_id: number | null }

export interface PlatformPrice {
  platform: string;
  price: number;
  mrp: number | null;
  discount_pct: number | null;
  in_stock: boolean;
  delivery_minutes: number | null;
  scraped_at: string;
  is_lowest: boolean;
}
export interface CompareProduct {
  id: number;
  name: string;
  brand: string | null;
  size: string | null;
  image_url: string | null;
  category: string | null;
  prices: PlatformPrice[];
  lowest_price: number | null;
  lowest_platform: string | null;
  last_updated: string | null;
}
export interface CompareFilters {
  q?: string;
  sort?: "price_asc" | "price_desc" | "discount_desc" | "name";
  platform?: string;
  in_stock?: boolean;
  min_price?: number;
  max_price?: number;
  live?: boolean;
}

export interface Product {
  id: number;
  name: string;
  brand: string | null;
  size: string | null;
  image_url: string | null;
  description: string | null;
  price: number | null;
  category_id: number | null;
  category_name: string | null;
  vendor_id: number | null;
  vendor_name: string | null;
  quantity: number;
  is_active: boolean;
}
export interface ProductInput {
  name: string;
  category_id?: number | null;
  brand?: string | null;
  size?: string | null;
  image_url?: string | null;
  description?: string | null;
  price: number;
  quantity: number;
}

export interface CartLine { product: Product; quantity: number }

export interface OrderItem {
  id: number; product_id: number; product_name: string; vendor_id: number; vendor_name: string;
  quantity: number; unit_price: number; line_total: number; vendor_status: ItemStatus;
}
export interface Order {
  id: number; status: ItemStatus; total: number; shipping_address: string; created_at: string;
  payment_method: string | null; payment_status: string | null; customer_name: string | null;
  items: OrderItem[];
}
export interface VendorOrderItem {
  id: number; order_id: number; product_name: string; quantity: number; unit_price: number;
  line_total: number; commission_amt: number; vendor_payout: number; vendor_status: ItemStatus;
  customer_name: string; shipping_address: string; created_at: string;
}
export interface Earnings {
  gross: number; commission: number; payout: number; settled_payout: number; unsettled_payout: number;
}
export interface Vendor {
  id: number; shop_name: string; status: VendorStatus; commission_rate: number;
  owner_name: string; owner_email: string; created_at: string;
}
