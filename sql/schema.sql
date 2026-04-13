-- IndexOps Workbench - Reference Schema DDL
-- This file is for reference only. Alembic handles actual migrations.

CREATE TABLE constituents (
    id SERIAL PRIMARY KEY,
    ticker VARCHAR(10) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    weight DECIMAL(10,6) NOT NULL,
    shares DECIMAL(15,2) NOT NULL,
    currency VARCHAR(3) NOT NULL DEFAULT 'USD',
    active BOOLEAN NOT NULL DEFAULT true,
    added_date DATE NOT NULL,
    removed_date DATE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE prices (
    id SERIAL PRIMARY KEY,
    ticker VARCHAR(10) NOT NULL,
    date DATE NOT NULL,
    open DECIMAL(12,4),
    high DECIMAL(12,4),
    low DECIMAL(12,4),
    close DECIMAL(12,4) NOT NULL,
    volume BIGINT,
    source VARCHAR(50) NOT NULL DEFAULT 'csv',
    ingested_at TIMESTAMPTZ DEFAULT NOW(),
    is_stale BOOLEAN NOT NULL DEFAULT false
);

CREATE INDEX idx_prices_ticker_date ON prices(ticker, date);

CREATE TABLE index_levels (
    id SERIAL PRIMARY KEY,
    index_name VARCHAR(50) NOT NULL,
    date DATE NOT NULL,
    level_pr DECIMAL(15,6) NOT NULL,
    level_ntr DECIMAL(15,6) NOT NULL,
    daily_return_pr DECIMAL(10,6),
    daily_return_ntr DECIMAL(10,6),
    divisor DECIMAL(18,8) NOT NULL DEFAULT 1.0,
    status VARCHAR(20) NOT NULL DEFAULT 'CANDIDATE',
    calculated_at TIMESTAMPTZ DEFAULT NOW(),
    published_at TIMESTAMPTZ
);

CREATE TABLE validation_results (
    id SERIAL PRIMARY KEY,
    index_level_id INTEGER NOT NULL,
    rule_name VARCHAR(50) NOT NULL,
    status VARCHAR(10) NOT NULL,
    message TEXT NOT NULL,
    affected_ticker VARCHAR(10),
    checked_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE incidents (
    id SERIAL PRIMARY KEY,
    severity VARCHAR(5) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'OPEN',
    title VARCHAR(200) NOT NULL,
    description TEXT,
    start_time TIMESTAMPTZ DEFAULT NOW(),
    end_time TIMESTAMPTZ,
    impact TEXT,
    suspected_cause TEXT,
    mitigation TEXT,
    resolution TEXT,
    rca_notes TEXT,
    created_by VARCHAR(50) NOT NULL DEFAULT 'system',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE audit_log (
    id SERIAL PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL,
    entity_id INTEGER NOT NULL,
    action VARCHAR(20) NOT NULL,
    field_changed VARCHAR(50),
    old_value TEXT,
    new_value TEXT,
    changed_by VARCHAR(50) NOT NULL DEFAULT 'system',
    changed_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE fx_rates (
    id SERIAL PRIMARY KEY,
    from_currency VARCHAR(3) NOT NULL,
    to_currency VARCHAR(3) NOT NULL,
    date DATE NOT NULL,
    rate DECIMAL(12,6) NOT NULL,
    source VARCHAR(50) NOT NULL DEFAULT 'csv',
    ingested_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE dividends (
    id SERIAL PRIMARY KEY,
    ticker VARCHAR(10) NOT NULL,
    ex_date DATE NOT NULL,
    amount DECIMAL(10,4) NOT NULL,
    currency VARCHAR(3) NOT NULL DEFAULT 'USD',
    tax_rate DECIMAL(5,4) NOT NULL DEFAULT 0.0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE rebalances (
    id SERIAL PRIMARY KEY,
    effective_date DATE NOT NULL,
    description TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    config_file VARCHAR(200),
    applied_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE job_runs (
    id SERIAL PRIMARY KEY,
    job_name VARCHAR(50) NOT NULL,
    started_at TIMESTAMPTZ DEFAULT NOW(),
    ended_at TIMESTAMPTZ,
    status VARCHAR(20) NOT NULL DEFAULT 'RUNNING',
    error_message TEXT,
    records_processed INTEGER
);

CREATE TABLE publish_decisions (
    id SERIAL PRIMARY KEY,
    index_level_id INTEGER NOT NULL,
    decision VARCHAR(20) NOT NULL,
    reason TEXT,
    decided_by VARCHAR(50) NOT NULL DEFAULT 'system',
    decided_at TIMESTAMPTZ DEFAULT NOW()
);
