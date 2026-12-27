
-- =====================================================
-- 12_extend_warehouse_date_dimension.sql
-- Extend warehouse date dimension
-- Weekend: Friday and Saturday
-- Day of week: Monday = 1, Sunday = 7
-- =====================================================

INSERT INTO warehouse.dim_date (
    date_key,
    full_date,
    year,
    quarter,
    month,
    month_name,
    day,
    day_of_week,
    day_name,
    is_weekend
)
SELECT
    TO_CHAR(d::date, 'YYYYMMDD')::INTEGER AS date_key,
    d::date AS full_date,
    EXTRACT(YEAR FROM d)::SMALLINT,
    EXTRACT(QUARTER FROM d)::SMALLINT,
    EXTRACT(MONTH FROM d)::SMALLINT,
    TRIM(TO_CHAR(d, 'Month')),
    EXTRACT(DAY FROM d)::SMALLINT,
    EXTRACT(ISODOW FROM d)::SMALLINT,
    TRIM(TO_CHAR(d, 'Day')),
    EXTRACT(ISODOW FROM d) IN (5, 6)
FROM GENERATE_SERIES(
    DATE '2022-12-05',
    DATE '2023-12-31',
    INTERVAL '1 day'
) AS d
ON CONFLICT (date_key)
DO NOTHING;
