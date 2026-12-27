
-- =====================================================
-- 13_link_observed_frequency_date.sql
-- Link observed frequency fact to dim_date
-- Local timezone: Africa/Cairo
-- =====================================================

ALTER TABLE warehouse.fact_observed_frequency
ADD COLUMN IF NOT EXISTS observed_date_key INTEGER;

UPDATE warehouse.fact_observed_frequency
SET observed_date_key =
    TO_CHAR(
        observed_at AT TIME ZONE 'Africa/Cairo',
        'YYYYMMDD'
    )::INTEGER
WHERE observed_at IS NOT NULL
  AND observed_date_key IS NULL;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'fk_observed_frequency_date'
    ) THEN
        ALTER TABLE warehouse.fact_observed_frequency
        ADD CONSTRAINT fk_observed_frequency_date
        FOREIGN KEY (observed_date_key)
        REFERENCES warehouse.dim_date(date_key);
    END IF;
END $$;

CREATE INDEX IF NOT EXISTS idx_fact_observed_date_key
ON warehouse.fact_observed_frequency(observed_date_key);

COMMENT ON COLUMN warehouse.fact_observed_frequency.observed_date_key IS
'Local Alexandria observation date key referencing warehouse.dim_date.';
