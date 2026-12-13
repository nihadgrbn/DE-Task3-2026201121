WITH scd2_rev AS (
    SELECT
        p_hist.branch AS branch_name,
        ROUND(SUM(f.total_amount), 2) AS scd2_revenue
    FROM fact_ticket_sales f
    JOIN dim_person p_hist
      ON p_hist.person_sk = f.person_sk
    GROUP BY p_hist.branch
),
scd1_rev AS (
    SELECT
        p_curr.branch AS branch_name,
        ROUND(SUM(f.total_amount), 2) AS scd1_revenue
    FROM fact_ticket_sales f
    JOIN dim_person p_hist
      ON p_hist.person_sk = f.person_sk
    JOIN dim_person p_curr
      ON p_curr.person_id = p_hist.person_id
     AND p_curr.is_current = TRUE
    GROUP BY p_curr.branch
)
SELECT
    COALESCE(s2.branch_name, s1.branch_name) AS branch_name,
    s2.scd2_revenue,
    s1.scd1_revenue,
    ROUND(s2.scd2_revenue - s1.scd1_revenue, 2) AS revenue_diff
FROM scd2_rev s2
FULL OUTER JOIN scd1_rev s1
  ON s2.branch_name = s1.branch_name
ORDER BY branch_name;