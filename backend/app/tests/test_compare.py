from app.scrapers.html_parser import parse_product_cards
from app.scrapers.matcher import extract_size, make_match_key, normalize_name


def test_sample_data_from_brief(client):
    r = client.get("/api/v1/compare", params={"q": "amul milk"})
    assert r.status_code == 200
    product = r.json()[0]
    by_platform = {p["platform"]: p["price"] for p in product["prices"]}
    assert by_platform["Blinkit"] == 34 and by_platform["Zepto"] == 32
    assert product["lowest_platform"] == "Zepto"
    assert sum(p["is_lowest"] for p in product["prices"]) == 1


def test_fortune_oil_blinkit_is_cheaper(client):
    p = client.get("/api/v1/compare", params={"q": "fortune oil"}).json()[0]
    assert p["lowest_platform"] == "Blinkit"  # 145 vs 149 (BigBasket 147 is out of stock)


def test_lowest_ignores_out_of_stock(client):
    p = client.get("/api/v1/compare", params={"q": "amul butter"}).json()[0]
    assert p["lowest_platform"] == "BigBasket"  # Zepto 58 is out of stock


def test_filter_and_sort(client):
    r = client.get("/api/v1/compare", params={"platform": "zepto", "sort": "price_desc"}).json()
    prices = [p["lowest_price"] for p in r if p["lowest_price"] is not None]  # out-of-stock-only rows sort last
    assert prices == sorted(prices, reverse=True)
    assert r[-1]["lowest_price"] is None  # Amul Butter is out of stock on Zepto
    assert all(len(p["prices"]) == 1 and p["prices"][0]["platform"] == "Zepto" for p in r)
    cheap = client.get("/api/v1/compare", params={"max_price": 20}).json()
    assert {p["name"] for p in cheap} == {"Maggi 70g"}


def test_timestamp_present_and_utc(client):
    p = client.get("/api/v1/compare", params={"q": "maggi"}).json()[0]
    assert p["last_updated"].endswith("Z") or "+00:00" in p["last_updated"]


def test_admin_refresh_appends_history_not_duplicates_products(client, admin):
    before = len(client.get("/api/v1/compare").json())
    assert client.post("/api/v1/admin/prices/refresh", json={"query": "milk"}, headers=admin).status_code == 200
    assert len(client.get("/api/v1/compare").json()) == before


def test_refresh_requires_admin(client, customer):
    assert client.post("/api/v1/admin/prices/refresh", json={"query": "milk"}).status_code == 401
    assert client.post("/api/v1/admin/prices/refresh", json={"query": "milk"}, headers=customer).status_code == 403


def test_matcher_normalisation():
    assert extract_size("Amul Milk 500 ml") == "500ml"
    assert extract_size("Atta 1000 g") == "1kg"
    assert extract_size("Fortune Oil 1 Ltr") == "1l"
    assert make_match_key("AMUL Milk (500ml)", "500ml") == make_match_key("Amul Milk 500 ml", "500ml")
    assert normalize_name("Tata Salt 1kg") == "tata salt"


def test_html_parser():
    html = """<div class='product-card'><span class='product-name'>Tata Salt 1kg</span>
    <span class='product-price'>₹28</span><span class='product-mrp'>₹30</span><img src='a.png'></div>
    <div class='product-card'><span class='product-name'>Broken</span></div>"""
    items = parse_product_cards(html, "Demo")
    assert len(items) == 1 and float(items[0].price) == 28 and items[0].in_stock


def test_price_tie_prefers_faster_delivery(client):
    p = client.get("/api/v1/compare", params={"q": "maggi"}).json()[0]
    assert p["lowest_price"] == 14 and p["lowest_platform"] == "Blinkit"  # ties BigBasket, but 10 min vs 45
