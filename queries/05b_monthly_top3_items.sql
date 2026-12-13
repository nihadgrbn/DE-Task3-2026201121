WITH monthly_item_sales AS (
    SELECT
        d.year,
        d.month,
        i.item_id,
        i.title,
        i.category,
        SUM(f.quantity)               AS tickets_sold,
        ROUND(SUM(f.total_amount), 2) AS total_revenue
    FROM fact_ticket_sales f
    JOIN dim_date d ON d.date_key = f.date_key
    JOIN dim_item i ON i.item_sk  = f.item_sk
    GROUP BY d.year, d.month, i.item_id, i.title, i.category
)
SELECT
    year,
    month,
    DENSE_RANK() OVER (
        PARTITION BY year, month
        ORDER BY total_revenue DESC
    ) AS revenue_rank,
    title,
    category,
    tickets_sold,
    total_revenue
FROM monthly_item_sales
QUALIFY revenue_rank <= 3
ORDER BY year, month, revenue_rank, title;