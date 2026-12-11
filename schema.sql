-- Wiremit transfers service: database schema (PostgreSQL)
-- Money uses NUMERIC, never FLOAT, so that cents are exact.

CREATE TABLE customers (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name  VARCHAR(100) NOT NULL,
    email      VARCHAR(254) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE recipients (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT       NOT NULL REFERENCES customers (id),
    full_name   VARCHAR(100) NOT NULL,
    phone       VARCHAR(20)  NOT NULL,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT now(),
    -- Needed so that transfers can reference the (recipient, owner) pair
    UNIQUE (id, customer_id)
);

CREATE TABLE transfers (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id  BIGINT        NOT NULL REFERENCES customers (id),
    recipient_id BIGINT        NOT NULL,
    amount       NUMERIC(10, 2) NOT NULL CHECK (amount BETWEEN 10 AND 1000),
    fee          NUMERIC(10, 2) NOT NULL CHECK (fee >= 2),
    total        NUMERIC(10, 2) NOT NULL,
    status       VARCHAR(10)   NOT NULL DEFAULT 'PENDING'
                 CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')),
    created_at   TIMESTAMPTZ   NOT NULL DEFAULT now(),
    CHECK (total = amount + fee),
    -- The recipient must belong to the same customer who is sending
    FOREIGN KEY (recipient_id, customer_id) REFERENCES recipients (id, customer_id)
);

-- Speeds up "list a customer's transfers, newest first"
CREATE INDEX transfers_customer_created_idx ON transfers (customer_id, created_at DESC);

-- Speeds up "find old PENDING transfers" (only PENDING rows are indexed)
CREATE INDEX transfers_pending_created_idx ON transfers (created_at) WHERE status = 'PENDING';
