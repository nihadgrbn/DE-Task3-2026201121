WITH version_counts AS (
    SELECT
        person_id,
        COUNT(*) AS version_count
    FROM dim_person
    GROUP BY person_id
),
top_person AS (
    SELECT person_id
    FROM version_counts
    ORDER BY version_count DESC, person_id ASC
    LIMIT 1
)
SELECT
    p.person_sk,
    p.person_id,
    p.name,
    p.branch,
    p.plan,
    p.valid_from,
    p.valid_to,
    p.is_current
FROM dim_person p
JOIN top_person t ON p.person_id = t.person_id
ORDER BY p.valid_from ASC;