# RYDLNK — Master Project Context & Analysis Plan
## Complete Reference Document for Claude Code Sessions

**Last Updated:** March 6, 2026
**Version:** 1.0
**Tools:** R (tidyverse, sf, tidycensus), Python (pandas, scipy, sklearn), JASP, JAMOVI

---

# PART 1: COMPANY & BUSINESS CONTEXT

## 1.1 What Is rydlnk?

rydlnk (stylized lowercase, pronounced "ride link") is a schedule-optimized ridesharing platform. Website: https://rydlnk.com

**Core concept:** Riders set their commute schedule once. rydlnk matches them into persistent carpool groups — same driver, same riders, same time, every day. Unlike Uber/Lyft, which are on-demand taxi services, rydlnk is a commute utility designed for daily, recurring trips.

**Key product features:**
- No surge pricing — predictable fares always
- Drivers keep 75% of net fare (platform takes 25%)
- Riders save up to 50% compared to driving alone or using Uber/Lyft
- Set schedule once, ride every day — no daily booking required
- Bilingual from launch: English and Spanish (rydlnk.com/en has an Español toggle)
- Savings calculator on the website shows personalized cost estimates
- SMS-based early access signup with phone number

**Legal entity:** rydlnk LLC (not yet incorporated — state TBD, likely Utah)
**Business model:** Marketplace / platform — rydlnk connects drivers and riders, takes 25% platform fee
**Operations:** Fully remote, no physical office
**Team:** Details not disclosed. Contact: hello@rydlnk.com

**Current launch markets:** Utah County (active) and Salt Lake City (active)
**Planned expansion:** Boise, ID and Rexburg, ID (soon), plus general expansion requests via website

---

## 1.2 The Strategic Thesis

rydlnk is pursuing a **dual-corridor launch** targeting two complementary but non-competing markets simultaneously:

### Corridor A: Eagle Mountain / Saratoga Springs → Lehi (Tech Corridor)
- **Rider profile:** Tech workers, young families commuting to Silicon Slopes (Lehi, Draper, SLC)
- **Volume:** 5,404 verified workers to Lehi alone (Census LODES 2023), estimated 6,500-7,500+ current after 12-15% annual population growth
- **Pain point:** No direct freeway access. Pioneer Crossing runs at 157% of designed capacity (built for 35,000 vehicles/day, carries 55,000). Mountain View Corridor freeway won't open until 2028.
- **Self-containment:** Eagle Mountain has 25,271 employed residents but only 5,097 local jobs — 93.4% of workers leave every morning
- **Price point:** $6-10/ride (Uber equivalent: $20-30+)
- **Peak times:** AM 7:30-8:30 eastbound, PM 5:00-6:00 westbound
- **Language:** English primary
- **Go-to-market:** Nextdoor, Facebook community groups, Lehi tech employer partnerships, targeted digital

### Corridor B: West Valley City → Salt Lake City (Latino Commuter Corridor)
- **Rider profile:** Service, retail, and healthcare workers. 42.5% of WVC is Latino (58,607 residents).
- **Volume:** 21,776 verified workers commuting WVC → SLC (LODES 2023) — 4x the Eagle Mountain corridor. Estimated ~9,250 of these are Latino commuters.
- **Pain point:** Shift-based schedules (6am, 2pm, 10pm starts) poorly served by UTA bus frequency. Lower car ownership rates. Existing informal carpool networks through family/church that are unreliable and unscalable.
- **Self-containment:** WVC has 66,889 employed residents and 68,774 jobs (+1,885 net) but only 14.6% self-containment — people work everywhere EXCEPT where they live
- **Price point:** $2-4/ride (must beat bus cost, serve price-sensitive shift workers)
- **Peak times:** AM 5:30-6:30 northbound, PM 2:00-3:00 and 10:00-11:00 (shift changes) — STAGGERED from Eagle Mountain, which is an operational advantage
- **Language:** Spanish-first (not a translation afterthought — native experience)
- **Go-to-market:** Spanish radio (La Gran D 102.3 FM, La Ley 1230 AM), Latino churches, tiendas/mercados, community organizations, WhatsApp pilot before full app rollout, cash/prepaid payment option critical

### Why Dual-Launch Works
1. **Non-competing corridors:** Eagle Mountain runs east-west; WVC runs north-south. Different roads, different bottlenecks, different peak times. Drivers don't compete across corridors.
2. **Demographic proof:** If rydlnk only works for tech workers, it's niche. If it works for tech workers AND Latino service workers, it's a platform. Different fundraising story.
3. **Staggered operations:** WVC peak is 5:30-6:30 AM; Eagle Mountain peak is 7:30-8:30 AM. One support team serves both without doubling capacity.
4. **Scaling thesis fork:** Eagle Mountain validates geographic expansion (→ Boise, Rexburg, Arizona). WVC validates demographic expansion (→ Phoenix 32% Latino, Vegas 33%, Denver 23%). Both are defensible.

---

## 1.3 Competitive Landscape

**The market is empty.** No consumer-facing, bilingual, scheduled carpool app exists in the US.

| Competitor | Status | Why They're Not a Threat |
|---|---|---|
| **Waze Carpool** (Google) | **DEAD** — shut down Oct 2022 | Cited post-COVID commute decline. Real failure: one-off matching, no persistent groups, treated carpool as a feature not a product. |
| **Zimride** | **DEAD** — became Lyft | Abandoned carpooling for on-demand ride-hailing. Proved the market exists but chose higher-margin taxi model. |
| **Scoop Commute** | Weakened — acquired by Spacer Technologies (July 2024) | Enterprise-only (1,000+ employee companies). No consumer signup. No Spanish. Not in Utah. App Store reviews cite driver no-shows, declining users. |
| **Uber/Lyft** | Active but different product | On-demand, surge-priced. Daily Uber from Eagle Mtn → Lehi = $800-1,200/mo. rydlnk = $240-400/mo. Different product for different use case. |
| **UTA Vanpool** | Active — actually a partner opportunity | Requires 7-15 riders, volunteer drivers, months to set up. Vanpool ridership grew 15.7% in 2025 (proves demand). rydlnk could feed riders who can't fill a full van. |
| **UTA Rideshare** (utarideshare.com) | Active but negligible | Web-based bulletin board. No app, no matching, no payments. Functionally useless. |
| **BlaBlaCar / Poparide** | Not in US market | Inter-city/long-distance only. Not relevant. |

**rydlnk's moats:**
1. **Network density** — hyperlocal network effects; once you have 50 drivers on a corridor, a new entrant can't match your match rate
2. **Persistent groups** — "same faces, not strangers" creates social switching costs after 2+ weeks
3. **Bilingual-first** — Spanish natively built, not a translation layer. No competitor has this.
4. **Proprietary schedule data** — after 6 months of operations, rydlnk has the most current commuting dataset in Utah, more granular than Census LODES

---

## 1.4 The Latino Market Opportunity

This is a central strategic thesis, not a side market.

**The numbers:**
- ~600,000 Latino Utahns as of 2024 (17% of state population)
- Latinos accounted for ~48% of Utah's total population growth 2023-2024
- In Salt Lake County specifically: Latino growth = 77.4% of total county growth
- Cities with highest Latino concentration overlap directly with highest-volume LODES corridors:
  - West Valley City: 42.5% Latino, sends 21,776 workers to SLC daily
  - Kearns: 42.3% Latino, exports 14,955 net workers
  - Taylorsville: 26.0% Latino, sends 9,030 workers to SLC daily
  - West Jordan: 24.1% Latino, sends 16,166 workers to SLC daily
  - Ogden: 30.6% Latino

**Why this segment is underserved:**
- Lower car ownership rates (quantify with ACS B25044)
- Higher transit dependence nationally, but Utah's transit doesn't serve shift times well
- Existing informal carpool networks through family, church, and social networks — rydlnk formalizes what already exists
- No competing app offers Spanish-first scheduled carpooling

**Estimated Latino commuters on WVC→SLC corridor:** ~15,000+/day (WVC 21,776 × 42.5% + Taylorsville 9,030 × 26% + West Jordan 16,166 × 24%)

---

## 1.5 Key External Relationships

### WFRC (Wasatch Front Regional Council)
- **Contact:** Bert Granberg, Analytics Director (bert.granberg@wfrc.utah.gov)
- **Status:** Responded to our data request on March 6, 2026 (same day)
- **Key intel from Bert:**
  - StreetLight data is licensed and can't be redistributed
  - They have more recent Locus vehicle travel data but with similar distribution restrictions
  - A **TAZ-level O-D dataset** from the beta v10 Travel Demand Model will be available in **early Summer 2026**
  - This v10 dataset is calibrated against Locus data, UDOT counters, 2023 Household Travel Survey, and UTA boarding survey
  - Bert flagged that U of U lower campus jobs were erroneously located in Millcreek in LODES — Census may have fixed this in latest release but worth double-checking
- **Action:** Follow up with Bert in early summer 2026 to request v10 O-D data access. Nurture this relationship — WFRC funds TDM (Transportation Demand Management) alternatives to SOV driving. rydlnk is exactly the kind of project they want to support.

### UDOT
- Applied for PeMS account (March 6, 2026) — pending approval
- AADT and CCS hourly data available via Google Drive folders (free, public)
- PeMS will provide 5-minute interval speed/volume data from 720+ sensors

### UTA
- UTA ridership data available via opendata.gis.utah.gov (public, updated monthly)
- UTA Vanpool is a potential partner, not a competitor
- UTA On Demand microtransit operates in limited SLC zones — check for WVC overlap

---

## 1.6 Documents Already Created

| Document | Type | Contents |
|---|---|---|
| `utah_carpool_market_analysis.html` | Interactive dashboard | 7 tabs: Corridors (with real LODES data), Census Data (5 Chart.js visualizations + full city table), Segments, Latino Market (3 charts + city table + strategy), Sources, Dual-Launch (side-by-side comparison + competitive landscape), Action Plan. rydlnk branded. |
| `rydlnk_competitor_analysis.docx` | Word document | Executive summary, full competitive landscape, comparison matrix, positioning statement, tailwinds, moats, dual-launch strategy, risk/mitigation matrix, data source citations. Pitch-ready. |
| `rydlnk_mutual_nda.docx` | Legal template | Bilateral NDA, covers platform data/algorithms/rider-driver info. 2-year term, 3-year survival, perpetual for trade secrets. Red brackets for fill-in. |
| `rydlnk_driver_agreement.docx` | Legal template | 13-section Driver IC Agreement. Covers IC classification, 75/25 split, vehicle/insurance requirements, background checks, deactivation rights, class action waiver, data consent, confidentiality. Red brackets for fill-in. |
| `utah_commuting_data.py` | Python script | Downloads and processes LODES data for Utah, produces city-to-city commuting matrix Excel + CSV |
| `utah_commuting_report_2023.html` | Data report | Processed LODES results with Chart.js visualizations — uploaded by user, data already verified |

---

# PART 2: DATA INVENTORY

## 2.1 Datasets Available

### Census LODES 2023 (COMPLETED — data processed and verified)
- **Source:** U.S. Census Bureau LEHD, LODES 8.4
- **Files:** `ut_od_main_JT00_2023.csv.gz` (OD flows) + `ut_xwalk.csv.gz` (crosswalk)
- **Download:** `https://lehd.ces.census.gov/data/lodes/LODES8/ut/`
- **Key OD columns:** `h_geocode` (home block), `w_geocode` (work block), `S000` (total jobs), `SA01-SA03` (age), `SE01-SE03` (earnings), `SI01-SI03` (industry)
- **Key crosswalk columns:** `tabblk2020` (block FIPS), `stplcname` (city name), `ctyname` (county)
- **Processing:** Join crosswalk to both h_geocode and w_geocode, clean city names (remove ", UT" and "city/town/CDP"), group by home_city + work_city, sum all columns
- **All geocodes must be read as strings** (preserve leading zeros)
- **Known issues:** Counts jobs not workers; excludes self-employed/military; noise infusion on small counts; U of U/Millcreek misattribution possible

### Processed LODES Key Values (verified)
```
Total worker-commutes: 1,619,040
Unique city-to-city pairs: 27,275
Origin cities: 333 | Destination cities: 328

TOP COMMUTING FLOWS:
SLC → SLC (intra-city):           48,678
St. George → St. George:          28,023
West Valley City → SLC:           21,776
West Jordan → SLC:                16,166
Ogden → Ogden:                    14,656
Provo → Provo:                    12,978
Millcreek → SLC:                  12,150
Sandy → SLC:                      11,267
WVC → WVC:                         9,776
Orem → Orem:                       9,629
Taylorsville → SLC:                 9,030
South Jordan → SLC:                 8,914
Cedar City → Cedar City:            8,772
Logan → Logan:                      8,739
Murray → SLC:                       7,984

KEY CORRIDOR FLOWS:
Orem → Provo:                      7,661
Provo → Orem:                      6,349
Herriman → SLC:                    5,829
Lehi → SLC:                        4,802
Draper → SLC:                      4,437
Spanish Fork → Provo:              3,618
Springville → Provo:               3,387
Saratoga Springs → Lehi:           2,778
Eagle Mountain → Lehi:             2,626
SLC → Lehi (reverse):              1,306
SLC → Provo (reverse):               938
American Fork → SLC:               1,079

CITY SUMMARY (Top 20):
City                | Employed Res. | Jobs     | Live+Work | Net Inflow  | Self-%
Salt Lake City      | 97,320       | 287,221  | 48,678    | +189,901    | 50.0%
West Valley City    | 66,889       | 68,774   | 9,776     | +1,885      | 14.6%
West Jordan         | 65,342       | 39,711   | 6,739     | -25,631     | 10.3%
Sandy               | 48,329       | 51,805   | 6,392     | +3,476      | 13.2%
Orem                | 44,820       | 49,474   | 9,629     | +4,654      | 21.5%
Lehi                | 42,986       | 49,428   | 7,648     | +6,442      | 17.8%
St. George          | 42,156       | 56,828   | 28,023    | +14,672     | 66.5%
Provo               | 41,409       | 62,291   | 12,978    | +20,882     | 31.3%
Ogden               | 41,290       | 62,916   | 14,656    | +21,626     | 35.5%
South Jordan        | 41,093       | 35,731   | 4,290     | -5,362      | 10.4%
Layton              | 37,883       | 30,767   | 5,721     | -7,116      | 15.1%
Millcreek           | 32,583       | 26,981   | 2,358     | -5,602      | 7.2%
Taylorsville        | 30,806       | 20,507   | 1,652     | -10,299     | 5.4%
Herriman            | 30,218       | 7,339    | 1,565     | -22,879     | 5.2%
Murray              | 26,990       | 46,398   | 3,102     | +19,408     | 11.5%
Eagle Mountain      | 25,271       | 5,097    | 1,678     | -20,174     | 6.6%
Draper              | 24,480       | 48,373   | 3,386     | +23,893     | 13.8%
Logan               | 24,397       | 29,319   | 8,739     | +4,922      | 35.8%
Riverton            | 24,327       | 13,456   | 1,706     | -10,871     | 7.0%

NET JOB IMPORTERS (top 10): SLC +189,901 | Draper +23,893 | Ogden +21,626 | South Salt Lake +21,080 | Provo +20,882 | Murray +19,408 | St. George +14,672 | Lindon +10,092 | American Fork +9,687 | Park City +9,522

NET JOB EXPORTERS (top 10): West Jordan -25,631 | Herriman -22,879 | Eagle Mountain -20,174 | Unincorporated -16,568 | Saratoga Springs -15,197 | Kearns -14,955 | Syracuse -11,092 | Tooele -11,080 | Riverton -10,871 | Taylorsville -10,299
```

### ACS Commuting Data (via Census API)
- **1-year (2024, cities 65K+):** `https://api.census.gov/data/2024/acs/acs1/subject?get=group(S0801)&for=place:*&in=state:49`
- **5-year (2023, all cities):** `https://api.census.gov/data/2023/acs/acs5/subject?get=group(S0801)&ucgid=pseudo(0500000US49035$0600000)`
- **Key tables and what they provide:**
  - `S0801` — mode split (drove alone, carpooled, transit, WFH), mean travel time
  - `B08301` — detailed transportation modes
  - `B08303` — travel time distribution by brackets
  - `B08007` — place of work by county (% leaving their county)
  - `B25044` — vehicles available per household (critical for Latino market analysis)
- **State FIPS:** Utah = 49
- **County FIPS:** Salt Lake = 49035, Utah = 49049, Davis = 49011, Weber = 49057
- **R package:** `tidycensus` — example:
```r
library(tidycensus)
commuting <- get_acs(geography = "place", state = "UT", table = "S0801", year = 2024, survey = "acs1")
vehicles <- get_acs(geography = "place", state = "UT", table = "B25044", year = 2023, survey = "acs5")
```
- **Key S0801 variables:** S0801_C01_001 (total workers), S0801_C01_003 (drove alone), S0801_C01_004 (carpooled), S0801_C01_009 (public transit), S0801_C01_011 (WFH), S0801_C01_046 (mean travel time)

### UDOT AADT (Annual Average Daily Traffic)
- **Google Drive:** `https://drive.google.com/drive/folders/12viSRNxzX25uKvS2I1tO0m9-42dRkTZo`
- **Format:** Spreadsheets by road segment
- **Target segments:** I-15 Lehi↔Point of the Mountain, Pioneer Crossing (SR-145), 2100 North Lehi, Mountain View Corridor, I-15 through SLC (3300 S to 600 N), Bangerter Hwy near WVC, Redwood Road WVC/Taylorsville, SR-201

### UDOT CCS Hourly (Continuous Count Stations)
- **Google Drive:** `https://drive.google.com/drive/folders/1ZYy-WkICLOp1482vwEbTc5UvLItbWs4y`
- **Format:** Google Sheets, hourly volumes by lane, 1990-present, updated within 6 weeks after each month
- **Use:** Hour-by-hour demand curves, peak window identification, directional splits, day-of-week patterns

### UDOT PeMS (Performance Measurement System)
- **URL:** `https://udot.iteris-pems.com`
- **Status:** Account application submitted March 6, 2026 — pending
- **Format:** 5-minute interval speed/volume/classification data from 720+ sensors
- **Use:** Real-time congestion analysis, speed degradation curves, algorithm input for matching time windows

### UTA Routes and Ridership
- **URL:** `https://opendata.gis.utah.gov/datasets/utah::uta-routes-and-most-recent-ridership/about`
- **Last data update:** February 10, 2026
- **Format:** Feature Layer (download CSV, GeoJSON, or Shapefile)
- **Variables:** Route Number, Route Name, Route Type (bus/TRAX/FrontRunner/S-Line/Streetcar), Frequency (minutes), Average Weekday Ridership (AvgBrd), Cities served
- **Updated:** Routes 3x/year (April, August, December). Ridership monthly after the 10th.
- **Also available:** UTA On Demand zones (SLC Westside), FrontRunner centerline

### Latino Demographics (manually compiled)
```
City                | Latino Pop | % Latino | Workers→SLC | Net Export
West Valley City    | 58,607     | 42.5%    | 21,776      | +1,885
Kearns (uninc.)     | ~11,000    | 42.3%    | (uninc.)    | -14,955
West Jordan         | 28,052     | 24.1%    | 16,166      | -25,631
Ogden               | 26,568     | 30.6%    | (self-cont) | +21,626
Taylorsville        | 15,357     | 26.0%    | 9,030       | -10,299
South Salt Lake     | ~7,520     | 28.6%    | (to SLC)    | +21,080
Salt Lake City      | ~28,800    | 14.8%    | 48,678*     | +189,901
Magna (uninc.)      | ~9,100     | 34.4%    | (uninc.)    | —
Midvale             | ~8,500     | 24.5%    | —           | —

State: ~600,000 Latino (17% of 3.5M). Growth: ~48% of UT population growth 2023-2024.
Salt Lake County: Latino growth = 77.4% of total county growth.
Sources: Kem C. Gardner Policy Institute (Jul 2024), Census 2024 Population Estimates, HomeSnacks/Census 2020+
```

### BLS QCEW
- **URL:** `https://data.bls.gov/cew/apps/data_views/data_views.htm#tab=Tables`
- **Latest:** Q1 2025 county data; Q2 2025 in database
- **Use:** County employment growth rates to scale LODES 2023 forward

### WFRC v10 Travel Demand Model (FUTURE — early Summer 2026)
- **Contact:** Bert Granberg, Analytics Director (bert.granberg@wfrc.utah.gov)
- **Format:** TAZ-level O-D dataset calibrated against Locus, UDOT counters, 2023 HH Travel Survey, UTA boarding
- **Action:** Follow up early summer 2026

---

# PART 3: RESEARCH QUESTIONS

These are the questions the analyses are designed to answer:

1. **How concentrated are Utah's commuting flows?** Does a corridor-based strategy make sense, or are flows too dispersed? (Analysis 1.1)
2. **What types of cities does rydlnk serve best?** Can we define a "rydlnk market" profile? (Analysis 1.2)
3. **Where are the transit deserts?** Which cities have high commuter outflow but little/no transit? (Analysis 1.3)
4. **How big is the realistic market on each corridor?** What's the TAM after filtering out WFH, existing carpoolers, and transit users? (Analysis 2.1)
5. **When exactly do people commute on our corridors?** What are the optimal matching windows? (Analysis 2.2)
6. **How much have flows grown since 2023?** What are current estimated volumes? (Analysis 2.3)
7. **Does the Latino market have structurally different transportation patterns?** Is the underserved thesis statistically supported? (Analyses 2.4, 4.3)
8. **Which corridors score highest across multiple criteria?** Is our corridor selection robust? (Analyses 3.1, 3.2)
9. **Are target corridors statistically different from non-targets?** Can we prove they're not just arbitrarily selected? (Analysis 4.1)
10. **What city characteristics predict high commuter outflow?** Can we build a formula for identifying new markets? (Analysis 4.2)
11. **What's the revenue-maximizing price for each corridor?** (Analysis 5.1)
12. **What's realistic year-1 revenue under uncertainty?** (Analysis 5.2)

---

# PART 4: ANALYSIS PLAN

## PHASE 1: Descriptive & Exploratory (Week 1)

### Analysis 1.1 — Commuting Flow Distribution
**Purpose:** Characterize concentration of flows; validate corridor-based strategy.
**Tool:** R
**Input:** LODES city-to-city processed flows (utah_commuting_flows_2023.csv)
**Compute:** Lorenz curve, Gini coefficient, Pareto analysis (top 50/100/500 pairs as % of total), flow size histogram (log scale)
```r
library(tidyverse)
library(ineq)
flows <- read_csv("utah_commuting_flows_2023.csv")
ranked <- flows %>% arrange(desc(workers)) %>%
  mutate(cum_workers = cumsum(workers), cum_pct = cum_workers / sum(workers) * 100, rank = row_number())
gini_coef <- Gini(flows$workers)
# Pareto: top 50, 100, 500 pairs
top_n_pct <- function(n) ranked %>% filter(rank <= n) %>% pull(cum_pct) %>% max()
cat(sprintf("Top 50: %.1f%% | Top 100: %.1f%% | Top 500: %.1f%% | Gini: %.3f\n",
    top_n_pct(50), top_n_pct(100), top_n_pct(500), gini_coef))
# Lorenz curve plot
ggplot(ranked, aes(x = rank/max(rank)*100, y = cum_pct)) +
  geom_line(color="#ef4444", linewidth=1.2) +
  geom_abline(slope=1, intercept=0, linetype="dashed", color="gray60") +
  labs(title="Concentration of Utah Commuting Flows",
       subtitle=sprintf("Gini=%.3f", gini_coef),
       x="Cumulative % of City Pairs", y="Cumulative % of Commuters") +
  theme_minimal()
```
**Expected:** Gini > 0.8, top 100 pairs = 60-70% of all commuters → corridor strategy is correct.

### Analysis 1.2 — City Typology (Cluster Analysis)
**Purpose:** Classify cities into commuting archetypes; identify which archetype rydlnk targets.
**Tool:** R (factoextra) or JAMOVI
**Input:** LODES city summary merged with ACS variables
**Variables:** jobs_to_residents_ratio, self_containment_pct, pct_drive_alone, mean_commute_time, pct_latino, vehicles_per_hh
**Method:** Scale variables → silhouette method for optimal k → k-means (expect k=4-6) → PCA visualization → cluster profiling
```r
library(factoextra)
city_scaled <- city_data %>% select(jobs_to_residents_ratio, self_containment_pct, pct_drive_alone, mean_commute_time, pct_latino, vehicles_per_hh) %>% scale()
fviz_nbclust(city_scaled, kmeans, method="silhouette")
set.seed(42)
km <- kmeans(city_scaled, centers=5, nstart=25)
fviz_cluster(km, data=city_scaled, palette="Set2", ggtheme=theme_minimal())
city_data %>% mutate(cluster=as.factor(km$cluster)) %>% group_by(cluster) %>%
  summarise(across(c(total_employed_residents, jobs_to_residents_ratio, self_containment_pct, pct_drive_alone, pct_latino, mean_commute_time), mean))
```
**Expected clusters:** Job Centers (SLC, Provo, Ogden), Balanced Suburbs (Orem, Lehi), Anglo Bedrooms (Herriman, Eagle Mtn, Riverton), Latino Bedrooms (WVC, Taylorsville, Kearns), Isolated (St. George, Logan). **rydlnk targets clusters 3 and 4.**

### Analysis 1.3 — Transit Gap Identification
**Purpose:** Quantify unmet transit demand per city.
**Tool:** R
**Input:** LODES outbound commuters + UTA ridership by route/city
**Method:** Aggregate UTA boardings by city → merge with LODES commute_out → transit_gap = commute_out - transit_boardings → rank cities
```r
transit_by_city <- uta %>% group_by(city) %>%
  summarise(n_routes=n_distinct(route_number), total_boardings=sum(avg_weekday_ridership, na.rm=T),
            avg_freq=mean(frequency_min, na.rm=T), has_rail=any(route_type %in% c("FrontRunner","TRAX")))
gap <- city_summary %>% left_join(transit_by_city, by="city") %>%
  mutate(n_routes=replace_na(n_routes,0), total_boardings=replace_na(total_boardings,0),
         transit_gap=commute_out - total_boardings, transit_gap=pmax(transit_gap,0))
```
**Expected:** Eagle Mountain ≈ 0 transit routes, Saratoga Springs ≈ 0-1, WVC has bus routes but poor frequency relative to 21,776 daily outflow.

---

## PHASE 2: Market Sizing & Demand Estimation (Week 2)

### Analysis 2.1 — TAM by Corridor
**Purpose:** Estimate realistic rider counts per corridor.
**Tool:** Python
**Input:** LODES flows + ACS mode split + QCEW growth rates
**Method:** For each corridor: LODES flow × growth adjustment → current_est → × pct_drive_alone → TAM → × conversion rates (1%, 3%, 5%) → daily riders
```python
import pandas as pd
corridors = {
    "Eagle Mtn/Saratoga → Lehi": {"lodes": 5404, "growth": 1.08, "drive_alone": 0.85},
    "WVC → SLC": {"lodes": 21776, "growth": 1.05, "drive_alone": 0.80},
    "Orem ↔ Provo": {"lodes": 14010, "growth": 1.06, "drive_alone": 0.78},
}
for name, c in corridors.items():
    tam = c["lodes"] * c["growth"] * c["drive_alone"]
    for pct in [0.01, 0.03, 0.05]:
        print(f"{name} @ {pct:.0%}: {tam*pct:.0f} daily riders")
```
**Output:** TAM funnel table, waterfall chart

### Analysis 2.2 — Hourly Demand Curves
**Purpose:** Identify peak commute windows for matching algorithm.
**Tool:** Python
**Input:** CCS hourly data or PeMS 5-minute data
**Method:** Average weekday hourly profile by direction → find_peaks → identify AM/PM windows
**Output:** Traffic profile charts per corridor with peak hours annotated

### Analysis 2.3 — Growth Projection
**Purpose:** Scale LODES 2023 to current estimates.
**Tool:** R or Python
**Input:** QCEW county employment 2023 vs 2025
**Method:** Growth rate = (employment_2025 - employment_2023) / employment_2023 → apply to LODES flows by destination county
**Citation format:** "LODES 2023 baseline, growth-adjusted using BLS QCEW county employment change 2023-Q1 2025"

### Analysis 2.4 — Latino Vehicle Ownership
**Purpose:** Quantify car-access gap in Latino communities.
**Tool:** R with tidycensus
**Input:** ACS B25044 (vehicles per HH) by city
**Method:** % zero-vehicle households per city → correlate with % Latino → scatter plot
```r
vehicles <- get_acs(geography="place", state="UT", table="B25044", year=2023, survey="acs5")
# Compute zero-vehicle % per city, merge with Latino % data
```
**Expected:** WVC, Kearns, South Salt Lake have higher zero-vehicle rates → supports Latino market thesis

---

## PHASE 3: Corridor Scoring & Prioritization (Weeks 2-3)

### Analysis 3.1 — Multi-Criteria Scoring
**Purpose:** Objectively rank all potential corridors.
**Tool:** R or JAMOVI
**Variables (each normalized 0-100):**
| Variable | Weight | Direction |
|---|---|---|
| commuter_volume | 0.20 | Higher = better |
| congestion_severity | 0.15 | Higher = better |
| transit_gap_score | 0.15 | Higher = better |
| inverse_self_containment | 0.10 | Higher = better |
| population_growth_rate | 0.10 | Higher = better |
| pct_latino | 0.10 | Higher = better |
| revenue_potential | 0.10 | Higher = better |
| pct_drive_alone | 0.10 | Higher = better |

```r
normalize <- function(x) (x-min(x,na.rm=T))/(max(x,na.rm=T)-min(x,na.rm=T))*100
weights <- c(commuter_volume=.20, congestion=.15, transit_gap=.15, inv_self_cont=.10,
             pop_growth=.10, pct_latino=.10, revenue=.10, drive_alone=.10)
scored <- city_data %>% mutate(across(names(weights), normalize)) %>%
  mutate(score = rowSums(across(names(weights)) * weights[col(across(names(weights)))])) %>%
  arrange(desc(score))
```
**Output:** Ranked opportunity table for all cities/corridors

### Analysis 3.2 — Sensitivity Analysis
**Purpose:** Test ranking robustness across strategic priorities.
**Method:** Re-run 3.1 with 5 weight scenarios: Balanced, Volume-weighted, Revenue-weighted, Equity-weighted, Growth-weighted
**Output:** Heat map of city ranks across scenarios
**Key test:** Do Eagle Mountain and WVC rank top-5 across all scenarios?

---

## PHASE 4: Statistical Testing (Week 3)

### Analysis 4.1 — Bayesian Corridor Comparisons
**Purpose:** Test if target corridors are statistically different from others.
**Tool:** JASP
**Method:** Binary grouping (target=1, other=0) → independent samples t-tests + Bayesian t-tests on: commuter_volume, self_containment_pct, transit_gap, pct_drive_alone
**Report:** Cohen's d, BF₁₀ (>10 = strong evidence, 3-10 = moderate, <1 = evidence for null)
**JASP:** T-Tests → Independent Samples → Group=target → DVs=[variables] → check Bayes factor + Effect size

### Analysis 4.2 — Regression: Predictors of Commuter Outflow
**Purpose:** Build a market identification formula.
**Tool:** JAMOVI or R
**DV:** commute_out
**IVs:** log(population), jobs_to_residents_ratio, pct_latino, vehicles_per_hh, distance_to_slc, n_transit_routes, mean_commute_time
```r
model <- lm(commute_out ~ log(total_population) + jobs_to_residents_ratio + pct_latino +
            vehicles_per_hh + distance_to_slc + n_transit_routes + mean_commute_time, data=city_data)
summary(model)
library(performance); check_model(model); check_collinearity(model) # VIF < 5
```
**Output:** Regression table (B, SE, β, t, p, VIF), R², assumption diagnostics
**Use:** If pct_latino + low vehicles + low self-containment predicts outflow → that's the formula for new markets

### Analysis 4.3 — Latino vs Non-Latino City Comparisons
**Purpose:** Statistically test whether high-Latino cities have different commuting patterns.
**Tool:** JASP
**Method:** Split cities: High Latino (>25%) vs Low Latino (<10%) → Mann-Whitney U or Bayesian t-tests on: drive_alone%, carpool%, transit%, commute_time, vehicles_per_hh, self_containment
**Expected:** High-Latino cities have higher carpool rates, lower vehicle ownership, lower self-containment → supports underserved thesis

---

## PHASE 5: Pricing & Revenue (Weeks 3-4)

### Analysis 5.1 — Price Optimization
**Purpose:** Find revenue-maximizing price per corridor.
**Tool:** Python
**Method:** Log-linear demand model: riders = base × exp(elasticity × price) → revenue = riders × price × 0.25 → optimize
**Note:** Elasticity values are placeholder estimates until pilot data is available. Eagle Mountain elasticity ≈ -0.15 (less sensitive), WVC ≈ -0.25 (more sensitive).

### Analysis 5.2 — Monte Carlo Revenue Simulation
**Purpose:** Probabilistic year-1 revenue projections.
**Tool:** Python (10,000 simulations)
**Input distributions:** daily_rides (triangular), avg_fare (normal), driver_show_rate (beta), monthly_growth (normal)
**Output:** Revenue probability distributions with median, 10th/90th percentiles, P(>$100K), P(>$250K) for each corridor and combined

---

# PART 5: OUTPUT SPECIFICATIONS

## Expected Output Files
| File | Analysis | Format |
|---|---|---|
| flow_distribution.png | 1.1 | Lorenz curve |
| flow_histogram.png | 1.1 | Flow size distribution |
| city_clusters.png | 1.2 | PCA cluster visualization |
| cluster_profiles.csv | 1.2 | Cluster means |
| transit_gap_scores.csv | 1.3 | Per-city gap ranking |
| tam_funnels.csv | 2.1 | TAM by corridor/scenario |
| traffic_profiles.png | 2.2 | Hourly demand curves |
| growth_projections.csv | 2.3 | LODES adjusted to 2025 |
| vehicle_ownership.csv | 2.4 | Vehicles per HH by city |
| corridor_scores.csv | 3.1 | Ranked opportunity scores |
| sensitivity_heatmap.png | 3.2 | Ranking stability |
| corridor_ttests.csv | 4.1 | Bayesian t-test results |
| outflow_regression.csv | 4.2 | Regression output |
| latino_comparison.csv | 4.3 | High vs low Latino comparisons |
| price_optimization_*.png | 5.1 | Price-revenue curves |
| monte_carlo_revenue.png | 5.2 | Revenue distributions |
| revenue_summary.csv | 5.2 | Percentile revenue estimates |

## Reporting Standards
- APA 7th edition for all statistical results
- t-tests: t(df) = X.XX, p = .XXX, d = X.XX, BF₁₀ = X.XX
- Regression: β = X.XX, SE = X.XX, t(df) = X.XX, p = .XXX, 95% CI [X.XX, X.XX]
- All p-values exact unless p < .001
- Effect sizes always reported alongside significance tests
- Figures: titled, labeled axes, legends, saved at 150+ DPI

---

# PART 6: DATA QUALITY NOTES

- LODES counts jobs, not unique workers (2 jobs = counted twice)
- LODES excludes self-employed, military, some agricultural workers
- LODES has 2-year lag (2023 data released Dec 2025)
- Census noise infusion: small counts (<50) may have ±20-30% error
- ACS estimates have margins of error; check MOE before citing small-city figures
- AADT is annual average (no seasonal/day-of-week variation)
- CCS is actual counts but only at fixed station locations
- Latino population estimates combine multiple sources; approximate for unincorporated areas
- QCEW growth-adjusted projections are estimates, not observed counts
- U of U lower campus jobs may be mislocated in Millcreek (flagged by WFRC, March 2026)
- Price elasticity in Analysis 5.1 is placeholder — replace with pilot data
- Monte Carlo simulation parameters are estimated — calibrate after first month of operations

---

*Document version: 1.0 | Created: March 6, 2026 | For use with Claude Code, R, Python, JASP, JAMOVI*
*Company: rydlnk LLC | Website: rydlnk.com | Contact: hello@rydlnk.com*
