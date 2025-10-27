-- Reference SQL: per-user precision@K using BigQuery syntax.
WITH ranked AS (
    SELECT
        jobseerk_id,
        job_id,
        base_date,
        label,
        score,
        ROW_NUMBER() OVER (PARTITION BY jobseerk_id ORDER BY score DESC) AS rank
    FROM {{ scoring_table }}
    WHERE base_date = @base_date
)
SELECT
    jobseerk_id,
    SUM(CASE WHEN rank <= 3 AND label = 1 THEN 1 ELSE 0 END) / 3.0 AS p3,
    SUM(CASE WHEN rank <= 5 AND label = 1 THEN 1 ELSE 0 END) / 5.0 AS p5,
    SUM(CASE WHEN rank <= 10 AND label = 1 THEN 1 ELSE 0 END) / 10.0 AS p10
FROM ranked
GROUP BY jobseerk_id;
