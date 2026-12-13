-- AUTO-GENERATED from backend/app/models. Do not edit by hand.
-- Apply with: psql $DATABASE_URL -f database/schema.sql

CREATE TABLE categories (
	id SERIAL NOT NULL, 
	name VARCHAR(100) NOT NULL, 
	parent_id INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (name), 
	FOREIGN KEY(parent_id) REFERENCES categories (id) ON DELETE SET NULL
);

CREATE TABLE platforms (
	id SERIAL NOT NULL, 
	name VARCHAR(60) NOT NULL, 
	base_url VARCHAR(255), 
	is_active BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (name)
);

CREATE TABLE users (
	id SERIAL NOT NULL, 
	name VARCHAR(120) NOT NULL, 
	email VARCHAR(255) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	role VARCHAR(20) NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);

CREATE UNIQUE INDEX ix_users_email ON users (email);

CREATE INDEX ix_users_role ON users (role);

CREATE TABLE orders (
	id SERIAL NOT NULL, 
	customer_id INTEGER NOT NULL, 
	total NUMERIC(10, 2) NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	shipping_address TEXT NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(customer_id) REFERENCES users (id)
);

CREATE INDEX ix_orders_customer_id ON orders (customer_id);

CREATE INDEX ix_orders_status ON orders (status);

CREATE TABLE vendors (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	shop_name VARCHAR(150) NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	commission_rate NUMERIC(5, 4) NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (user_id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE INDEX ix_vendors_status ON vendors (status);

CREATE TABLE payments (
	id SERIAL NOT NULL, 
	order_id INTEGER NOT NULL, 
	amount NUMERIC(10, 2) NOT NULL, 
	method VARCHAR(20) NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	txn_ref VARCHAR(64), 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (order_id), 
	FOREIGN KEY(order_id) REFERENCES orders (id) ON DELETE CASCADE
);

CREATE TABLE products (
	id SERIAL NOT NULL, 
	vendor_id INTEGER, 
	category_id INTEGER, 
	name VARCHAR(255) NOT NULL, 
	brand VARCHAR(100), 
	size VARCHAR(30), 
	match_key VARCHAR(255), 
	image_url VARCHAR(500), 
	description TEXT, 
	price NUMERIC(10, 2), 
	is_active BOOLEAN NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(vendor_id) REFERENCES vendors (id) ON DELETE CASCADE, 
	FOREIGN KEY(category_id) REFERENCES categories (id) ON DELETE SET NULL, 
	UNIQUE (match_key)
);

CREATE INDEX ix_products_category_id ON products (category_id);

CREATE INDEX ix_products_is_active ON products (is_active);

CREATE INDEX ix_products_name ON products (name);

CREATE INDEX ix_products_vendor_id ON products (vendor_id);

CREATE TABLE inventory (
	id SERIAL NOT NULL, 
	product_id INTEGER NOT NULL, 
	quantity INTEGER NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (product_id), 
	FOREIGN KEY(product_id) REFERENCES products (id) ON DELETE CASCADE
);

CREATE TABLE order_items (
	id SERIAL NOT NULL, 
	order_id INTEGER NOT NULL, 
	product_id INTEGER NOT NULL, 
	vendor_id INTEGER NOT NULL, 
	product_name VARCHAR(255) NOT NULL, 
	quantity INTEGER NOT NULL, 
	unit_price NUMERIC(10, 2) NOT NULL, 
	vendor_status VARCHAR(20) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(order_id) REFERENCES orders (id) ON DELETE CASCADE, 
	FOREIGN KEY(product_id) REFERENCES products (id), 
	FOREIGN KEY(vendor_id) REFERENCES vendors (id)
);

CREATE INDEX ix_order_items_order_id ON order_items (order_id);

CREATE INDEX ix_order_items_vendor_id ON order_items (vendor_id);

CREATE INDEX ix_order_items_vendor_status ON order_items (vendor_status);

CREATE TABLE product_prices (
	id SERIAL NOT NULL, 
	product_id INTEGER NOT NULL, 
	platform_id INTEGER NOT NULL, 
	price NUMERIC(10, 2) NOT NULL, 
	mrp NUMERIC(10, 2), 
	discount_pct NUMERIC(10, 2), 
	in_stock BOOLEAN NOT NULL, 
	delivery_minutes INTEGER, 
	scraped_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(product_id) REFERENCES products (id) ON DELETE CASCADE, 
	FOREIGN KEY(platform_id) REFERENCES platforms (id) ON DELETE CASCADE
);

CREATE INDEX ix_price_lookup ON product_prices (product_id, platform_id, scraped_at);

CREATE TABLE commissions (
	id SERIAL NOT NULL, 
	order_item_id INTEGER NOT NULL, 
	vendor_id INTEGER NOT NULL, 
	gross NUMERIC(10, 2) NOT NULL, 
	rate NUMERIC(5, 4) NOT NULL, 
	commission_amt NUMERIC(10, 2) NOT NULL, 
	vendor_payout NUMERIC(10, 2) NOT NULL, 
	settled BOOLEAN NOT NULL, 
	settled_at TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (id), 
	UNIQUE (order_item_id), 
	FOREIGN KEY(order_item_id) REFERENCES order_items (id) ON DELETE CASCADE, 
	FOREIGN KEY(vendor_id) REFERENCES vendors (id)
);

CREATE INDEX ix_commissions_settled ON commissions (settled);

CREATE INDEX ix_commissions_vendor_id ON commissions (vendor_id);
