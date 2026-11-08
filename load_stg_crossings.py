import pandas as pd
import requests
from pathlib import Path
import sqlalchemy as sa
from urllib.parse import quote_plus
from dotenv import dotenv_values
import logging

ROOT_DIR: Path = Path(__file__).resolve().parent
OUTPUT_DIR: Path = ROOT_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

config = dotenv_values(ROOT_DIR / ".env")

BASE_URL: str = "https://hormuz.data-tracking.net"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def fetch_crossings() -> pd.DataFrame:
    '''Fetch crossings & transform data from the API.'''
    try:
        response = requests.get(
            f"{BASE_URL}/api/crossings",
            params={"hours": 24},
            timeout=30,
        )
        response.raise_for_status()
        df = pd.DataFrame(response.json())
        return transform_crossings(df)
    except requests.RequestException as e:
        logger.error(f"Failed to fetch crossings data: {e}")
        raise


def transform_crossings(df: pd.DataFrame) -> pd.DataFrame:
    '''Transform crossings data into a DataFrame.'''
    if 'detected_at' in df.columns:
        df['detected_at'] = pd.to_datetime(df['detected_at'], utc=True)
    return df


def connect_to_database() -> sa.engine.Engine:
    '''Create a connection to the SQL Server database.'''
    conn_str = (
        "Driver={ODBC Driver 18 for SQL Server};"
        f"Server={config['DB_SERVER']};"
        f"Database={config['DB_NAME']};"
        f"UID={config['DB_USER']};"
        f"PWD={config['DB_PASSWORD']};"
        "TrustServerCertificate=yes;"
    )
    return sa.create_engine(f"mssql+pyodbc:///?odbc_connect={quote_plus(conn_str)}")


def load_stg_crossings(df: pd.DataFrame) -> None:
    '''Load crossings data into the staging table.'''
    try:
        engine = connect_to_database()
        df.to_sql("stg_crossings", engine, if_exists="append", index=False)
    except sa.exc.SQLAlchemyError as e:
        logger.error(f"Failed to load crossings data: {e}")
        raise


def main():
    df = fetch_crossings()
    
    logger.info("Loading crossings data into the staging table.")
    load_stg_crossings(df)
    logger.info("Crossings data loaded into the staging table.")
    
    csv_path = OUTPUT_DIR / f"crossings_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df.to_csv(csv_path, index=False)
    logger.info(f"Crossings data saved to {csv_path}.")
    
    logger.info("Pipeline execution completed.")

if __name__ == "__main__":
    main()
    
    
    #if 'first_seen_zone' in df.columns:
    #    df['first_seen_zone'] = df['first_seen_zone'].str.replace('_', ' ', regex=False).str.title()