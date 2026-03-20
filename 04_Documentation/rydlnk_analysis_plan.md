# rydlnk Statistical Analysis Plan
## Reference Document for Claude Code Execution

**Company:** rydlnk LLC (rydlnk.com)
**Product:** Schedule-optimized ridesharing platform — bilingual (EN/ES), no surge pricing, drivers keep 75%
**Launch Markets:** Eagle Mountain/Saratoga Springs → Lehi (tech corridor) + West Valley City → Salt Lake City (Latino commuter corridor)
**Date:** March 2026
**Analyst Tools:** R (tidyverse, sf, tidycensus), Python (pandas, scipy, sklearn), JASP, JAMOVI

---

## 1. DATA INVENTORY

### 1.1 Primary Datasets

#### Census LODES 2023 (Origin-Destination Employment Statistics)
- **Source:** U.S. Census Bureau LEHD, LODES 8.4
- **Files:**
  - `ut_od_main_JT00_2023.csv.gz` — intra-state origin-destination flows, all jobs
  - `ut_xwalk.csv.gz` — geography crosswalk (census block → city, county, tract, ZIP)
- **Download URL:** `https://lehd.ces.census.gov/data/lodes/LODES8/ut/od/` and `https://lehd.ces.census.gov/data/lodes/LODES8/ut/`
- **Key columns (OD file):**
  - `h_geocode` — 15-digit home census block FIPS
  - `w_geocode` — 15-digit work census block FIPS
  - `S000` — total number of jobs
  - `SA01` — workers age 29 or younger
  - `SA02` — workers age 30 to 54
  - `SA03` — workers age 55 or older
  - `SE01` — workers earning $1,250/month or less
  - `SE02` — workers earning $1,251 to $3,333/month
  - `SE03` — workers earning more than $3,333/month
  - `SI01` — goods producing industry
  - `SI02` — trade, transportation, and utilities
  - `SI03` — all other services
- **Key columns (crosswalk):**
  - `tabblk2020` — 15-digit census block FIPS
  - `stplcname` — state + place name (e.g., "Lehi city, UT")
  - `ctyname` — county name
  - `stname` — state name
- **Processing steps:**
  1. Load OD file with all geocodes as strings (preserve leading zeros)
  2. Join crosswalk to `h_geocode` → get `home_city`, `home_county`
  3. Join crosswalk to `w_geocode` → get `work_city`, `work_county`
  4. Clean city names: remove ", UT" suffix and "city/town/CDP/metro township" labels
  5. Group by `home_city` + `work_city`, sum `S000` and all segment columns
  6. Result: city-to-city commuting flow matrix
- **Known issues:**
  - LODES counts jobs, not unique workers (person with 2 jobs appears twice)
  - Self-employed, military, some agricultural workers excluded
  - Census noise infusion affects small counts (±2-3% for large pairs, ±20-30% for very small pairs)
  - U of U lower campus jobs may be erroneously located in Millcreek in some releases (flagged by WFRC Analytics Director, March 2026)

#### Key Processed Values (from completed analysis)
These values have already been computed from LODES and verified:

```
Total worker-commutes: 1,619,040
Unique city-to-city pairs: 27,275
Origin cities: 333
Destination cities: 328

TOP FLOWS:
SLC → SLC (intra-city):           48,678
St. George → St. George:          28,023
West Valley City → SLC:           21,776
West Jordan → SLC:                16,166
Ogden → Ogden:                    14,656
Provo → Provo:                    12,978
Millcreek → SLC:                  12,150
Sandy → SLC:                      11,267

KEY CORRIDOR FLOWS:
Orem → Provo:                      7,661
Provo → Orem:                      6,349
Lehi → SLC:                        4,802
Spanish Fork → Provo:              3,618
Springville → Provo:               3,387
Saratoga Springs → Lehi:           2,778
Eagle Mountain → Lehi:             2,626
Herriman → SLC:                    5,829
Draper → SLC:                      4,437

CITY SUMMARY TABLE:
City                | Residents | Jobs    | Live+Work | Net Inflow | Self-%
Salt Lake City      | 97,320    | 287,221 | 48,678    | +189,901   | 50.0%
West Valley City    | 66,889    | 68,774  | 9,776     | +1,885     | 14.6%
West Jordan         | 65,342    | 39,711  | 6,739     | -25,631    | 10.3%
Sandy               | 48,329    | 51,805  | 6,392     | +3,476     | 13.2%
Orem                | 44,820    | 49,474  | 9,629     | +4,654     | 21.5%
Lehi                | 42,986    | 49,428  | 7,648     | +6,442     | 17.8%
St. George          | 42,156    | 56,828  | 28,023    | +14,672    | 66.5%
Provo               | 41,409    | 62,291  | 12,978    | +20,882    | 31.3%
Ogden               | 41,290    | 62,916  | 14,656    | +21,626    | 35.5%
South Jordan        | 41,093    | 35,731  | 4,290     | -5,362     | 10.4%
Layton              | 37,883    | 30,767  | 5,721     | -7,116     | 15.1%
Millcreek           | 32,583    | 26,981  | 2,358     | -5,602     | 7.2%
Taylorsville        | 30,806    | 20,507  | 1,652     | -10,299    | 5.4%
Herriman            | 30,218    | 7,339   | 1,565     | -22,879    | 5.2%
Murray              | 26,990    | 46,398  | 3,102     | +19,408    | 11.5%
Eagle Mountain      | 25,271    | 5,097   | 1,678     | -20,174    | 6.6%
Draper              | 24,480    | 48,373  | 3,386     | +23,893    | 13.8%
Logan               | 24,397    | 29,319  | 8,739     | +4,922     | 35.8%
Riverton            | 24,327    | 13,456  | 1,706     | -10,871    | 7.0%
```

#### ACS Commuting Data (via Census API)
- **Source:** American Community Survey, 2024 1-year (cities 65K+) and 2020-2024 5-year (all cities)
- **API endpoints:**
  - 1-year: `https://api.census.gov/data/2024/acs/acs1/subject?get=group(S0801)&for=place:*&in=state:49`
  - 5-year: `https://api.census.gov/data/2023/acs/acs5/subject?get=group(S0801)&ucgid=pseudo(0500000US49035$0600000)`
- **Key tables:**
  - `S0801` — Commuting Characteristics by Sex (mode split, travel time, WFH rate)
  - `B08301` — Means of Transportation to Work (detailed modes)
  - `B08303` — Travel Time to Work (distribution by time brackets)
  - `B08007` — Place of Work by County (% leaving their county)
  - `B25044` — Vehicles Available per Household (car ownership proxy)
- **State FIPS:** Utah = 49
- **County FIPS:** Salt Lake = 49035, Utah = 49049, Davis = 49011, Weber = 49057
- **R package:** Use `tidycensus` for easiest access:
  ```r
  library(tidycensus)
  # census_api_key("YOUR_KEY", install = TRUE) # one-time setup
  commuting <- get_acs(
    geography = "place", state = "UT", table = "S0801",
    year = 2024, survey = "acs1"
  )
  vehicles <- get_acs(
    geography = "place", state = "UT", table = "B25044",
    year = 2023, survey = "acs5"
  )
  ```
- **Key variables from S0801:**
  - `S0801_C01_001` — Total workers 16+
  - `S0801_C01_002` — Car, truck, or van
  - `S0801_C01_003` — Drove alone
  - `S0801_C01_004` — Carpooled
  - `S0801_C01_009` — Public transportation
  - `S0801_C01_011` — Worked from home
  - `S0801_C01_046` — Mean travel time to work (minutes)

#### UDOT AADT (Annual Average Daily Traffic)
- **Source:** UDOT Traffic Statistics, Google Drive folder
- **URL:** `https://drive.google.com/drive/folders/12viSRNxzX25uKvS2I1tO0m9-42dRkTZo`
- **Format:** Spreadsheets by road segment
- **Key variable:** AADT = total daily vehicles for a road section (annual average)
- **Target segments to pull:**
  - I-15 between Lehi Main St and Point of the Mountain
  - Pioneer Crossing (SR-145) between I-15 and Redwood Road
  - 2100 North in Lehi
  - Mountain View Corridor (existing segments)
  - I-15 through Salt Lake Valley (3300 S to 600 N)
  - Bangerter Highway near WVC
  - Redwood Road through WVC/Taylorsville
  - SR-201

#### UDOT CCS Hourly (Continuous Count Stations)
- **Source:** UDOT Traffic Statistics, Google Drive folder
- **URL:** `https://drive.google.com/drive/folders/1ZYy-WkICLOp1482vwEbTc5UvLItbWs4y`
- **Format:** Google Sheets with hourly volumes by lane
- **Coverage:** 1990-present, updated within 6 weeks after each month
- **Key variables:** hour, lane, direction, vehicle count
- **Target stations:** find CCS stations on I-15 near Point of the Mountain, Pioneer Crossing, I-15 through SLC near WVC exits

#### PeMS (Performance Measurement System)
- **Source:** UDOT via Iteris PeMS platform
- **URL:** `https://udot.iteris-pems.com`
- **Status:** Account application pending (as of March 6, 2026)
- **Format:** API/CSV with 5-minute interval data
- **Key variables:** speed, volume, classification by sensor/lane
- **Coverage:** 720+ Traffic Monitoring Stations across Utah, concentrated in urban areas
- **Use:** Real-time and historical speed/volume data for congestion analysis

#### UTA Routes and Ridership
- **Source:** Utah SGID / opendata.gis.utah.gov
- **URL:** `https://opendata.gis.utah.gov/datasets/utah::uta-routes-and-most-recent-ridership/about`
- **Last data update:** February 10, 2026
- **Format:** Feature Layer (download as CSV, GeoJSON, or Shapefile)
- **Key variables:** Route Number, Route Name, Route Type (bus/TRAX/FrontRunner/S-Line), Frequency (minutes), Average Weekday Ridership (AvgBrd), Cities served
- **Notes:** Routes updated 3x/year (April, August, December). Ridership updated monthly after the 10th.

#### Latino Demographic Data
- **Source:** Kem C. Gardner Policy Institute (July 2024), Census 2024 Population Estimates
- **Key data points (manually compiled from research):**

```
City                | Latino Pop | % Latino | Source
West Valley City    | 58,607     | 42.5%    | HomeSnacks/Census 2020+estimates
Kearns (uninc.)     | ~11,000    | 42.3%    | Gardner Institute
Ogden               | 26,568     | 30.6%    | HomeSnacks/Census
South Salt Lake     | ~7,520     | 28.6%    | HomeSnacks/Census
Taylorsville        | 15,357     | 26.0%    | HomeSnacks/Census
West Jordan         | 28,052     | 24.1%    | HomeSnacks/Census
Magna (uninc.)      | ~9,100     | 34.4%    | Gardner Institute
Salt Lake City      | ~28,800    | 14.8%    | Census estimates
Midvale             | ~8,500     | 24.5%    | Census estimates

State total: ~600,000 Latino Utahns (17% of 3.5M state population, 2024)
Growth: Latinos accounted for ~48% of Utah's population growth 2023-2024
Salt Lake County: Latino growth = 77.4% of total county growth (2023-2024)

Vehicles per household: pull from ACS B25044 — expect lower in WVC, Kearns, SSL
```

#### BLS QCEW (Quarterly Census of Employment and Wages)
- **Source:** Bureau of Labor Statistics
- **URL:** `https://data.bls.gov/cew/apps/data_views/data_views.htm#tab=Tables`
- **Latest available:** Q1 2025 for Utah counties (Q2 2025 in database)
- **Key variables:** total employment, average weekly wage, by county and industry
- **Use:** compute employment growth rates to scale LODES 2023 forward to 2025

#### WFRC v10 Travel Demand Model (FUTURE)
- **Source:** Wasatch Front Regional Council
- **Contact:** Bert Granberg, Analytics Director (bert.granberg@wfrc.utah.gov)
- **Status:** Beta v10 O-D dataset expected early Summer 2026
- **Format:** TAZ-level origin-destination flows
- **Calibrated against:** Locus data, UDOT traffic counters, 2023 Household Travel Survey, UTA boarding survey
- **Action:** Follow up with Bert in early summer to request access

---

## 2. ANALYSIS PLAN

### PHASE 1: Descriptive & Exploratory

#### Analysis 1.1 — Commuting Flow Distribution
**Purpose:** Characterize how concentrated Utah's commuting flows are and validate corridor-based strategy.
**Tool:** R
**Input:** LODES city-to-city processed flows
**Method:**
```r
library(tidyverse)
library(ineq) # for Gini coefficient

flows <- read_csv("utah_commuting_flows_2023.csv")

# Distribution stats
flows %>%
  arrange(desc(workers)) %>%
  mutate(
    cumulative_workers = cumsum(workers),
    cumulative_pct = cumulative_workers / sum(workers) * 100,
    rank = row_number()
  ) -> ranked_flows

# Pareto analysis
top_50 <- ranked_flows %>% filter(rank <= 50) %>% pull(cumulative_pct) %>% max()
top_100 <- ranked_flows %>% filter(rank <= 100) %>% pull(cumulative_pct) %>% max()
top_500 <- ranked_flows %>% filter(rank <= 500) %>% pull(cumulative_pct) %>% max()
cat(sprintf("Top 50 pairs: %.1f%% of all commuters\n", top_50))
cat(sprintf("Top 100 pairs: %.1f%% of all commuters\n", top_100))
cat(sprintf("Top 500 pairs: %.1f%% of all commuters\n", top_500))

# Gini coefficient
gini_coef <- Gini(flows$workers)
cat(sprintf("Gini coefficient: %.3f\n", gini_coef))

# Lorenz curve
ggplot(ranked_flows, aes(x = rank / max(rank) * 100, y = cumulative_pct)) +
  geom_line(color = "#ef4444", linewidth = 1.2) +
  geom_abline(slope = 1, intercept = 0, linetype = "dashed", color = "gray60") +
  labs(
    title = "Concentration of Utah Commuting Flows",
    subtitle = sprintf("Gini = %.3f | Top 100 pairs = %.0f%% of all commuters", gini_coef, top_100),
    x = "Cumulative % of City Pairs (ranked by volume)",
    y = "Cumulative % of Total Commuters"
  ) +
  theme_minimal()

# Flow size distribution (histogram)
ggplot(flows, aes(x = workers)) +
  geom_histogram(bins = 100, fill = "#3b82f6", alpha = 0.8) +
  scale_x_log10(labels = scales::comma) +
  labs(title = "Distribution of City-to-City Commuting Flows", x = "Workers (log scale)", y = "Count of City Pairs") +
  theme_minimal()
```
**Output:** Lorenz curve, histogram, Gini coefficient, Pareto percentages
**Expected finding:** High concentration (Gini > 0.8) confirming corridor strategy is correct

---

#### Analysis 1.2 — City Typology / Cluster Analysis
**Purpose:** Classify Utah cities into commuting archetypes to identify underserved markets.
**Tool:** R or JAMOVI
**Input:** LODES city summary + ACS variables
**Variables for clustering:**
- `total_employed_residents` (LODES)
- `total_jobs_in_city` (LODES)
- `jobs_to_residents_ratio` (computed: jobs / residents)
- `self_containment_pct` (LODES: live+work / total residents)
- `net_inflow` (LODES: jobs - residents... actually jobs_in_city - employed_residents)
- `pct_latino` (Gardner/Census)
- `mean_commute_time` (ACS S0801)
- `pct_drive_alone` (ACS S0801)
- `vehicles_per_household` (ACS B25044)

**Method (R):**
```r
library(tidyverse)
library(factoextra)
library(cluster)

# Prepare city-level dataset with all variables merged
# Scale variables before clustering
city_scaled <- city_data %>%
  select(jobs_to_residents_ratio, self_containment_pct, pct_drive_alone,
         mean_commute_time, pct_latino, vehicles_per_hh) %>%
  scale()

# Determine optimal k
fviz_nbclust(city_scaled, kmeans, method = "silhouette")

# Run k-means (expect k=4-6)
set.seed(42)
km <- kmeans(city_scaled, centers = 5, nstart = 25)
city_data$cluster <- as.factor(km$cluster)

# Visualize with PCA
fviz_cluster(km, data = city_scaled, palette = "Set2",
             ggtheme = theme_minimal(),
             main = "Utah City Commuting Typology")

# Profile clusters
city_data %>%
  group_by(cluster) %>%
  summarise(across(c(total_employed_residents, jobs_to_residents_ratio,
                     self_containment_pct, pct_drive_alone, pct_latino,
                     mean_commute_time), mean))
```
**Method (JAMOVI):** Data → Exploration → Cluster Analysis. Enter same variables. Use k-means with k=4-6, standardize variables.

**Expected clusters:**
1. **Job Centers** — SLC, Provo, Ogden (high jobs:residents, high self-containment)
2. **Balanced Suburbs** — Orem, Lehi, Sandy (roughly equal jobs and residents)
3. **Anglo Bedroom Communities** — Herriman, Eagle Mountain, Riverton (low self-containment, low Latino, high drive-alone)
4. **Latino Bedroom Communities** — WVC, Taylorsville, Kearns (low self-containment, high Latino, lower vehicle ownership)
5. **Isolated Self-Contained** — St. George, Logan, Cedar City (high self-containment, geographically distant)

**rydlnk targets clusters 3 and 4 — confirm this with data.**

---

#### Analysis 1.3 — Transit Gap Identification
**Purpose:** Quantify the gap between commuter demand and transit supply per city.
**Tool:** R
**Input:** LODES outbound commuters + UTA ridership by route/city
**Method:**
```r
# After loading UTA ridership data
uta <- read_csv("uta_routes_ridership.csv") # or read from GeoJSON

# Aggregate transit boardings by city
transit_by_city <- uta %>%
  # UTA data may have cities in a column or need spatial join
  group_by(city) %>%
  summarise(
    n_routes = n_distinct(route_number),
    total_daily_boardings = sum(avg_weekday_ridership, na.rm = TRUE),
    avg_frequency_min = mean(frequency_min, na.rm = TRUE),
    has_rail = any(route_type %in% c("FrontRunner", "TRAX", "S-Line"))
  )

# Merge with LODES outbound commuters
gap_analysis <- city_summary %>%
  left_join(transit_by_city, by = "city") %>%
  mutate(
    n_routes = replace_na(n_routes, 0),
    total_daily_boardings = replace_na(total_daily_boardings, 0),
    has_rail = replace_na(has_rail, FALSE),
    transit_gap = total_employed_residents - live_and_work_here - total_daily_boardings,
    transit_gap = pmax(transit_gap, 0), # floor at 0
    commuters_per_route = ifelse(n_routes > 0,
                                  (total_employed_residents - live_and_work_here) / n_routes,
                                  Inf),
    transit_gap_score = scale(transit_gap)[,1] # standardized
  ) %>%
  arrange(desc(transit_gap))

# Output: cities with largest unmet transit demand
transit_gap %>%
  select(city, total_employed_residents, commute_out, n_routes, total_daily_boardings,
         transit_gap, has_rail) %>%
  head(20) %>%
  print()
```
**Output:** Transit gap score per city; ranked table of underserved markets
**Expected findings:** Eagle Mountain, Saratoga Springs, Herriman have near-zero transit service relative to commuter outflow. WVC has bus routes but poor frequency relative to volume.

---

### PHASE 2: Market Sizing & Demand Estimation

#### Analysis 2.1 — Total Addressable Market (TAM) by Corridor
**Purpose:** Estimate the realistic number of potential riders and drivers on each corridor.
**Tool:** Python
**Input:** LODES flows + ACS mode split + ACS WFH rate
**Method:**
```python
import pandas as pd

# For each corridor, build the funnel:
corridors = {
    "Eagle Mtn/Saratoga → Lehi": {
        "lodes_flow": 5404,       # LODES 2023
        "growth_adj": 1.08,       # est. 8% growth 2023-2026 (from QCEW)
        "pct_drive_alone": 0.85,  # from ACS S0801 (pull actual value)
        "pct_wfh": 0.08,          # from ACS S0801
        "pct_already_carpool": 0.09, # from ACS S0801
    },
    "West Valley City → SLC": {
        "lodes_flow": 21776,
        "growth_adj": 1.05,
        "pct_drive_alone": 0.80,
        "pct_wfh": 0.04,
        "pct_already_carpool": 0.12,
    },
    "Orem ↔ Provo": {
        "lodes_flow": 14010,  # bidirectional
        "growth_adj": 1.06,
        "pct_drive_alone": 0.78,
        "pct_wfh": 0.10,
        "pct_already_carpool": 0.10,
    }
}

results = []
for name, c in corridors.items():
    current_est = c["lodes_flow"] * c["growth_adj"]
    # Remove WFH (they don't commute) and existing carpoolers (already served)
    drive_alone = current_est * c["pct_drive_alone"]
    tam = drive_alone  # people driving alone = addressable market

    # Conversion scenarios
    for conversion_pct, label in [(0.01, "Conservative 1%"), (0.03, "Moderate 3%"), (0.05, "Optimistic 5%")]:
        riders = tam * conversion_pct
        results.append({
            "corridor": name,
            "current_est_commuters": round(current_est),
            "drive_alone_est": round(drive_alone),
            "tam": round(tam),
            "scenario": label,
            "conversion": conversion_pct,
            "daily_riders": round(riders),
            "daily_trips": round(riders * 2),  # round trip
        })

tam_df = pd.DataFrame(results)
print(tam_df.to_string(index=False))
```
**Output:** TAM funnel table per corridor, with conservative/moderate/optimistic rider estimates
**Use:** Pitch deck TAM slide, revenue projections

---

#### Analysis 2.2 — Demand Curve from Hourly Traffic Data
**Purpose:** Identify peak commute windows for matching algorithm design.
**Tool:** Python
**Input:** CCS hourly data and/or PeMS 5-minute data
**Method:**
```python
import pandas as pd
import numpy as np
from scipy.signal import find_peaks
import matplotlib.pyplot as plt

# Load CCS data for a station on your corridor
# Columns expected: date, hour, direction, volume
ccs = pd.read_csv("ccs_station_XXXX.csv")

# Average hourly profile (weekdays only)
ccs['weekday'] = pd.to_datetime(ccs['date']).dt.dayofweek < 5
weekday_profile = (
    ccs[ccs['weekday']]
    .groupby(['hour', 'direction'])['volume']
    .mean()
    .reset_index()
)

# Find peaks
for direction in weekday_profile['direction'].unique():
    dir_data = weekday_profile[weekday_profile['direction'] == direction]
    peaks, properties = find_peaks(dir_data['volume'].values, height=dir_data['volume'].mean())
    peak_hours = dir_data.iloc[peaks]['hour'].tolist()
    print(f"Direction {direction}: Peak hours = {peak_hours}")

# Plot
fig, ax = plt.subplots(figsize=(12, 6))
for direction in weekday_profile['direction'].unique():
    dir_data = weekday_profile[weekday_profile['direction'] == direction]
    ax.plot(dir_data['hour'], dir_data['volume'], label=f'Direction {direction}', linewidth=2)

ax.set_xlabel('Hour of Day')
ax.set_ylabel('Average Vehicle Volume')
ax.set_title('Weekday Traffic Profile — [Station Name]')
ax.legend()
ax.set_xticks(range(24))
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('traffic_profile.png', dpi=150)
```
**Output:** Hourly demand curves per corridor with identified peak windows
**Use:** Matching algorithm time windows, rider-facing schedule suggestions

---

#### Analysis 2.3 — Growth Projection
**Purpose:** Estimate current (2025-2026) commuting flows from 2023 LODES baseline.
**Tool:** R or Python
**Input:** QCEW county employment data (2020-2025), LODES baseline
**Method:**
```r
library(tidyverse)

# QCEW county employment over time
qcew <- tribble(
  ~county, ~year, ~employment,
  # Fill with actual QCEW data pulled from BLS
  "Salt Lake", 2020, NA,
  "Salt Lake", 2021, NA,
  "Salt Lake", 2022, NA,
  "Salt Lake", 2023, NA,  # anchor year for LODES
  "Salt Lake", 2024, NA,
  "Salt Lake", 2025, NA,  # Q1 2025
  "Utah",      2020, NA,
  "Utah",      2021, NA,
  # ... etc
)

# Calculate growth rate from LODES year (2023) to latest QCEW
growth_rates <- qcew %>%
  filter(year %in% c(2023, 2025)) %>%
  pivot_wider(names_from = year, values_from = employment) %>%
  mutate(growth_rate = (`2025` - `2023`) / `2023`)

# Apply growth rate to LODES flows by destination county
# (assumption: flows into a county grow proportional to county employment growth)
adjusted_flows <- city_flows %>%
  left_join(growth_rates %>% select(county, growth_rate), by = c("work_county" = "county")) %>%
  mutate(estimated_2025 = round(workers * (1 + growth_rate)))
```
**Output:** Growth-adjusted flow estimates per corridor
**Methodology note for citations:** "LODES 2023 baseline, growth-adjusted using BLS QCEW county employment change 2023-Q1 2025"

---

#### Analysis 2.4 — Latino Market Vehicle Ownership Analysis
**Purpose:** Quantify the car-access gap in Latino communities that creates ride-seeking demand.
**Tool:** R with tidycensus
**Input:** ACS B25044 (Vehicles Available) by city
**Method:**
```r
library(tidycensus)
library(tidyverse)

vehicles <- get_acs(
  geography = "place", state = "UT", table = "B25044",
  year = 2023, survey = "acs5"
)

# B25044 crosstabs tenure x vehicles available
# B25044_001 = Total households
# B25044_003 = Owner occupied, no vehicle
# B25044_010 = Renter occupied, no vehicle
# Calculate % zero-vehicle households per city
zero_vehicle <- vehicles %>%
  filter(variable %in% c("B25044_001", "B25044_003", "B25044_010")) %>%
  select(GEOID, NAME, variable, estimate) %>%
  pivot_wider(names_from = variable, values_from = estimate) %>%
  mutate(
    total_hh = B25044_001,
    zero_vehicle_hh = B25044_003 + B25044_010,
    pct_zero_vehicle = zero_vehicle_hh / total_hh * 100
  ) %>%
  arrange(desc(pct_zero_vehicle))

# Merge with Latino % data for scatter plot
# Expect: higher Latino % correlates with higher zero-vehicle %
```
**Output:** Vehicle ownership by city, correlation with Latino population
**Expected finding:** WVC, Kearns, South Salt Lake have higher zero-vehicle rates

---

### PHASE 3: Corridor Scoring & Prioritization

#### Analysis 3.1 — Multi-Criteria Corridor Scoring
**Purpose:** Objectively rank all potential corridors using a weighted composite score.
**Tool:** JAMOVI or R
**Input:** All variables from Phases 1-2 merged into city-level dataset
**Variables (each normalized 0-100):**

| Variable | Source | Weight (default) | Direction |
|---|---|---|---|
| `commuter_volume` | LODES outbound flow | 0.20 | Higher = better |
| `congestion_severity` | AADT / road capacity, or PeMS speed | 0.15 | Higher = better |
| `transit_gap_score` | Analysis 1.3 | 0.15 | Higher = better |
| `inverse_self_containment` | 1 - self_containment_pct | 0.10 | Higher = better |
| `population_growth_rate` | Census/QCEW | 0.10 | Higher = better |
| `pct_latino` | Gardner/Census | 0.10 | Higher = better (bilingual fit) |
| `revenue_potential` | volume × price point estimate | 0.10 | Higher = better |
| `pct_drive_alone` | ACS S0801 | 0.10 | Higher = better |

**Method (R):**
```r
# Normalize each variable to 0-100
normalize <- function(x) {
  (x - min(x, na.rm = TRUE)) / (max(x, na.rm = TRUE) - min(x, na.rm = TRUE)) * 100
}

weights <- c(
  commuter_volume = 0.20,
  congestion_severity = 0.15,
  transit_gap_score = 0.15,
  inverse_self_containment = 0.10,
  population_growth_rate = 0.10,
  pct_latino = 0.10,
  revenue_potential = 0.10,
  pct_drive_alone = 0.10
)

scored <- city_data %>%
  mutate(across(names(weights), normalize)) %>%
  mutate(
    opportunity_score = rowSums(across(names(weights)) * weights[col(across(names(weights)))])
  ) %>%
  arrange(desc(opportunity_score))
```
**Output:** Ranked table of all corridors/cities with composite rydlnk Opportunity Score
**Use:** Corridor selection justification, investor materials

---

#### Analysis 3.2 — Sensitivity Analysis
**Purpose:** Test whether corridor rankings are robust to different strategic priorities.
**Tool:** R
**Method:** Run Analysis 3.1 with 4-5 different weight vectors:

| Scenario | Volume | Congestion | Transit Gap | Growth | Latino | Revenue | Drive-Alone | Self-Cont. |
|---|---|---|---|---|---|---|---|---|
| Balanced (default) | .20 | .15 | .15 | .10 | .10 | .10 | .10 | .10 |
| Volume-weighted | .35 | .10 | .10 | .10 | .05 | .10 | .10 | .10 |
| Revenue-weighted | .10 | .10 | .10 | .05 | .05 | .40 | .10 | .10 |
| Equity-weighted | .10 | .10 | .20 | .10 | .25 | .05 | .10 | .10 |
| Growth-weighted | .10 | .10 | .10 | .30 | .15 | .10 | .05 | .10 |

**Output:** Heat map showing each city's rank under each scenario
**Expected finding:** Eagle Mountain and WVC rank top-5 across multiple weighting schemes = robust selection

---

### PHASE 4: Statistical Testing

#### Analysis 4.1 — Corridor Comparison (Bayesian t-tests)
**Purpose:** Test whether target corridors are statistically different from non-target corridors.
**Tool:** JASP
**Method:**
1. Create binary grouping variable: `target_corridor` (1 = Eagle Mtn + WVC + associated cities, 0 = all others)
2. Dependent variables: commuter_volume, self_containment_pct, transit_gap_score, pct_drive_alone
3. Run independent samples t-tests AND Bayesian independent samples t-tests for each DV
4. Report: Cohen's d (effect size), Bayes Factor (BF₁₀), 95% credible intervals
5. **Interpretation guide:**
   - BF₁₀ > 10: strong evidence for difference
   - BF₁₀ 3-10: moderate evidence
   - BF₁₀ 1-3: anecdotal evidence
   - BF₁₀ < 1: evidence for no difference

**JASP steps:** Open data → T-Tests → Independent Samples T-Test → Group = target_corridor → DVs = [variables] → Check "Bayes factor" and "Effect size" and "Descriptives"

**Output:** APA-formatted table with t, df, p, Cohen's d, BF₁₀ for each comparison

---

#### Analysis 4.2 — Regression: Predictors of Commuter Outflow
**Purpose:** Identify which city characteristics predict high commuter outflow (= rydlnk market potential).
**Tool:** JAMOVI or R
**DV:** `commute_out` (total employed residents minus live-and-work-here)
**IVs:**
- `total_population` (or log-transformed)
- `jobs_to_residents_ratio`
- `pct_latino`
- `vehicles_per_household`
- `distance_to_slc` (compute from city centroids)
- `n_transit_routes`
- `mean_commute_time`

**Method (R):**
```r
model <- lm(commute_out ~ log(total_population) + jobs_to_residents_ratio +
            pct_latino + vehicles_per_hh + distance_to_slc +
            n_transit_routes + mean_commute_time,
            data = city_data)

summary(model)

# Assumption checking
library(performance)
check_model(model)  # visual diagnostics
check_normality(model)  # Shapiro-Wilk
check_heteroscedasticity(model)  # Breusch-Pagan
check_collinearity(model)  # VIF

# If VIF > 5 for any predictor, consider removing or combining variables
```

**JAMOVI steps:** Analyses → Regression → Linear Regression → DV = commute_out → Covariates = [IVs] → Check "Collinearity statistics", "Q-Q plot of residuals", "Residuals plots"

**Output:** Regression table with B, SE, β, t, p, VIF for each predictor; R² and adjusted R²
**Use:** If pct_latino + low vehicles_per_hh + low self_containment strongly predicts outflow, that's rydlnk's market identification formula for new cities

---

#### Analysis 4.3 — Demographic Differences in Commuting Patterns
**Purpose:** Statistically test whether high-Latino cities have different commuting patterns.
**Tool:** JASP
**Method:**
1. Split cities into two groups: High Latino (>25%) vs. Low Latino (<10%)
2. Compare on: pct_drive_alone, pct_carpool, pct_transit, mean_commute_time, vehicles_per_hh, self_containment_pct
3. Run Mann-Whitney U tests (non-parametric) if sample sizes are small or distributions are non-normal
4. Run Bayesian independent samples t-tests for each variable
5. Report effect sizes and Bayes Factors

**Expected findings:**
- High-Latino cities have higher carpool rates (existing informal behavior)
- High-Latino cities have lower vehicles per household
- High-Latino cities have lower self-containment (more outbound commuting)
- These differences support the thesis that the Latino market is structurally underserved

---

### PHASE 5: Pricing & Revenue Modeling

#### Analysis 5.1 — Price Sensitivity Modeling
**Purpose:** Find the revenue-maximizing price point for each corridor.
**Tool:** Python
**Method:**
```python
import numpy as np
import matplotlib.pyplot as plt

def demand_model(price, base_demand, price_elasticity):
    """Simple log-linear demand model"""
    return base_demand * np.exp(price_elasticity * price)

# Eagle Mountain corridor
em_base_demand = 150  # daily riders at $0
em_elasticity = -0.15  # demand drops ~15% per $1 increase

# WVC corridor
wvc_base_demand = 400
wvc_elasticity = -0.25  # more price-sensitive

prices = np.arange(1, 15, 0.5)
platform_fee = 0.25  # rydlnk keeps 25%

for name, base, elast in [("Eagle Mountain", em_base_demand, em_elasticity),
                           ("West Valley City", wvc_base_demand, wvc_elasticity)]:
    riders = demand_model(prices, base, elast)
    daily_revenue = riders * prices * platform_fee
    optimal_idx = np.argmax(daily_revenue)

    plt.figure(figsize=(10, 5))
    plt.subplot(1, 2, 1)
    plt.plot(prices, riders)
    plt.xlabel("Price ($)"); plt.ylabel("Daily Riders")
    plt.title(f"{name}: Demand vs Price")

    plt.subplot(1, 2, 2)
    plt.plot(prices, daily_revenue)
    plt.axvline(prices[optimal_idx], color='r', linestyle='--',
                label=f'Optimal: ${prices[optimal_idx]:.1f}')
    plt.xlabel("Price ($)"); plt.ylabel("Daily Platform Revenue ($)")
    plt.title(f"{name}: Revenue vs Price")
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"price_optimization_{name.lower().replace(' ', '_')}.png", dpi=150)

    print(f"{name}: Optimal price = ${prices[optimal_idx]:.2f}, "
          f"Daily riders = {riders[optimal_idx]:.0f}, "
          f"Daily platform revenue = ${daily_revenue[optimal_idx]:.2f}")
```
**Output:** Price-demand curves, revenue-maximizing price per corridor
**Note:** Elasticity values are estimates — replace with real data once pilot launches

---

#### Analysis 5.2 — Monte Carlo Revenue Simulation
**Purpose:** Model year-1 revenue under uncertainty with confidence intervals.
**Tool:** Python
**Method:**
```python
import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)
n_simulations = 10000

# Input distributions (per corridor)
corridors = {
    "Eagle Mountain": {
        "daily_rides": {"min": 30, "mode": 80, "max": 200},     # triangular
        "avg_fare": {"mean": 8.0, "std": 2.0},                   # normal
        "driver_show_rate": {"alpha": 8, "beta": 2},             # beta (mean ~0.8)
        "monthly_growth_rate": {"mean": 0.08, "std": 0.03},      # normal
    },
    "West Valley City": {
        "daily_rides": {"min": 50, "mode": 150, "max": 400},
        "avg_fare": {"mean": 3.5, "std": 1.0},
        "driver_show_rate": {"alpha": 7, "beta": 3},
        "monthly_growth_rate": {"mean": 0.10, "std": 0.04},
    }
}

platform_fee = 0.25
operating_days_per_month = 22

results = {}
for corridor_name, params in corridors.items():
    annual_revenues = []
    for _ in range(n_simulations):
        annual_rev = 0
        # Start with initial daily rides
        d = params["daily_rides"]
        base_rides = np.random.triangular(d["min"], d["mode"], d["max"])

        for month in range(12):
            growth = np.random.normal(params["monthly_growth_rate"]["mean"],
                                      params["monthly_growth_rate"]["std"])
            growth = max(growth, -0.05)  # floor at -5% monthly
            current_rides = base_rides * (1 + growth) ** month

            fare = max(np.random.normal(params["avg_fare"]["mean"],
                                         params["avg_fare"]["std"]), 1.0)
            show_rate = np.random.beta(params["driver_show_rate"]["alpha"],
                                        params["driver_show_rate"]["beta"])

            monthly_rev = (current_rides * show_rate * fare *
                          platform_fee * operating_days_per_month)
            annual_rev += monthly_rev

        annual_revenues.append(annual_rev)

    results[corridor_name] = annual_revenues
    rev = np.array(annual_revenues)
    print(f"\n{corridor_name}:")
    print(f"  Median annual platform revenue: ${np.median(rev):,.0f}")
    print(f"  10th percentile: ${np.percentile(rev, 10):,.0f}")
    print(f"  90th percentile: ${np.percentile(rev, 90):,.0f}")
    print(f"  P(>$100K): {(rev > 100000).mean():.1%}")
    print(f"  P(>$250K): {(rev > 250000).mean():.1%}")

# Combined revenue
combined = np.array(results["Eagle Mountain"]) + np.array(results["West Valley City"])
print(f"\nCOMBINED:")
print(f"  Median: ${np.median(combined):,.0f}")
print(f"  10th percentile: ${np.percentile(combined, 10):,.0f}")
print(f"  90th percentile: ${np.percentile(combined, 90):,.0f}")

# Plot
fig, axes = plt.subplots(1, 3, figsize=(18, 5))
for ax, (name, rev) in zip(axes[:2], results.items()):
    ax.hist(rev, bins=80, color='#3b82f6', alpha=0.8, edgecolor='none')
    ax.axvline(np.median(rev), color='#ef4444', linewidth=2, label=f'Median: ${np.median(rev):,.0f}')
    ax.set_xlabel('Annual Platform Revenue ($)')
    ax.set_title(name)
    ax.legend()

axes[2].hist(combined, bins=80, color='#22c55e', alpha=0.8, edgecolor='none')
axes[2].axvline(np.median(combined), color='#ef4444', linewidth=2, label=f'Median: ${np.median(combined):,.0f}')
axes[2].set_xlabel('Annual Platform Revenue ($)')
axes[2].set_title('Combined (Both Corridors)')
axes[2].legend()

plt.tight_layout()
plt.savefig('monte_carlo_revenue.png', dpi=150)
```
**Output:** Revenue probability distributions with median and percentile bands per corridor and combined
**Use:** Investor deck, financial planning, scenario analysis

---

## 3. OUTPUT FILE INVENTORY

When all analyses are complete, the following files should be produced:

| File | Analysis | Format |
|---|---|---|
| `flow_distribution.png` | 1.1 | Lorenz curve chart |
| `flow_histogram.png` | 1.1 | Flow size distribution |
| `city_clusters.png` | 1.2 | PCA cluster visualization |
| `cluster_profiles.csv` | 1.2 | Cluster means table |
| `transit_gap_scores.csv` | 1.3 | Per-city transit gap ranking |
| `tam_funnels.csv` | 2.1 | TAM by corridor and scenario |
| `traffic_profiles.png` | 2.2 | Hourly demand curves per corridor |
| `growth_projections.csv` | 2.3 | LODES flows adjusted to 2025 |
| `vehicle_ownership.csv` | 2.4 | Vehicles per HH by city |
| `corridor_scores.csv` | 3.1 | Ranked opportunity scores |
| `sensitivity_heatmap.png` | 3.2 | Ranking stability across weight schemes |
| `corridor_ttests.csv` | 4.1 | Bayesian t-test results (from JASP) |
| `outflow_regression.csv` | 4.2 | Regression coefficients and diagnostics |
| `latino_comparison.csv` | 4.3 | High vs low Latino city comparisons |
| `price_optimization_*.png` | 5.1 | Price-revenue curves per corridor |
| `monte_carlo_revenue.png` | 5.2 | Revenue simulation distributions |
| `revenue_summary.csv` | 5.2 | Percentile revenue estimates |

---

## 4. REPORTING FORMAT

All statistical results should be reported in APA 7th edition format:
- t-tests: t(df) = X.XX, p = .XXX, d = X.XX, BF₁₀ = X.XX
- Regression: β = X.XX, SE = X.XX, t(df) = X.XX, p = .XXX, 95% CI [X.XX, X.XX]
- Correlations: r(N-2) = .XX, p = .XXX
- All p-values exact (not "p < .05") unless p < .001
- Effect sizes always reported alongside significance tests
- Bayesian analyses: report BF₁₀ with interpretation scale
- Tables: APA-formatted with proper headers, notes, and alignment
- Figures: titled, labeled axes, legends where needed, saved at 150+ DPI

---

## 5. NOTES ON DATA QUALITY AND LIMITATIONS

- LODES counts jobs, not unique workers; person with 2 jobs appears twice
- LODES excludes self-employed, military, some agricultural workers
- LODES has 2-year lag (2023 data released Dec 2025)
- Census noise infusion: small counts (< 50 workers) may have ±20-30% error
- ACS estimates have margins of error; always check MOE before citing small-city figures
- AADT is annual average — does not reflect seasonal or day-of-week variation
- CCS hourly data is actual counts but from fixed stations (not all roads covered)
- Latino population estimates combine multiple sources and are approximate for unincorporated areas
- All QCEW growth-adjusted projections are estimates, not observed counts
- U of U lower campus jobs may be mislocated in Millcreek in LODES (flagged by WFRC, March 2026)
- Price elasticity values in Analysis 5.1 are placeholder assumptions — replace with pilot data

---

*Document version: 1.0 | Created: March 6, 2026 | For use with Claude Code, R, Python, JASP, JAMOVI*
