-- ─────────────────────────────────────────────
-- Database: service_agent
-- ─────────────────────────────────────────────
CREATE DATABASE IF NOT EXISTS service_agent
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE service_agent;

-- ─────────────────────────────────────────────
-- Table: customers
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS customers (
    customer_id     INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    email           VARCHAR(255)    NOT NULL,
    full_name       VARCHAR(255)    NOT NULL,
    phone           VARCHAR(30)         NULL,
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    loyalty_tier    ENUM('standard','silver','gold','platinum')
                                    NOT NULL DEFAULT 'standard',
    PRIMARY KEY (customer_id),
    UNIQUE KEY uq_customers_email (email)
) ENGINE=InnoDB;

-- ─────────────────────────────────────────────
-- Table: products
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS products (
    product_id      INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    sku             VARCHAR(64)     NOT NULL,
    name            VARCHAR(255)    NOT NULL,
    description     TEXT                NULL,
    unit_price      DECIMAL(10,2)   NOT NULL,
    stock_quantity  INT UNSIGNED    NOT NULL DEFAULT 0,
    category        VARCHAR(128)        NULL,
    PRIMARY KEY (product_id),
    UNIQUE KEY uq_products_sku (sku)
) ENGINE=InnoDB;

-- ─────────────────────────────────────────────
-- Table: orders
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS orders (
    order_id            INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    customer_id         INT UNSIGNED    NOT NULL,
    order_number        VARCHAR(32)     NOT NULL,
    status              ENUM(
                            'pending',
                            'confirmed',
                            'processing',
                            'shipped',
                            'delivered',
                            'cancelled',
                            'refund_requested',
                            'refunded'
                        )               NOT NULL DEFAULT 'pending',
    total_amount        DECIMAL(10,2)   NOT NULL,
    shipping_address    VARCHAR(512)        NULL,
    tracking_number     VARCHAR(128)        NULL,
    carrier             VARCHAR(64)         NULL,
    estimated_delivery  DATE                NULL,
    shipped_at          DATETIME            NULL,
    delivered_at        DATETIME            NULL,
    created_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP
                                            ON UPDATE CURRENT_TIMESTAMP,
    notes               TEXT                NULL,
    PRIMARY KEY (order_id),
    UNIQUE KEY uq_orders_order_number (order_number),
    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ─────────────────────────────────────────────
-- Table: order_items
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS order_items (
    item_id         INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    order_id        INT UNSIGNED    NOT NULL,
    product_id      INT UNSIGNED    NOT NULL,
    quantity        INT UNSIGNED    NOT NULL DEFAULT 1,
    unit_price      DECIMAL(10,2)   NOT NULL,
    line_total      DECIMAL(10,2)   NOT NULL,
    PRIMARY KEY (item_id),
    CONSTRAINT fk_items_order
        FOREIGN KEY (order_id) REFERENCES orders (order_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_items_product
        FOREIGN KEY (product_id) REFERENCES products (product_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ─────────────────────────────────────────────
-- Table: support_interactions
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS support_interactions (
    interaction_id  INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    customer_id     INT UNSIGNED    NOT NULL,
    order_id        INT UNSIGNED        NULL,
    channel         ENUM('email','chat','phone','web_form')
                                    NOT NULL DEFAULT 'email',
    issue_type      VARCHAR(128)        NULL,
    summary         TEXT                NULL,
    resolution      TEXT                NULL,
    resolved        TINYINT(1)      NOT NULL DEFAULT 0,
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (interaction_id),
    CONSTRAINT fk_interactions_customer
        FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_interactions_order
        FOREIGN KEY (order_id) REFERENCES orders (order_id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;
