import requests
import json
import pandas as pd
from pathlib import Path

# Download country metadata from the World Bank API
url = "https://api.worldbank.org/v2/country"

params = {
    "format": "json",
    "per_page": 1000
}

response = requests.get(url, params=params, timeout=60)
response.raise_for_status()
payload = response.json()

# Save raw JSON
raw_dir = Path("data/raw")

(raw_dir / "country_metadata_raw.json").write_text(
    json.dumps(payload, indent=2),
    encoding="utf-8"
)

# Convert JSON to a table
rows = []

for record in payload[1]:
    rows.append({
        "country_code": record["id"],
        "country": record["name"],
        "region": record["region"]["value"],
        "income_level": record["incomeLevel"]["value"]
    })

metadata = pd.DataFrame(rows)

metadata.to_csv(
    raw_dir / "country_metadata.csv",
    index=False
)

print(metadata.head())
print(metadata.shape)
print(metadata["region"].value_counts())