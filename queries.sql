-- 1) Total transaction volume and deposit growth by branch, ranked
SELECT
    b.branch_id,
    b.branch_name,
    b.city,
    b.region,
    SUM(mp.transaction_volume) AS total_transaction_volume,
    AVG(mp.deposit_growth_pct) AS avg_deposit_growth_pct
FROM
    monthly_performance AS mp
    JOIN branches AS b ON b.branch_id = mp.branch_id
GROUP BY
    b.branch_id,
    b.branch_name,
    b.city,
    b.region
ORDER BY total_transaction_volume DESC;

-- 2) Occupancy cost per branch as a percentage of transaction volume
SELECT
    b.branch_id,
    b.branch_name,
    ROUND(
        SUM(mp.occupancy_cost) / NULLIF(SUM(mp.transaction_volume), 0) * 100,
        2
    ) AS occupancy_cost_pct_of_volume
FROM
    monthly_performance AS mp
    JOIN branches AS b ON b.branch_id = mp.branch_id
GROUP BY
    b.branch_id,
    b.branch_name
ORDER BY occupancy_cost_pct_of_volume DESC;

-- 3) Month-over-month deposit growth trend by region
WITH
    region_monthly AS (
        SELECT mp.month, b.region, AVG(mp.deposit_growth_pct) AS avg_growth_pct
        FROM
            monthly_performance AS mp
            JOIN branches AS b ON b.branch_id = mp.branch_id
        GROUP BY
            mp.month,
            b.region
    )
SELECT
    month,
    region,
    avg_growth_pct,
    LAG(avg_growth_pct) OVER (
        PARTITION BY
            region
        ORDER BY month
    ) AS previous_month_growth,
    avg_growth_pct - LAG(avg_growth_pct) OVER (
        PARTITION BY
            region
        ORDER BY month
    ) AS month_over_month_change
FROM region_monthly
ORDER BY region, month;

-- 4) Branches with declining performance (negative growth for 2+ consecutive months)
WITH
    growth_flags AS (
        SELECT
            mp.branch_id,
            b.branch_name,
            b.region,
            mp.month,
            mp.deposit_growth_pct,
            CASE
                WHEN mp.deposit_growth_pct < 0
                AND LAG(mp.deposit_growth_pct) OVER (
                    PARTITION BY
                        mp.branch_id
                    ORDER BY mp.month
                ) < 0 THEN 1
                ELSE 0
            END AS consecutive_negative_flag
        FROM
            monthly_performance AS mp
            JOIN branches AS b ON b.branch_id = mp.branch_id
    )
SELECT
    branch_id,
    branch_name,
    region,
    month,
    deposit_growth_pct
FROM growth_flags
WHERE
    consecutive_negative_flag = 1
ORDER BY branch_id, month;

-- 5) Top 5 and bottom 5 branches by a combined performance score
WITH
    branch_scores AS (
        SELECT b.branch_id, b.branch_name, b.city, b.region, (
                SUM(mp.transaction_volume) / 1000000 + SUM(mp.total_deposits) / 1000000 + AVG(
                    mp.customer_satisfaction_score
                ) * 100 - AVG(mp.occupancy_cost) / 100000
            ) AS combined_score
        FROM
            monthly_performance AS mp
            JOIN branches AS b ON b.branch_id = mp.branch_id
        GROUP BY
            b.branch_id,
            b.branch_name,
            b.city,
            b.region
    )
SELECT
    'Top 5' AS bucket,
    branch_id,
    branch_name,
    city,
    region,
    combined_score
FROM branch_scores
ORDER BY combined_score DESC
LIMIT 5;

SELECT
    'Bottom 5' AS bucket,
    branch_id,
    branch_name,
    city,
    region,
    combined_score
FROM (
        SELECT
            branch_id, branch_name, city, region, combined_score
        FROM (
                SELECT b.branch_id, b.branch_name, b.city, b.region, (
                        SUM(mp.transaction_volume) / 1000000 + SUM(mp.total_deposits) / 1000000 + AVG(
                            mp.customer_satisfaction_score
                        ) * 100 - AVG(mp.occupancy_cost) / 100000
                    ) AS combined_score
                FROM
                    monthly_performance AS mp
                    JOIN branches AS b ON b.branch_id = mp.branch_id
                GROUP BY
                    b.branch_id, b.branch_name, b.city, b.region
            ) AS branch_scores
        ORDER BY combined_score ASC
        LIMIT 5
    ) AS bottom_rows;