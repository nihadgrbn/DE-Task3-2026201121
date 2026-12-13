SELECT
    i.item_sk,
    i.item_id,
    i.title,
    i.category,
    i.price
FROM dim_item i
LEFT JOIN fact_ticket_sales f
  ON f.item_sk = i.item_sk
WHERE f.item_sk IS NULL
ORDER BY i.item_id;