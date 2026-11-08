import pandas as pd
import requests
from pathlib import Path

ROOT_DIR: Path = Path(__file__).resolve().parent
BASE_URL: str = "https://hormuz.data-tracking.net"

def fetch_crossings() -> list[dict]:
    response = requests.get(
        f"{BASE_URL}/api/crossings",
        params={"hours": 24},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def transform_crossings(data: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(data)
    # Example transformation: convert 'detected_at' to datetime
    if 'detected_at' in df.columns:
        df['detected_at'] = pd.to_datetime(df['detected_at'], utc=True)
    return df


def main():
    data = fetch_crossings()
    df = transform_crossings(data)
    print(df)
    print(df.dtypes)


if __name__ == "__main__":
    main()