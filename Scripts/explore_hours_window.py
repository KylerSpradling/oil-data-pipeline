from datetime import datetime, timezone
import pandas as pd
import requests


BASE_URL = "https://hormuz.data-tracking.net"

now = datetime.now(timezone.utc)
for h in [1, 6, 12, 24, 48]:
    r = requests.get(f"{BASE_URL}/api/crossings", params={"hours": h}, timeout=30)
    r.raise_for_status()
    d = pd.DataFrame(r.json())
    if d.empty:
        print(f"hours={h:>3}  rows={len(d):>4}  oldest=  N/A  rows older than window=  N/A")
    else:
        d["detected_at"] = pd.to_datetime(d["detected_at"], utc=True)
        oldest_age = (now - d["detected_at"].min()).total_seconds() / 3600
        too_old = (d["detected_at"] < now - pd.Timedelta(hours=h)).sum()
        print(f"hours={h:>3}  rows={len(d):>4}  oldest={oldest_age:6.1f}h ago  rows older than window={too_old}")

