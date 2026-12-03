import duckdb

internet = duckdb.sql("""
    SELECT *
    FROM 'data/raw/internet_usage.csv'
""").df()

gdp = duckdb.sql("""
    SELECT *
    FROM 'data/raw/gdp_per_capita.csv'
""").df()

print(internet.head())
print(gdp.head())

print(internet.shape)
print(gdp.shape)


merged = duckdb.sql("""
    SELECT
        internet.country_code,
        internet.country,
        internet.year,
        internet.value AS internet_usage,
        gdp.value AS gdp_per_capita
    FROM internet
    INNER JOIN gdp
    ON internet.country_code = gdp.country_code
    AND internet.year = gdp.year
    ORDER BY internet.country, internet.year
""").df()

print(merged.head())
print(merged.shape)

# Check unmatched country-year records
unmatched = duckdb.sql("""
    SELECT internet.*
    FROM internet
    LEFT JOIN gdp
    ON internet.country_code = gdp.country_code
    AND internet.year = gdp.year
    WHERE gdp.country_code IS NULL
""").df()

print(unmatched)
print(unmatched["country"].unique())

# Check duplicate country-year records
print("Internet duplicates:")
print(internet.duplicated(subset=["country_code", "year"]).sum())

print("GDP duplicates:")
print(gdp.duplicated(subset=["country_code", "year"]).sum())

print("Merged duplicates:")
print(merged.duplicated(subset=["country_code", "year"]).sum())


# Check countries and regions
countries = duckdb.sql("""
    SELECT DISTINCT country_code, country
    FROM merged
    ORDER BY country
""").df()

print(countries.to_string(index=False))
print("Number of countries and regions:", len(countries))



# Load country metadata
metadata = duckdb.sql("""
    SELECT *
    FROM 'data/raw/country_metadata.csv'
    WHERE region != 'Aggregates'
""").df()

# Keep individual economies and add region and income level
cleaned = duckdb.sql("""
    SELECT
        merged.*,
        metadata.region,
        metadata.income_level
    FROM merged
    INNER JOIN metadata
    ON merged.country_code = metadata.country_code
    ORDER BY merged.country, merged.year
""").df()

print(cleaned.head())
print("Cleaned shape:", cleaned.shape)
print("Number of economies:", cleaned["country_code"].nunique())
print("Missing values:")
print(cleaned.isna().sum())
print("Duplicate keys:")
print(cleaned.duplicated(subset=["country_code", "year"]).sum())



# Keep observations with both indicators available
complete = duckdb.sql("""
    SELECT *
    FROM cleaned
    WHERE internet_usage IS NOT NULL
    AND gdp_per_capita IS NOT NULL
""").df()

print("Complete observations:", len(complete))
print("Excluded observations:", len(cleaned) - len(complete))
print("Number of economies:", complete["country_code"].nunique())
print("Missing values:")
print(complete.isna().sum())


# Save processed data
from pathlib import Path

Path("data/processed").mkdir(parents=True, exist_ok=True)

cleaned.to_csv("data/processed/panel_data.csv", index=False)
complete.to_csv("data/processed/complete_data.csv", index=False)