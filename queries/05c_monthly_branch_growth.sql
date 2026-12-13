WITH monthly_branch AS (
    SELECT
        b.branch_name,
        d.year,
        d.month,
        ROUND(SUM(f.total_amount), 2) AS total_revenue
    FROM fact_ticket_sales f
    JOIN dim_branch b ON b.branch_sk = f.branch_sk
    JOIN dim_date   d ON d.date_key  = f.date_key
    GROUP BY b.branch_name, d.year, d.month
),
with_prev AS (
    SELECT
        branch_name,
        year,
        month,
        total_revenue,
        LAG(total_revenue) OVER (
            PARTITION BY branch_name
            ORDER BY year, month
        ) AS prev_month_revenue
    FROM monthly_branch
)
SELECT
    branch_name,
    year,
    month,
    total_revenue,
    prev_month_revenue,
    ROUND(
        100.0 * (total_revenue - prev_month_revenue) / NULLIF(prev_month_revenue, 0),
        2
    ) AS growth_pct
FROM with_prev
ORDER BY branch_name, year, month;