-- 1. Source-to-Target Reconciliation Check
SELECT
    batch_id,
    source_count,
    valid_count,
    quarantined_count,
    loaded_count,
    CASE WHEN valid_count = loaded_count AND source_count = (valid_count + quarantined_count)
         THEN 'PASS' ELSE 'MISMATCH' END AS recon_check
FROM dq_audit_log
ORDER BY executed_at DESC;

-- 2. Daily Revenue & Order Volume
SELECT
    d.full_date,
    COUNT(f.order_id) AS total_orders,
    SUM(f.quantity) AS total_units,
    SUM(f.total_amount) AS daily_revenue
FROM fact_orders f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.full_date
ORDER BY d.full_date DESC;

-- 3. Top Customers by Spend (Window Function)
SELECT
    c.customer_id,
    c.customer_name,
    c.customer_city,
    SUM(f.total_amount) AS lifetime_spend,
    DENSE_RANK() OVER (ORDER BY SUM(f.total_amount) DESC) AS spend_rank
FROM fact_orders f
JOIN dim_customer c ON f.customer_key = c.customer_key
GROUP BY c.customer_id, c.customer_name, c.customer_city;
