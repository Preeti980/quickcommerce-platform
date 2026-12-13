
def _ids(client, q):
    return client.get("/api/v1/products", params={"q": q}).json()["items"][0]["id"]


def test_public_listing_hides_unapproved_and_inactive(client):
    data = client.get("/api/v1/products").json()
    assert data["total"] == 8
    assert client.get("/api/v1/categories").json()


def test_search_filter_sort(client):
    cats = {c["name"]: c["id"] for c in client.get("/api/v1/categories").json()}
    r = client.get("/api/v1/products", params={"category_id": cats["Beverages"], "sort": "price_asc"}).json()
    assert [p["name"] for p in r["items"]] == ["Masala Chai Blend 250g", "Filter Coffee Powder 500g"]


def test_vendor_registration_needs_approval(client, admin):
    r = client.post("/api/v1/auth/register-vendor", json={
        "name": "Raj", "email": "raj@shop.com", "password": "Password1", "shop_name": "Raj Stores"})
    assert r.status_code == 201 and r.json()["user"]["vendor_status"] == "pending"
    headers = {"Authorization": f"Bearer {r.json()['access_token']}"}
    body = {"name": "Test Item", "price": 10, "quantity": 5}
    assert client.post("/api/v1/vendor/products", json=body, headers=headers).status_code == 403

    vid = r.json()["user"]["vendor_id"]
    assert client.post(f"/api/v1/admin/vendors/{vid}/approve", headers=admin).json()["status"] == "approved"
    assert client.post("/api/v1/vendor/products", json=body, headers=headers).status_code == 201


def test_vendor_product_crud_and_ownership(client, vendor1, vendor2):
    body = {"name": "Test Jaggery 1kg", "price": 80, "quantity": 12}
    created = client.post("/api/v1/vendor/products", json=body, headers=vendor1).json()
    pid = created["id"]
    upd = client.put(f"/api/v1/vendor/products/{pid}", json={"price": 90, "quantity": 7}, headers=vendor1).json()
    assert upd["price"] == 90 and upd["quantity"] == 7
    assert client.put(f"/api/v1/vendor/products/{pid}", json={"price": 1}, headers=vendor2).status_code == 403
    assert client.delete(f"/api/v1/vendor/products/{pid}", headers=vendor1).status_code == 204
    assert client.get(f"/api/v1/products/{pid}").status_code == 404


def test_validation_errors(client, vendor1):
    assert client.post("/api/v1/vendor/products", json={"name": "x", "price": -5, "quantity": 1}, headers=vendor1).status_code == 422
    assert client.post("/api/v1/auth/register", json={"name": "A", "email": "bad", "password": "short"}).status_code == 422


def test_checkout_splits_by_vendor_and_calculates_commission(client, customer, vendor1, vendor2, admin):
    rice, tea = _ids(client, "basmati"), _ids(client, "chai")
    r = client.post("/api/v1/orders", headers=customer, json={
        "items": [{"product_id": rice, "quantity": 2}, {"product_id": tea, "quantity": 1}],
        "shipping_address": "12 MG Road, Lucknow", "payment_method": "upi"})
    assert r.status_code == 201, r.text
    order = r.json()
    assert order["total"] == 2 * 640 + 180 and order["payment_status"] == "paid"
    assert {i["vendor_name"] for i in order["items"]} == {"Green Valley Grocers", "Daily Needs Mart"}

    v1 = client.get("/api/v1/vendor/orders", headers=vendor1).json()
    assert len(v1) == 1 and v1[0]["line_total"] == 1280
    assert v1[0]["commission_amt"] == 128 and v1[0]["vendor_payout"] == 1152  # 10% commission
    assert len(client.get("/api/v1/vendor/orders", headers=vendor2).json()) == 1

    # stock was decremented
    assert client.get(f"/api/v1/products/{rice}").json()["quantity"] == 38

    # vendor1 cannot touch vendor2's item
    item2 = client.get("/api/v1/vendor/orders", headers=vendor2).json()[0]["id"]
    assert client.patch(f"/api/v1/vendor/orders/items/{item2}/status", json={"status": "confirmed"}, headers=vendor1).status_code == 403

    # lifecycle for vendor1's item; invalid jump is rejected
    item1 = v1[0]["id"]
    url = f"/api/v1/vendor/orders/items/{item1}/status"
    assert client.patch(url, json={"status": "delivered"}, headers=vendor1).status_code == 422
    for s in ("confirmed", "shipped", "delivered"):
        assert client.patch(url, json={"status": s}, headers=vendor1).status_code == 200

    # order status follows the slowest vendor
    mine = client.get(f"/api/v1/orders/{order['id']}", headers=customer).json()
    assert mine["status"] == "pending"

    # settlement only pays delivered items
    settled = client.post("/api/v1/admin/commissions/settle", json={}, headers=admin).json()
    assert settled == {"settled_items": 1, "total_payout": 1152.0}
    e = client.get("/api/v1/vendor/earnings", headers=vendor1).json()
    assert e["settled_payout"] == 1152 and e["unsettled_payout"] == 0
    assert client.post("/api/v1/admin/commissions/settle", json={}, headers=admin).json()["settled_items"] == 0


def test_cancel_restocks_and_removes_commission(client, customer, vendor1):
    rice = _ids(client, "basmati")
    client.post("/api/v1/orders", headers=customer, json={
        "items": [{"product_id": rice, "quantity": 3}], "shipping_address": "12 MG Road, Lucknow"})
    item = client.get("/api/v1/vendor/orders", headers=vendor1).json()[0]["id"]
    assert client.get(f"/api/v1/products/{rice}").json()["quantity"] == 37
    client.patch(f"/api/v1/vendor/orders/items/{item}/status", json={"status": "cancelled"}, headers=vendor1)
    assert client.get(f"/api/v1/products/{rice}").json()["quantity"] == 40
    assert client.get("/api/v1/vendor/earnings", headers=vendor1).json()["gross"] == 0


def test_cannot_oversell(client, customer):
    rice = _ids(client, "basmati")
    r = client.post("/api/v1/orders", headers=customer, json={
        "items": [{"product_id": rice, "quantity": 41}], "shipping_address": "12 MG Road, Lucknow"})
    assert r.status_code == 409


def test_role_guards_and_order_privacy(client, customer, vendor1, admin):
    assert client.get("/api/v1/admin/vendors").status_code == 401
    assert client.get("/api/v1/admin/vendors", headers=customer).status_code == 403
    assert client.get("/api/v1/vendor/orders", headers=customer).status_code == 403
    assert client.post("/api/v1/orders", headers=vendor1, json={"items": [{"product_id": 1, "quantity": 1}], "shipping_address": "somewhere far"}).status_code == 403
    assert len(client.get("/api/v1/admin/vendors", headers=admin).json()) == 3

    other = client.post("/api/v1/auth/register", json={"name": "Other", "email": "o@x.com", "password": "Password1"}).json()
    oh = {"Authorization": f"Bearer {other['access_token']}"}
    rice = _ids(client, "basmati")
    oid = client.post("/api/v1/orders", headers=customer, json={"items": [{"product_id": rice, "quantity": 1}], "shipping_address": "12 MG Road, Lucknow"}).json()["id"]
    assert client.get(f"/api/v1/orders/{oid}", headers=oh).status_code == 404
    assert client.get("/api/v1/orders", headers=oh).json() == []


def test_admin_category_and_product_management(client, admin):
    c = client.post("/api/v1/admin/categories", json={"name": "Frozen"}, headers=admin)
    assert c.status_code == 201
    assert client.post("/api/v1/admin/categories", json={"name": "frozen"}, headers=admin).status_code == 409
    pid = client.get("/api/v1/products").json()["items"][0]["id"]
    assert client.patch(f"/api/v1/admin/products/{pid}/active", json={"is_active": False}, headers=admin).status_code == 200
    assert client.get(f"/api/v1/products/{pid}").status_code == 404
    assert client.get("/api/v1/admin/products", headers=admin).json()["total"] == 8
    assert client.get("/api/v1/admin/orders", headers=admin).status_code == 200


def test_login_errors(client):
    r = client.post("/api/v1/auth/login", json={"email": "admin@example.com", "password": "wrongpass"})
    assert r.status_code == 401
