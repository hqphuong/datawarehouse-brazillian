-- Grain: một dòng = một (đơn hàng, tuyến). Dùng làm nguồn CSV cho Power BI.
-- Cùng quy ước với DSS: fact có hạt item nên lấy một dòng đầu tiên theo
-- order_id + bang người bán + bang khách hàng; loại đơn-tuyến có giai đoạn
-- âm hoặc NaN (không ép về 0). Không đổi công thức của DSS.
CREATE OR REPLACE VIEW v_order_route AS
WITH order_routes AS (
    SELECT DISTINCT ON (f.order_id, sell_loc.state, cust_loc.state)
        f.order_id,
        t.full_date AS order_date,
        sell_loc.state AS seller_state,
        cust_loc.state AS customer_state,
        sell_loc.state || '->' || cust_loc.state AS route,
        t.year,
        t.quarter,
        t.month,
        f.approval_time_days AS approval_days,
        f.seller_prep_time_days AS prep_days,
        f.carrier_transit_time_days AS transit_days,
        f.delay_days,
        f.total_lead_days,
        f.promise_days,
        (f.delay_days > 0) AS is_late,
        f.payment_type,
        f.review_score
    FROM fact_delivery_sla f
    LEFT JOIN dim_time t ON f.time_id = t.time_id
    LEFT JOIN dim_location cust_loc
        ON f.customer_location_id = cust_loc.location_id
    LEFT JOIN dim_location sell_loc
        ON f.seller_location_id = sell_loc.location_id
    WHERE sell_loc.state IS NOT NULL
      AND cust_loc.state IS NOT NULL
    ORDER BY f.order_id, sell_loc.state, cust_loc.state, f.order_item_id
)
SELECT *
FROM order_routes
WHERE approval_days >= 0
  AND prep_days >= 0
  AND transit_days >= 0;
