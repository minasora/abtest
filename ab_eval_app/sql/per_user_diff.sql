-- Reference SQL: diff precision across base dates A vs B.
WITH per_user AS (
    SELECT
        base_date,
        jobseerk_id,
        SUM(CASE WHEN rank <= 10 AND label = 1 THEN 1 ELSE 0 END) / 10.0 AS p10
    FROM (
        SELECT
            base_date,
            jobseerk_id,
            label,
            ROW_NUMBER() OVER (PARTITION BY base_date, jobseerk_id ORDER BY score DESC) AS rank
        FROM {{ scoring_table }}
        WHERE base_date IN (@baseline_date, @challenger_date)
    )
    GROUP BY base_date, jobseerk_id
)
SELECT
    a.jobseerk_id,
    a.p10 AS p10_A,
    b.p10 AS p10_B,
    (b.p10 - a.p10) AS dp10
FROM per_user a
FULL OUTER JOIN per_user b
    USING(jobseerk_id)
WHERE a.base_date = @baseline_date
  AND b.base_date = @challenger_date;
