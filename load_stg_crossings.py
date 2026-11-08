import pandas as pd
import requests
from pathlib import Path

ROOT_DIR: Path = Path(__file__).resolve().parent
OUTPUT_DIR: Path = ROOT_DIR / "output"

BASE_URL: str = "https://hormuz.data-tracking.net"

def fetch_crossings() -> list[dict]:
    '''Fetch crossings data from the API.'''
    response = requests.get(
        f"{BASE_URL}/api/crossings",
        params={"hours": 24},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def transform_crossings(data: list[dict]) -> pd.DataFrame:
    '''Transform crossings data into a DataFrame.'''
    df = pd.DataFrame(data)
    # Example transformation: convert 'detected_at' to datetime
    if 'detected_at' in df.columns:
        df['detected_at'] = pd.to_datetime(df['detected_at'], utc=True)
    #if 'first_seen_zone' in df.columns:
    #    df['first_seen_zone'] = df['first_seen_zone'].str.replace('_', ' ', regex=False).str.title()
    return df


def main():
    data = fetch_crossings()
    df = transform_crossings(data)
    print(df)
    print(df.dtypes)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_DIR / f"crossings_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv", index=False)


if __name__ == "__main__":
    main()