-- Market-level P&C KPIs: Loss Ratio, Claims Frequency, Reserve Ratio.
WITH pol AS (
    SELECT market,
           COUNT(DISTINCT policy_id) AS policy_count,
           SUM(earned_premium)       AS earned_premium,
           SUM(premium_written)      AS written_premium
    FROM policies
    GROUP BY market
),
cl AS (
    SELECT market,
           COUNT(DISTINCT claim_id) AS claim_count,
           SUM(incurred)            AS incurred,
           SUM(paid)                AS paid,
           SUM(reserve)             AS reserve
    FROM claims
    GROUP BY market
)
SELECT
    p.market,
    p.policy_count,
    p.earned_premium,
    COALESCE(c.claim_count, 0)                                   AS claim_count,
    COALESCE(c.incurred, 0)                                      AS incurred,
    ROUND(COALESCE(c.incurred, 0) * 1.0 / p.earned_premium, 4)   AS loss_ratio,
    ROUND(COALESCE(c.claim_count, 0) * 1.0 / p.policy_count, 4)  AS claim_frequency,
    ROUND(COALESCE(c.reserve, 0) * 1.0 /
          NULLIF(c.incurred, 0), 4)                              AS reserve_ratio
FROM pol p
LEFT JOIN cl c USING (market)
ORDER BY loss_ratio DESC;
