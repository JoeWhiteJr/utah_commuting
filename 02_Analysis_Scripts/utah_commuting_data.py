"""
Utah City-to-City Commuting Flow Analysis
==========================================
This script downloads Census LODES (Longitudinal Employer-Household Dynamics
Origin-Destination Employment Statistics) data for Utah and produces a complete
city-to-city commuting matrix.

Data source: U.S. Census Bureau LEHD/LODES 8.4 (2023 data, released Dec 2025)
URL: https://lehd.ces.census.gov/data/lodes/

HOW TO RUN:
    1. Make sure you have Python 3.8+ installed
    2. Install dependencies:  pip install pandas openpyxl requests
    3. Run:  python utah_commuting_data.py
    4. Output will be saved to the same directory as this script

OUTPUT FILES:
    - utah_commuting_matrix_2023.xlsx   (Full city-to-city matrix + summary sheets)
    - utah_commuting_flows_2023.csv     (Long-format table of all city pairs)

WHAT THIS SCRIPT DOES:
    1. Downloads the Utah OD (Origin-Destination) file from LODES
    2. Downloads the Utah geography crosswalk file
    3. Joins the crosswalk to map census blocks → city names
    4. Aggregates block-level flows into city-to-city totals
    5. Produces a pivot matrix and ranked flow table
    6. Exports everything to Excel with multiple sheets

NOTE: The OD file is ~40MB compressed. Total download + processing takes ~2-5 minutes
      depending on your internet speed and machine.

Author: Generated via Claude (Anthropic)
Data vintage: LODES 8.4, 2023 employment data
"""

import os
import sys
import gzip
import io
import time
from pathlib import Path

# ─── Check and install dependencies ──────────────────────────────────────────
def check_dependencies():
    """Check if required packages are installed; prompt to install if missing."""
    missing = []
    for pkg in ['pandas', 'openpyxl', 'requests']:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)

    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print(f"   Install them with:  pip install {' '.join(missing)}")
        print(f"   Then re-run this script.\n")
        sys.exit(1)

check_dependencies()

import pandas as pd
import requests

# ─── Configuration ───────────────────────────────────────────────────────────
# LODES 8.4 base URL for Utah
BASE_URL = "https://lehd.ces.census.gov/data/lodes/LODES8/ut"

# Files we need to download
FILES = {
    # Origin-Destination: all jobs, both home and work in Utah, 2023
    "od_main": f"{BASE_URL}/od/ut_od_main_JT00_2023.csv.gz",
    # Origin-Destination: auxiliary (workers commuting INTO Utah from other states)
    "od_aux": f"{BASE_URL}/od/ut_od_aux_JT00_2023.csv.gz",
    # Geography crosswalk: maps census blocks to cities, counties, tracts, etc.
    "xwalk": f"{BASE_URL}/ut_xwalk.csv.gz",
}

# Output directory (same as script location)
OUTPUT_DIR = Path(__file__).parent if "__file__" in dir() else Path(".")


def download_file(url, label):
    """
    Download a gzipped CSV from the Census LODES server.

    Args:
        url (str): Full URL to the .csv.gz file
        label (str): Human-readable label for progress messages

    Returns:
        pd.DataFrame: The decompressed CSV loaded into a pandas DataFrame
    """
    print(f"  📥 Downloading {label}...")
    print(f"     URL: {url}")

    start = time.time()
    response = requests.get(url, stream=True)
    response.raise_for_status()

    # Read the gzipped content into memory and decompress
    compressed_data = response.content
    elapsed = time.time() - start
    size_mb = len(compressed_data) / (1024 * 1024)
    print(f"     Downloaded {size_mb:.1f} MB in {elapsed:.1f}s")

    # Decompress and read into pandas
    print(f"  📊 Parsing {label} into DataFrame...")
    with gzip.open(io.BytesIO(compressed_data), 'rt') as f:
        df = pd.read_csv(f, dtype=str)  # Read all as string initially for geocodes

    print(f"     → {len(df):,} rows, {len(df.columns)} columns")
    return df


def process_commuting_data():
    """
    Main processing pipeline:
    1. Download OD and crosswalk files
    2. Join crosswalk to home and work geocodes
    3. Aggregate to city-to-city flows
    4. Build pivot matrix and summary tables
    5. Export to Excel
    """

    print("\n" + "="*70)
    print("  UTAH COMMUTING FLOW ANALYSIS — LODES 8.4 (2023)")
    print("="*70)

    # ─── Step 1: Download data ───────────────────────────────────────────
    print("\n📦 STEP 1: Downloading LODES data files...\n")

    od_main = download_file(FILES["od_main"], "OD Main (intra-state commutes)")

    try:
        od_aux = download_file(FILES["od_aux"], "OD Auxiliary (interstate commuters into UT)")
    except Exception as e:
        print(f"  ⚠️  Could not download auxiliary file: {e}")
        print(f"     Proceeding with intra-state data only.")
        od_aux = None

    xwalk = download_file(FILES["xwalk"], "Geography Crosswalk")

    # ─── Step 2: Prepare the crosswalk ───────────────────────────────────
    print("\n🗺️  STEP 2: Preparing geography crosswalk...\n")

    # The crosswalk maps each census block (tabblk2020) to its city, county, etc.
    # Key columns we need:
    #   tabblk2020  = 15-digit census block FIPS code
    #   stplcname   = State + Place name (e.g., "Lehi city, UT")
    #   ctyname     = County name (e.g., "Utah County, UT")
    #   stname      = State name

    # Select only the columns we need to save memory
    xwalk_cols = ['tabblk2020', 'stplcname', 'ctyname', 'stname']
    available_cols = [c for c in xwalk_cols if c in xwalk.columns]

    if 'stplcname' not in xwalk.columns:
        # Fallback: some LODES versions use 'placename' instead
        if 'placename' in xwalk.columns:
            xwalk = xwalk.rename(columns={'placename': 'stplcname'})
            available_cols = [c for c in xwalk_cols if c in xwalk.columns]

    xwalk_slim = xwalk[available_cols].copy()

    # Clean up city names: remove ", UT" suffix and "city/town" labels for readability
    if 'stplcname' in xwalk_slim.columns:
        xwalk_slim['city'] = (
            xwalk_slim['stplcname']
            .str.replace(r',\s*UT', '', regex=True)
            .str.replace(r'\s*(city|town|CDP|metro township)', '', regex=True)
            .str.strip()
        )
    else:
        # Ultimate fallback: use county
        xwalk_slim['city'] = xwalk_slim.get('ctyname', 'Unknown')

    if 'ctyname' in xwalk_slim.columns:
        xwalk_slim['county'] = (
            xwalk_slim['ctyname']
            .str.replace(r',\s*UT', '', regex=True)
            .str.strip()
        )

    print(f"  Found {xwalk_slim['city'].nunique()} unique city/place names in Utah")
    print(f"  Sample cities: {', '.join(xwalk_slim['city'].value_counts().head(10).index.tolist())}")

    # ─── Step 3: Join crosswalk to OD data ───────────────────────────────
    print("\n🔗 STEP 3: Joining crosswalk to origin-destination data...\n")

    # Convert S000 (total jobs) to numeric
    od_main['S000'] = pd.to_numeric(od_main['S000'], errors='coerce').fillna(0).astype(int)

    # Also convert age/earnings/industry segment columns if present
    segment_cols = ['SA01', 'SA02', 'SA03', 'SE01', 'SE02', 'SE03', 'SI01', 'SI02', 'SI03']
    for col in segment_cols:
        if col in od_main.columns:
            od_main[col] = pd.to_numeric(od_main[col], errors='coerce').fillna(0).astype(int)

    # Join: home block → home city
    # h_geocode = residence census block, w_geocode = workplace census block
    od_with_home = od_main.merge(
        xwalk_slim[['tabblk2020', 'city', 'county']].rename(
            columns={'city': 'home_city', 'county': 'home_county'}
        ),
        left_on='h_geocode',
        right_on='tabblk2020',
        how='left'
    ).drop(columns=['tabblk2020'])

    # Join: work block → work city
    od_with_both = od_with_home.merge(
        xwalk_slim[['tabblk2020', 'city', 'county']].rename(
            columns={'city': 'work_city', 'county': 'work_county'}
        ),
        left_on='w_geocode',
        right_on='tabblk2020',
        how='left'
    ).drop(columns=['tabblk2020'])

    # Handle unmatched blocks (blocks in unincorporated areas may not have a place name)
    od_with_both['home_city'] = od_with_both['home_city'].fillna('Unincorporated Area')
    od_with_both['work_city'] = od_with_both['work_city'].fillna('Unincorporated Area')
    od_with_both['home_county'] = od_with_both['home_county'].fillna('Unknown County')
    od_with_both['work_county'] = od_with_both['work_county'].fillna('Unknown County')

    print(f"  Matched {od_with_both['home_city'].notna().sum():,} of {len(od_with_both):,} rows")

    # ─── Step 4: Aggregate to city-to-city flows ────────────────────────
    print("\n📊 STEP 4: Aggregating to city-to-city commuting flows...\n")

    # Main aggregation: city-to-city
    city_flows = (
        od_with_both
        .groupby(['home_city', 'work_city'], as_index=False)
        .agg(
            workers=('S000', 'sum'),
            # Age segments
            age_29_or_younger=('SA01', 'sum') if 'SA01' in od_with_both.columns else ('S000', lambda x: 0),
            age_30_to_54=('SA02', 'sum') if 'SA02' in od_with_both.columns else ('S000', lambda x: 0),
            age_55_or_older=('SA03', 'sum') if 'SA03' in od_with_both.columns else ('S000', lambda x: 0),
            # Earnings segments
            earn_1250_or_less=('SE01', 'sum') if 'SE01' in od_with_both.columns else ('S000', lambda x: 0),
            earn_1251_to_3333=('SE02', 'sum') if 'SE02' in od_with_both.columns else ('S000', lambda x: 0),
            earn_3334_or_more=('SE03', 'sum') if 'SE03' in od_with_both.columns else ('S000', lambda x: 0),
        )
        .sort_values('workers', ascending=False)
    )

    # Also aggregate county-to-county
    county_flows = (
        od_with_both
        .groupby(['home_county', 'work_county'], as_index=False)
        .agg(workers=('S000', 'sum'))
        .sort_values('workers', ascending=False)
    )

    print(f"  Total city-to-city pairs: {len(city_flows):,}")
    print(f"  Total county-to-county pairs: {len(county_flows):,}")
    print(f"  Total workers tracked: {city_flows['workers'].sum():,}")

    # Show top 20 city-to-city flows
    print("\n  🏆 TOP 20 CITY-TO-CITY COMMUTING FLOWS:")
    print("  " + "-"*60)
    for _, row in city_flows.head(20).iterrows():
        print(f"    {row['home_city']:>25s} → {row['work_city']:<25s}  {row['workers']:>8,} workers")

    # ─── Step 5: Build pivot matrix ──────────────────────────────────────
    print("\n📐 STEP 5: Building pivot matrices...\n")

    # City-to-city matrix (top 50 cities by total workers to keep it manageable)
    top_cities_home = city_flows.groupby('home_city')['workers'].sum().nlargest(50).index
    top_cities_work = city_flows.groupby('work_city')['workers'].sum().nlargest(50).index
    top_cities = list(set(top_cities_home) | set(top_cities_work))

    matrix_data = city_flows[
        city_flows['home_city'].isin(top_cities) &
        city_flows['work_city'].isin(top_cities)
    ]

    city_matrix = matrix_data.pivot_table(
        index='home_city',
        columns='work_city',
        values='workers',
        fill_value=0,
        aggfunc='sum'
    )

    # County matrix (all counties, much smaller)
    county_matrix = county_flows.pivot_table(
        index='home_county',
        columns='work_county',
        values='workers',
        fill_value=0,
        aggfunc='sum'
    )

    # ─── Step 6: Summary statistics ──────────────────────────────────────
    print("📈 STEP 6: Computing summary statistics...\n")

    # Per-city summary: total outbound, total inbound, net flow, self-contained
    outbound = city_flows.groupby('home_city')['workers'].sum().rename('total_outbound')
    inbound = city_flows.groupby('work_city')['workers'].sum().rename('total_inbound')
    self_contained = (
        city_flows[city_flows['home_city'] == city_flows['work_city']]
        .set_index('home_city')['workers']
        .rename('live_and_work_here')
    )

    city_summary = pd.DataFrame({
        'total_residents_employed': outbound,
        'total_jobs_in_city': inbound,
        'live_and_work_here': self_contained,
    }).fillna(0).astype(int)

    city_summary['commute_out'] = city_summary['total_residents_employed'] - city_summary['live_and_work_here']
    city_summary['commute_in'] = city_summary['total_jobs_in_city'] - city_summary['live_and_work_here']
    city_summary['net_inflow'] = city_summary['commute_in'] - city_summary['commute_out']
    city_summary['pct_self_contained'] = (
        city_summary['live_and_work_here'] / city_summary['total_residents_employed'] * 100
    ).round(1)
    city_summary = city_summary.sort_values('total_residents_employed', ascending=False)

    print(f"  Top 10 cities by employed residents:")
    for city, row in city_summary.head(10).iterrows():
        direction = "+" if row['net_inflow'] > 0 else ""
        print(f"    {city:>25s}: {row['total_residents_employed']:>8,} residents | "
              f"{row['total_jobs_in_city']:>8,} jobs | "
              f"net {direction}{row['net_inflow']:,} | "
              f"{row['pct_self_contained']:.0f}% self-contained")

    # ─── Step 7: Export to Excel ─────────────────────────────────────────
    print("\n💾 STEP 7: Exporting to Excel...\n")

    xlsx_path = OUTPUT_DIR / "utah_commuting_matrix_2023.xlsx"
    csv_path = OUTPUT_DIR / "utah_commuting_flows_2023.csv"

    # Save the long-format CSV (all city pairs)
    city_flows.to_csv(csv_path, index=False)
    print(f"  ✅ CSV saved: {csv_path}")

    # Save the Excel workbook with multiple sheets
    with pd.ExcelWriter(xlsx_path, engine='openpyxl') as writer:

        # Sheet 1: City Summary (the most useful overview)
        city_summary.to_excel(writer, sheet_name='City Summary', index=True)

        # Sheet 2: Top city-to-city flows (ranked)
        city_flows.head(500).to_excel(writer, sheet_name='Top 500 City Flows', index=False)

        # Sheet 3: ALL city-to-city flows
        city_flows.to_excel(writer, sheet_name='All City Flows', index=False)

        # Sheet 4: City-to-city pivot matrix (top 50 cities)
        city_matrix.to_excel(writer, sheet_name='City Matrix (Top 50)')

        # Sheet 5: County-to-county flows
        county_flows.to_excel(writer, sheet_name='County Flows', index=False)

        # Sheet 6: County matrix
        county_matrix.to_excel(writer, sheet_name='County Matrix')

        # Sheet 7: Specific corridors the user asked about
        corridors_of_interest = [
            ('Lehi', 'Salt Lake City'),
            ('Salt Lake City', 'Lehi'),
            ('Provo', 'Orem'),
            ('Orem', 'Provo'),
            ('Provo', 'Lehi'),
            ('Lehi', 'Provo'),
            ('Orem', 'Lehi'),
            ('Lehi', 'Orem'),
            ('Provo', 'Salt Lake City'),
            ('Salt Lake City', 'Provo'),
            ('Orem', 'Salt Lake City'),
            ('Salt Lake City', 'Orem'),
            ('Sandy', 'Salt Lake City'),
            ('West Jordan', 'Salt Lake City'),
            ('Draper', 'Salt Lake City'),
            ('American Fork', 'Salt Lake City'),
            ('Pleasant Grove', 'Orem'),
            ('Spanish Fork', 'Provo'),
            ('Springville', 'Provo'),
            ('Eagle Mountain', 'Lehi'),
            ('Saratoga Springs', 'Lehi'),
            ('Herriman', 'Salt Lake City'),
            ('South Jordan', 'Salt Lake City'),
            ('Riverton', 'Salt Lake City'),
        ]

        corridor_rows = []
        for home, work in corridors_of_interest:
            match = city_flows[
                (city_flows['home_city'] == home) & (city_flows['work_city'] == work)
            ]
            if len(match) > 0:
                corridor_rows.append(match.iloc[0].to_dict())
            else:
                corridor_rows.append({
                    'home_city': home, 'work_city': work, 'workers': 0,
                    'note': 'No direct flow found (may be zero or city name mismatch)'
                })

        corridors_df = pd.DataFrame(corridor_rows)
        corridors_df.to_excel(writer, sheet_name='Key Corridors', index=False)

        # Sheet 8: Metadata / data dictionary
        metadata = pd.DataFrame({
            'Field': [
                'Data Source', 'Data Year', 'LODES Version', 'Release Date',
                'Geographic Unit', 'Job Types Included', 'URL', '',
                'Column: workers (S000)', 'Column: age_29_or_younger (SA01)',
                'Column: age_30_to_54 (SA02)', 'Column: age_55_or_older (SA03)',
                'Column: earn_1250_or_less (SE01)', 'Column: earn_1251_to_3333 (SE02)',
                'Column: earn_3334_or_more (SE03)', '',
                'IMPORTANT NOTES', 'Note 1', 'Note 2', 'Note 3', 'Note 4', 'Note 5'
            ],
            'Description': [
                'U.S. Census Bureau LEHD/LODES (Origin-Destination Employment Statistics)',
                '2023', '8.4', 'December 2025',
                'Census Block (aggregated to city/place)', 'JT00 = All Jobs',
                'https://lehd.ces.census.gov/data/lodes/', '',
                'Total number of jobs (all workers commuting from home_city to work_city)',
                'Workers age 29 or younger', 'Workers age 30 to 54', 'Workers age 55 or older',
                'Workers earning $1,250/month or less', 'Workers earning $1,251-$3,333/month',
                'Workers earning more than $3,333/month', '',
                '─────────────────────────────',
                'This data counts JOBS, not unique workers. A person with 2 jobs appears twice.',
                'Self-employed, military, and some agricultural workers are EXCLUDED.',
                'Census blocks in unincorporated areas may show as "Unincorporated Area".',
                'Small counts are subject to Census noise infusion for privacy protection.',
                'This file only includes workers who BOTH live AND work in Utah (main file).'
            ]
        })
        metadata.to_excel(writer, sheet_name='About This Data', index=False)

    print(f"  ✅ Excel saved: {xlsx_path}")

    # ─── Done! ───────────────────────────────────────────────────────────
    print("\n" + "="*70)
    print("  ✅ DONE! Your Utah commuting data is ready.")
    print("="*70)
    print(f"\n  📁 Files created:")
    print(f"     • {xlsx_path}")
    print(f"     • {csv_path}")
    print(f"\n  📊 Summary:")
    print(f"     • {len(city_flows):,} city-to-city pairs")
    print(f"     • {city_flows['workers'].sum():,} total worker-commutes tracked")
    print(f"     • {city_flows['home_city'].nunique()} origin cities")
    print(f"     • {city_flows['work_city'].nunique()} destination cities")
    print(f"\n  💡 Tips:")
    print(f"     • 'City Summary' sheet shows inflow/outflow for every city")
    print(f"     • 'Key Corridors' sheet has Lehi↔SLC, Provo↔Orem, etc.")
    print(f"     • 'City Matrix (Top 50)' is a cross-tab of the biggest cities")
    print(f"     • Filter 'All City Flows' to find any specific pair\n")


if __name__ == "__main__":
    try:
        process_commuting_data()
    except KeyboardInterrupt:
        print("\n\n  ⛔ Cancelled by user.")
    except Exception as e:
        print(f"\n  ❌ Error: {e}")
        print(f"     If this is a download error, check your internet connection.")
        print(f"     If this persists, try downloading the files manually from:")
        print(f"     https://lehd.ces.census.gov/data/lodes/LODES8/ut/")
        raise
