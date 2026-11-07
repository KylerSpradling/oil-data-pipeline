import pandas as pd
import requests
import tabulate

BASE_URL = "https://hormuz.data-tracking.net"

response = requests.get(
    f"{BASE_URL}/api/crossings",
    params={"hours": 24},#, "format": "csv"},   # requests builds the "?hours=24" part for you
    timeout=30,             # don't hang forever if the server doesn't respond
)

response.raise_for_status()  # raise an exception if the request failed
data = response.json()        # parse the JSON body into Python lists/dicts
print(f"Received {len(data)} crossings in the last 24 hours")
print("==================================================================")
print(type(data))
df = pd.DataFrame(data)
df['detected_at'] = pd.to_datetime(df['detected_at'], utc=True)  # convert to datetime
print(tabulate.tabulate(df.head(), headers='keys', tablefmt='psql'))
print(df.columns)

df.to_excel("crossings_asof_1172026.xlsx", index=False)  # save the data to an Excel file
print("rows, columns:", df.shape)
print("==================================================================")
print("data types:")
print(df.dtypes)         # what type pandas inferred for each column
print("==================================================================")
print("null counts:")
print(df.isna().sum())   # null count per column
print("==================================================================")
print("first few rows:")
print(df.head())
print("==================================================================")
print("distinct values per column:")
print(df.nunique())      # distinct values per column
print("==================================================================")