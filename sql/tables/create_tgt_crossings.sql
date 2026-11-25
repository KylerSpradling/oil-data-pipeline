USE OilAnalytics;

CREATE TABLE dbo.tgt_crossings (
    mmsi VARCHAR(20) NULL,
    crossing_id BIGINT NOT NULL,
    destination VARCHAR(MAX) NULL,
    detected_at_utc DATETIME2 NULL,
    direction VARCHAR(MAX) NULL,
    dwt FLOAT NULL,
    first_seen_zone VARCHAR(MAX) NULL,
    country  VARCHAR(50) NULL,
    gap_hours FLOAT NULL,
    last_seen_zone VARCHAR(MAX) NULL,
    length_meters FLOAT NULL,
    hsm_ship_id BIGINT NULL,
    ship_category VARCHAR(MAX) NULL,
    ship_name VARCHAR(MAX) NULL,
    ship_type BIGINT NULL,
    transit_path VARCHAR(MAX) NULL,
    load_date DATETIME2(0) NOT NULL DEFAULT GETDATE(),
    CONSTRAINT PK_tgt_crossings PRIMARY KEY (crossing_id)

);
