WITH monthly_sales AS (
    SELECT
        b.branch_name,
        d.year,
        d.month,
        d.month_name,
        COUNT(f.event_id)             AS event_count,
        SUM(f.quantity)               AS total_tickets,
        ROUND(SUM(f.total_amount), 2) AS total_revenue
    FROM fact_ticket_sales f
    JOIN dim_branch b ON b.branch_sk = f.branch_sk
    JOIN dim_date   d ON d.date_key  = f.date_key
    GROUP BY b.branch_name, d.year, d.month, d.month_name
)
SELECT
    branch_name,
    year,
    month,
    month_name,
    event_count,
    total_tickets,
    total_revenue
FROM monthly_sales
ORDER BY year, month, branch_name;