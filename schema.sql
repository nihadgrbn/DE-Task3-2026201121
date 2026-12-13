

CREATE SEQUENCE IF NOT EXISTS seq_person_sk START 1;
CREATE SEQUENCE IF NOT EXISTS seq_item_sk START 1;
CREATE SEQUENCE IF NOT EXISTS seq_branch_sk START 1;

CREATE TABLE IF NOT EXISTS dim_date (
    date_key     INTEGER PRIMARY KEY,           
    full_date    DATE NOT NULL UNIQUE,
    year         INTEGER NOT NULL,
    quarter      INTEGER NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month        INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name   VARCHAR(20) NOT NULL,
    day          INTEGER NOT NULL CHECK (day BETWEEN 1 AND 31),
    day_of_week  INTEGER NOT NULL CHECK (day_of_week BETWEEN 0 AND 6),
    is_weekend   BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_person (
    person_sk    INTEGER PRIMARY KEY DEFAULT nextval('seq_person_sk'),
    person_id    INTEGER NOT NULL,
    name         VARCHAR(100) NOT NULL,
    branch       VARCHAR(50) NOT NULL,
    plan         VARCHAR(20) NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from   DATE NOT NULL,
    valid_to     DATE NOT NULL,
    is_current   BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS dim_item (
    item_sk      INTEGER PRIMARY KEY DEFAULT nextval('seq_item_sk'),
    item_id      INTEGER NOT NULL UNIQUE,
    title        VARCHAR(100) NOT NULL,
    category     VARCHAR(10) NOT NULL CHECK (category IN ('A', 'B', 'C', 'D')),
    price        DECIMAL(10, 2) NOT NULL CHECK (price > 0)
);

CREATE TABLE IF NOT EXISTS dim_branch (
    branch_sk    INTEGER PRIMARY KEY DEFAULT nextval('seq_branch_sk'),
    branch_name  VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS fact_ticket_sales (
    event_id     INTEGER PRIMARY KEY,
    date_key     INTEGER NOT NULL REFERENCES dim_date(date_key),
    person_sk    INTEGER NOT NULL REFERENCES dim_person(person_sk),
    item_sk      INTEGER NOT NULL REFERENCES dim_item(item_sk),
    branch_sk    INTEGER NOT NULL REFERENCES dim_branch(branch_sk),
    quantity     INTEGER NOT NULL CHECK (quantity > 0),
    unit_price   DECIMAL(10, 2) NOT NULL CHECK (unit_price > 0),
    total_amount DECIMAL(10, 2) NOT NULL CHECK (total_amount > 0)
);