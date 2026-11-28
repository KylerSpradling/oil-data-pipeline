import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd
import requests
import sqlalchemy as sa
from dotenv import dotenv_values
from sqlalchemy import text

ROOT_DIR: Path = Path(__file__).resolve().parent.parent
CONFIG: dict[str, str] = dotenv_values(ROOT_DIR / ".env")

DEFAULT_LOG_DIR: Path = ROOT_DIR / "logs"
raw_log_dir = CONFIG.get("SERVER_LOG")

if raw_log_dir is None or raw_log_dir.strip() == "":
    LOG_DIR: Path = DEFAULT_LOG_DIR
else:
    LOG_DIR: Path = Path(raw_log_dir)

LOG_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL: str = "https://hormuz.data-tracking.net"
COLS_TO_KEEP: list[str] = [
    "crossing_id", "destination", "detected_at_utc", "direction", "dwt",
    "first_seen_zone", "country", "gap_hours", "last_seen_zone",
    "length_meters", "mmsi", "hsm_ship_id" ,"ship_category", "ship_name", 
    "ship_type", "transit_path"
]

LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

file_handler = TimedRotatingFileHandler(
    LOG_DIR / "etl_crossings.log",
    when="midnight",
    backupCount=14
)
file_handler.setFormatter(logging.Formatter(LOG_FORMAT))

console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter(LOG_FORMAT))

logger.addHandler(file_handler)
logger.addHandler(console_handler)

#!TO DO: add error handeling (logging)
def connect_to_database() -> sa.engine.Engine:
    '''Create a connection to the SQL Server database.'''
    conn_str = (
        "Driver={ODBC Driver 18 for SQL Server};"
        f"Server={CONFIG['DB_SERVER']};"
        f"Database={CONFIG['DB_NAME']};"
        f"UID={CONFIG['DB_USER']};"
        f"PWD={CONFIG['DB_PASSWORD']};"
        "TrustServerCertificate=yes;"
    )
    return sa.create_engine(f"mssql+pyodbc:///?odbc_connect={quote_plus(conn_str)}")


#!TO DO: implement retry logic
def fetch_crossings() -> pd.DataFrame:
    '''Fetch and transform crossings data from the API.'''
    try:
        response = requests.get(
            f"{BASE_URL}/api/crossings",
            params={"hours": 48},
            timeout=30,
        )
        response.raise_for_status()
        df = pd.DataFrame(response.json())
        logger.info(f"Fetched {len(df)} records from API")
        return transform_crossings(df)
    except requests.RequestException as e:
        logger.error(f"Failed to fetch crossings data: {e}")
        raise


def transform_crossings(df: pd.DataFrame) -> pd.DataFrame:
    '''Clean and transform crossings data.'''
    df = df.copy()

    if 'detected_at' in df.columns:
        df['detected_at'] = pd.to_datetime(df['detected_at'], utc=True)

    df = df.rename(columns={
        'flag': 'country',
        'length': 'length_meters',
        'detected_at': 'detected_at_utc',
        'mmsi': 'hsm_ship_id',
        'ais_mmsi': 'mmsi'
        })

    df = df[COLS_TO_KEEP].copy()

    df['first_seen_zone'] = df['first_seen_zone'].str.replace('_', ' ').str.title()
    df['last_seen_zone'] = df['last_seen_zone'].str.replace('_', ' ').str.title() 
    df['transit_path'] = df['transit_path'].str.title()
    df['destination'] = df['destination'].replace(['0', 'CLASS B'], None)

    return df


def load_stg_crossings(df: pd.DataFrame, engine: sa.engine.Engine) -> None:
    '''Truncate and reload staging table.'''
    try: 
        with engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE stg_crossings"))
        df.to_sql("stg_crossings", engine, if_exists="append", index=False)
        logger.info(f"Sent {len(df)} rows to stg_crossings")
    except sa.exc.SQLAlchemyError as e:
        logger.error(f"Failed to load staging data: {e}")
        raise


def validate_stg_crossings(engine: sa.engine.Engine, expected_rows: int) -> None:
    '''Validate that the staging table has been loaded correctly.'''
    try:
        with engine.begin() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM stg_crossings"))
            total_rows = result.scalar()
            if total_rows != expected_rows:
                logger.warning(
                    f"Staging count check FAILED: expected {expected_rows} rows, "
                    f"found {total_rows} in stg_crossings"
                )
            else:
                logger.info(f"Staging count check passed: {total_rows} rows in stg_crossings")
    except sa.exc.SQLAlchemyError as e:
        logger.error(f"Failed to validate staging data: {e}")
        raise


def count_staged(engine: sa.engine.Engine) -> int:
    '''Count distinct crossings in the staging table.'''
    try:
        with engine.begin() as conn:
            result = conn.execute(text("SELECT COUNT(DISTINCT crossing_id) FROM stg_crossings"))
            staged_count = result.scalar()
    except sa.exc.SQLAlchemyError as e:
        logger.error(f"Failed to count existing staging rows: {e}")
        raise
    return staged_count


def count_existing_tgt(engine: sa.engine.Engine) -> int:
    '''Count staged crossings that already exist in the target. Must run before the target load.'''
    try:
        with engine.begin() as conn:
            result = conn.execute(text("""
                SELECT COUNT(DISTINCT s.crossing_id)
                FROM stg_crossings s
                WHERE EXISTS (
                    SELECT 1
                    FROM tgt_crossings t
                    WHERE s.crossing_id = t.crossing_id
                )"""
            ))
            existing_rows = result.scalar()
        logger.info(f"{existing_rows} staged crossings already in tgt_crossings")
    except sa.exc.SQLAlchemyError as e:
        logger.error(f"Failed to count existing target rows: {e}")
        raise
    return existing_rows

    
def load_target_crossings(engine: sa.engine.Engine) -> int:
    '''Insert new records from staging to target table.'''
    try:
        query = text("""
            INSERT INTO tgt_crossings (
                mmsi, crossing_id, destination, detected_at_utc, direction, dwt,
                first_seen_zone, country, gap_hours, last_seen_zone,
                length_meters, hsm_ship_id, ship_category, ship_name, ship_type, transit_path
            )
            SELECT
                mmsi, crossing_id, destination, detected_at_utc, direction, dwt,
                first_seen_zone, country, gap_hours, last_seen_zone,
                length_meters, hsm_ship_id, ship_category, ship_name, ship_type, transit_path
            FROM stg_crossings s
            WHERE NOT EXISTS (
                SELECT 1 FROM tgt_crossings t
                WHERE t.crossing_id = s.crossing_id
            )
        """)
        with engine.begin() as conn:
            result = conn.execute(query)
            logger.info(f"Inserted {result.rowcount} new rows to tgt_crossings")
        return result.rowcount
    except sa.exc.SQLAlchemyError as e:
        logger.error(f"Failed to load target data: {e}")
        raise


def main() -> None:
    logger.info(f"Log file Directory: {LOG_DIR}")
    engine = connect_to_database()
    df = fetch_crossings()

    load_stg_crossings(df, engine)
    validate_stg_crossings(engine, expected_rows=len(df))

    staged_n = count_staged(engine)
    existing_n = count_existing_tgt(engine)
    inserted_n = load_target_crossings(engine)

    if existing_n + inserted_n != staged_n:
        logger.warning(
            f"Target reconciliation check FAILED: existing {existing_n} + "
            f"inserted {inserted_n} != staged {staged_n}"
        )
    else:
        logger.info(
            f"Target reconciliation check passed: existing {existing_n} + "
            f"inserted {inserted_n} = staged {staged_n}"
        )        
    
    logger.info("Pipeline execution completed")


if __name__ == "__main__":
    main()
