EXPLAIN ANALYZE
WITH monthly_sales AS (
    SELECT
        b.branch_name,
        d.year,
        d.month,
        COUNT(f.event_id)             AS event_count,
        ROUND(SUM(f.total_amount), 2) AS total_revenue
    FROM fact_ticket_sales f
    JOIN dim_branch b ON b.branch_sk = f.branch_sk
    JOIN dim_date   d ON d.date_key  = f.date_key
    GROUP BY b.branch_name, d.year, d.month
)
SELECT * FROM monthly_sales ORDER BY year, month, branch_name;

CREATE INDEX IF NOT EXISTS idx_fact_date_branch ON fact_ticket_sales(date_key, branch_sk);
CREATE INDEX IF NOT EXISTS idx_fact_person      ON fact_ticket_sales(person_sk);

EXPLAIN ANALYZE
WITH monthly_sales AS (
    SELECT
        b.branch_name,
        d.year,
        d.month,
        COUNT(f.event_id)             AS event_count,
        ROUND(SUM(f.total_amount), 2) AS total_revenue
    FROM fact_ticket_sales f
    JOIN dim_branch b ON b.branch_sk = f.branch_sk
    JOIN dim_date   d ON d.date_key  = f.date_key
    GROUP BY b.branch_name, d.year, d.month
)
SELECT * FROM monthly_sales ORDER BY year, month, branch_name;