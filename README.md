# QuickCommerce Platform

Price-comparison (Blinkit / Zepto / others) + multi-vendor marketplace.
Three separate layers: **frontend** (Next.js) · **backend** (FastAPI) · **database** (PostgreSQL).

## Architecture

```
router (api/v1)  ->  service (business rules)  ->  repository (SQL only)  ->  models
        \                    |
         schemas (Pydantic validation)        scrapers/ (adapters -> matcher -> price snapshots)
```

- Routers never touch the DB; services never know about HTTP (they raise `AppError`s, translated once in `main.py`).
- Roles (`customer`, `vendor`, `admin`) are enforced with `Depends(require_role(...))`; vendors must also be `approved` to manage products.

## Quick start

### Option A - Docker (Postgres + API)
```bash
cp backend/.env.example backend/.env
docker compose up --build
docker compose exec backend python -m app.db.seed
```
App: http://localhost:3000 · API docs: http://localhost:8000/docs

### Option B - local, no Docker
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # set DATABASE_URL (Postgres/Supabase) or use the sqlite default
python -m app.db.seed
uvicorn app.main:app --reload
pytest                        # 21 tests
```
Then the frontend (second terminal):
```bash
cd frontend
cp .env.example .env.local    # NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
npm install
npm run dev                   # http://localhost:3000
```

Demo logins (after seeding): `admin@example.com / Admin@12345`, `customer@example.com / Customer@123`,
`vendor1@example.com` and `vendor2@example.com / Vendor@123` (approved), `pending@example.com` (awaiting approval).

## Frontend structure (Next.js App Router, TypeScript, Tailwind)
```
src/app            pages: / (price comparison), /shop, /shop/[id], /cart, /checkout, /orders,
                   /login, /register, /vendor/*, /admin/*
src/components/ui  Button, StatusBadge, Modal, ConfirmModal, DataTable<T>, Pagination, Stat, States, Controls
src/components/forms  DynamicForm (config-driven), ProductFormModal (add + edit)
src/components/product  CompareCard, PriceTile (the "lowest" hang-tag), ProductCard, ProductImage
src/components/layout   Navbar, AuthGuard (role-based), DashboardShell (vendor + admin)
src/context        Auth, Cart (localStorage), Toast
src/hooks          useAsync (stale-response safe), useDebounce
src/services       one typed function per API endpoint        src/lib/api.ts  single fetch wrapper
```
Reuse: `DataTable` powers every admin/vendor list, `DynamicForm` powers login, register, checkout, product, category and
price-refresh forms, and one `StatusBadge` colours every status. The JWT is kept in `localStorage` for simplicity; for production
prefer an httpOnly cookie set by the backend.

## Database (11 entities)
`users, vendors, categories, products, inventory, platforms, product_prices, orders, order_items, payments, commissions`

- `products.vendor_id IS NULL` = reference product for comparison; `NOT NULL` = vendor listing.
- `product_prices` is **append-only** (price history); the newest row per product+platform is the live price.
- `order_items.vendor_id` splits one checkout across vendors; each item has its own status.
- `schema.sql` is generated from the models: `cd backend && python -m scripts.generate_schema`.

## Price comparison
`GET /api/v1/compare?q=amul milk&sort=price_asc&platform=zepto&in_stock=true&min_price=10&max_price=100`

Each product returns every platform's price, MRP, discount %, stock, delivery minutes, `scraped_at`, and `is_lowest`
(the lowest **in-stock** price). If nothing matches locally, the pipeline queries the platforms and re-reads.

### Data collection approach
1. **Adapter per platform** (`scrapers/base.py`): every source returns `RawProduct`. Add a platform = one file + one line in `registry.py`.
2. `SCRAPER_MODE=mock` uses the brief's sample data; `live` uses `JsonApiScraper` (`scrapers/http_json.py`) against a **permitted** source
   (official/partner API or licensed feed) configured via `.env`: timeouts, retries with exponential backoff, `Retry-After` on 429,
   pagination, polite delays, defensive JSON parsing.
3. `scrapers/html_parser.py`: BeautifulSoup parser driven by CSS-selector config for permitted server-rendered pages; for JS-rendered pages
   where automation is permitted, fetch rendered HTML with Playwright and pass it to the same parser.
4. `scrapers/matcher.py`: normalise name + extract size (`500 ml` = `500ml`, `1000 g` = `1kg`), exact `match_key` lookup, then fuzzy match (RapidFuzz,
   same size only) so the same product on different platforms becomes one `products` row.
5. `scrapers/scheduler.py` (APScheduler) refreshes `TRACKED_QUERIES` every `SCRAPE_INTERVAL_MINUTES`.

This project does **not** bypass bot protection (Cloudflare/CAPTCHA). Blinkit and Zepto prohibit automated access in their terms;
production use needs an official/partner feed or a licensed data provider. Mock rows other than the brief's Blinkit/Zepto sample
(BigBasket column, extra products, MRP, delivery times) are illustrative.

## Marketplace flow
Register -> (vendor) admin approves -> vendor adds products + stock -> customer checks out ->
order split per vendor -> commission per item (`vendor.commission_rate`, default 10%) -> vendor updates item status
(`pending -> confirmed -> shipped -> delivered`, or `cancelled`, which restocks) -> admin runs `POST /admin/commissions/settle`
(only **delivered** items are paid out). Order status = slowest active item.

## Key endpoints
| Area | Endpoints |
|---|---|
| Auth | `POST /auth/register`, `/auth/register-vendor`, `/auth/login`, `GET /auth/me` |
| Compare | `GET /compare`, `GET /compare/platforms` |
| Storefront | `GET /categories`, `GET /products`, `GET /products/{id}` |
| Customer | `POST /orders`, `GET /orders`, `GET /orders/{id}` (cart is kept client-side, sent at checkout) |
| Vendor | `GET/POST /vendor/products`, `PUT/DELETE /vendor/products/{id}`, `GET /vendor/orders`, `PATCH /vendor/orders/items/{id}/status`, `GET /vendor/earnings` |
| Admin | `GET /admin/vendors`, `POST /admin/vendors/{id}/approve\|reject`, categories CRUD, `GET/PUT/PATCH/DELETE /admin/products`, `GET /admin/orders`, `POST /admin/commissions/settle`, `POST /admin/prices/refresh` |

## Git workflow
Small commits per feature, e.g. `feat: add compare endpoint`, `feat: vendor-wise order split`, `test: settlement flow`.
Never commit `.env`; copy `.env.example`.
