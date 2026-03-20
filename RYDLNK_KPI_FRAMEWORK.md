# rydlnk — KPI & Data Collection Framework
## What to Track, How to Track It, and Why It Matters

**Last Updated:** March 6, 2026
**Stack:** Next.js (React) | Auto-matching algorithm | Stripe | Small team (2-3)
**Stage:** Pre-revenue, collecting signups, preparing for pilot + live rides

---

# 1. RECOMMENDED TOOL STACK

Before defining KPIs, here's what to actually install and why. Optimized for a bootstrapping Next.js team of 2-3.

## Analytics Layer
| Tool | Purpose | Cost | Why This One |
|---|---|---|---|
| **Mixpanel** (free tier) | Product analytics — funnels, retention, user journeys | Free up to 20M events/mo | Better than GA for product events. Tracks user-level behavior, not just pageviews. Free tier is generous enough for first 10K users. |
| **Google Analytics 4** | Website/marketing analytics — traffic sources, landing pages, conversions | Free | Keep this for marketing attribution only. Don't try to use it for product analytics — it's not built for that. |
| **PostHog** (alternative to Mixpanel) | Open-source product analytics, session replay, feature flags | Free self-hosted or free cloud tier | If you prefer open-source and want session recordings. Can replace both Mixpanel and Hotjar. |

## Database
| Tool | Purpose | Cost | Why This One |
|---|---|---|---|
| **Supabase** | PostgreSQL database + auth + real-time + storage | Free tier generous | Best fit for Next.js. PostgreSQL means you can run SQL analytics directly. Built-in auth handles rider/driver accounts. Real-time subscriptions for ride status updates. Row-level security for multi-tenant data. |
| **Alternative: Firebase** | NoSQL database + auth | Free tier | Easier to start with but harder to run SQL analytics later. If you go Firebase, plan to export to BigQuery for analysis. |

## Payments
| Tool | Purpose | Cost | Why This One |
|---|---|---|---|
| **Stripe Connect** | Marketplace payments — collect from riders, pay drivers | 2.9% + $0.30 per transaction | Built for marketplaces. Handles the split (you take 25%, driver gets 75%) automatically. Handles 1099 reporting for drivers. Supports ACH for lower fees on larger payouts. |

## Monitoring & Alerts
| Tool | Purpose | Cost |
|---|---|---|
| **Sentry** (free tier) | Error tracking, crash reporting | Free up to 5K events/mo |
| **Uptime Robot** | Uptime monitoring, alerts when site/API goes down | Free for 50 monitors |

## Data Export / Analysis
| Tool | Purpose | Notes |
|---|---|---|
| **Supabase SQL** | Direct queries on your production data | Run analysis queries without a separate warehouse |
| **Export to CSV → R/Python/JASP** | Statistical analysis per your analysis plan | Pull data via Supabase API or direct SQL, analyze in R/Python |
| **Metabase** (optional, later) | Self-hosted dashboards connected to Supabase | Free open-source. Set up when you need a live dashboard. |

---

# 2. EVENT TAXONOMY

Every meaningful user action should fire an event. These are the events your app should track from day one. Organized by user journey stage.

## Naming Convention
Use `object.action` format: `signup.started`, `ride.requested`, `match.created`. Lowercase, dot-separated. Consistent naming prevents analytics chaos later.

## Pre-Ride Events (Website + Signup Flow)

| Event Name | Trigger | Properties | Why Track It |
|---|---|---|---|
| `page.viewed` | Any page load | `page_url`, `referrer`, `utm_source`, `utm_medium`, `utm_campaign`, `language` (en/es) | Traffic sources, marketing attribution, language preference |
| `calculator.used` | User submits savings calculator | `pickup_location`, `dropoff_location`, `estimated_savings`, `role` (rider/driver), `language` | Which corridors have demand before launch. What routes people are searching. |
| `signup.started` | User begins early access form | `role` (rider/driver/both), `language` | Top-of-funnel volume |
| `signup.completed` | User submits early access form | `role`, `zip_code`, `phone_country_code`, `language`, `referral_source` | Conversion rate. ZIP codes tell you WHERE demand is clustering. Country code identifies potential Latino market users (+52 = Mexico). |
| `signup.verified` | User confirms via SMS | `role`, `zip_code`, `time_to_verify` (seconds) | SMS delivery quality, drop-off in verification |
| `waitlist.position` | User sees their waitlist position | `position`, `corridor` (auto-assign based on ZIP) | Demand by corridor |

## Onboarding Events (After Account Creation)

| Event Name | Trigger | Properties | Why Track It |
|---|---|---|---|
| `profile.created` | User completes profile | `role`, `language`, `has_photo`, `city`, `zip_code` | Profile completion rate |
| `schedule.set` | User sets commute schedule | `pickup_lat`, `pickup_lng`, `pickup_city`, `dropoff_lat`, `dropoff_lng`, `dropoff_city`, `depart_time`, `arrive_by_time`, `days_of_week` (array), `is_flexible` (bool) | THIS IS YOUR MOST VALUABLE DATA. Every schedule set is a demand signal with exact origin, destination, and time. |
| `vehicle.added` | Driver adds vehicle info | `year`, `make`, `model`, `color`, `seats_available`, `passes_requirements` (bool) | Vehicle supply quality |
| `payment.method_added` | User adds payment method | `method_type` (card/ach/cash), `role` | Payment method distribution — critical for WVC cash option |
| `background_check.initiated` | Driver starts background check | `provider`, `driver_id` | Driver onboarding funnel |
| `background_check.completed` | Background check result received | `result` (pass/fail/pending), `time_to_complete` (hours) | Onboarding friction, pass rate |
| `driver.activated` | Driver approved and ready for matching | `city`, `corridor`, `time_from_signup` (days) | Driver supply pipeline speed |

## Matching & Ride Events (Core Product)

| Event Name | Trigger | Properties | Why Track It |
|---|---|---|---|
| `match.attempted` | Algorithm runs matching for a user | `rider_id`, `corridor`, `time_window`, `n_potential_drivers`, `day_of_week` | Match supply — how many drivers are available per request |
| `match.created` | Successful match made | `rider_id`, `driver_id`, `corridor`, `pickup_city`, `dropoff_city`, `estimated_distance_mi`, `estimated_time_min`, `fare_estimate`, `n_riders_in_group`, `match_type` (new_group/existing_group), `depart_time` | Core matching quality. Match rate = match.created / match.attempted |
| `match.failed` | No match found | `rider_id`, `corridor`, `time_window`, `reason` (no_drivers/too_far/time_mismatch), `n_potential_drivers` | WHY matches fail — directly informs where you need more drivers |
| `ride.confirmed` | Both rider and driver confirm | `match_id`, `corridor`, `depart_time`, `n_riders` | Confirmation rate after match |
| `ride.started` | Driver begins ride (GPS trigger or manual) | `match_id`, `actual_depart_time`, `pickup_lat`, `pickup_lng`, `n_riders_aboard` | Actual vs scheduled departure (punctuality) |
| `ride.completed` | Ride ends (GPS trigger or manual) | `match_id`, `actual_arrive_time`, `actual_distance_mi`, `actual_duration_min`, `dropoff_lat`, `dropoff_lng`, `route_polyline` (optional) | Actual trip data — feeds back into algorithm and pricing |
| `ride.cancelled` | Either party cancels | `match_id`, `cancelled_by` (rider/driver), `reason`, `time_before_departure` (minutes), `penalty_applied` (bool) | Cancellation patterns — which side is unreliable |
| `ride.no_show` | Rider or driver doesn't appear | `match_id`, `no_show_by` (rider/driver), `time_waited` (minutes) | Reliability metric — kills retention if unaddressed |
| `ride.rated` | Post-ride rating submitted | `match_id`, `rated_by` (rider/driver), `rating` (1-5), `tags` (optional: punctual/friendly/clean_car/etc), `comment` (optional) | Quality signal, trust building |

## Payment Events

| Event Name | Trigger | Properties | Why Track It |
|---|---|---|---|
| `payment.charged` | Rider charged for ride | `match_id`, `rider_id`, `amount`, `currency`, `method` (card/ach/cash), `stripe_payment_id` | Revenue tracking |
| `payment.failed` | Charge fails | `rider_id`, `reason`, `method`, `retry_count` | Payment failure rate — especially important for prepaid/cash segment |
| `payout.initiated` | Driver payout triggered | `driver_id`, `amount`, `period` (daily/weekly), `n_rides_in_period`, `stripe_transfer_id` | Driver payment reliability |
| `payout.completed` | Driver receives funds | `driver_id`, `amount`, `time_to_complete` (hours) | Payout speed — drivers care about this |
| `payout.failed` | Payout fails | `driver_id`, `reason` | Driver payment issues — address immediately |

## Engagement & Retention Events

| Event Name | Trigger | Properties | Why Track It |
|---|---|---|---|
| `app.opened` | User opens app/site | `user_id`, `role`, `days_since_signup`, `days_since_last_ride`, `platform` (web/ios/android) | DAU/WAU/MAU, engagement patterns |
| `notification.sent` | Push/SMS notification sent | `user_id`, `type` (match_found/ride_reminder/promo/etc), `channel` (push/sms/email) | Notification volume |
| `notification.opened` | User opens notification | `user_id`, `type`, `channel`, `time_to_open` (seconds) | Notification effectiveness |
| `referral.sent` | User shares referral link | `user_id`, `channel` (sms/whatsapp/email/other), `corridor` | Viral coefficient input |
| `referral.converted` | Referred user signs up | `referrer_id`, `new_user_id`, `corridor` | Viral coefficient, word-of-mouth tracking |
| `feedback.submitted` | User submits feedback | `user_id`, `type` (bug/suggestion/complaint), `text`, `ride_id` (if applicable) | Product issues, feature requests |
| `churn.risk_detected` | User hasn't opened app in X days | `user_id`, `role`, `days_inactive`, `last_ride_date`, `total_rides` | Automated re-engagement trigger |

## Group Events (Persistent Carpool Groups — rydlnk's differentiator)

| Event Name | Trigger | Properties | Why Track It |
|---|---|---|---|
| `group.formed` | Persistent group created from repeated matches | `group_id`, `driver_id`, `rider_ids` (array), `corridor`, `avg_depart_time`, `days_of_week` | Group formation rate — this is rydlnk's core value prop |
| `group.ride_completed` | Group completes a ride together | `group_id`, `ride_number_for_group`, `all_members_present` (bool) | Group consistency |
| `group.member_added` | New rider joins existing group | `group_id`, `new_rider_id`, `group_size_after` | Group growth |
| `group.member_left` | Rider leaves group | `group_id`, `rider_id`, `reason`, `rides_completed_in_group` | Group churn — why do people leave? |
| `group.dissolved` | Group falls below minimum | `group_id`, `reason`, `lifetime_rides`, `lifetime_days` | Group mortality rate |

---

# 3. KPI DEFINITIONS BY STAGE

## Stage 1: Pre-Launch (NOW — collecting signups)

These are the metrics that matter before a single ride happens.

| KPI | Formula | Target | Why |
|---|---|---|---|
| **Signup Rate** | signups / unique visitors | 5-10% | Is the landing page converting? |
| **Signups by Corridor** | signups where ZIP ∈ Eagle Mountain area vs WVC area | Track ratio | Which corridor has more organic demand? |
| **Rider:Driver Ratio** | riders / drivers in signup pool | Track (ideal: 3:1 to 4:1) | Do you have enough supply? Most marketplaces are supply-constrained. |
| **Language Split** | signups with language=es / total signups | Track | Is the bilingual strategy generating Latino signups? |
| **Calculator Usage Rate** | calculator.used / page.viewed (homepage) | 15-25% | Are people engaging with the value prop? |
| **Top Searched Routes** | Rank pickup→dropoff pairs from calculator.used events | Top 10 list | Demand signals before launch — validates corridor selection |
| **Signup-to-Verified Rate** | signup.verified / signup.completed | 70%+ | SMS verification friction |
| **ZIP Code Heatmap** | Map of signup ZIP codes | Visual | Where is demand clustering? Does it match your corridor thesis? |
| **Cost per Signup** | Ad spend / signups (if running ads) | Track | Marketing efficiency |
| **Daily Signup Velocity** | New signups per day (7-day rolling avg) | Growing week over week | Momentum indicator |

## Stage 2: Pilot (First 30-90 days of rides)

These are survival metrics. If these are red, nothing else matters.

### North Star Metric
**Weekly Rides per Active User** — this single metric captures whether people are actually using rydlnk as a daily commute tool. Target: 3+ rides/week for active users (meaning they ride most workdays).

### Supply Metrics (Driver Side)
| KPI | Formula | Target | Why |
|---|---|---|---|
| **Active Drivers** | Drivers with ≥1 ride in last 7 days | Growing weekly | Supply health |
| **Driver Activation Rate** | driver.activated / signup.completed (drivers) | 40-60% | How many signups become real drivers |
| **Driver Utilization** | Rides driven / available time slots | 50%+ | Are drivers getting enough rides to stay engaged? |
| **Driver Retention (Week 4)** | Drivers active in week 4 / drivers active in week 1 | 50%+ | If drivers churn after 3 weeks, you have a supply crisis |
| **Driver Earnings per Hour** | Total driver earnings / total driver hours | Track vs. minimum wage | Drivers must earn enough to justify participation |
| **Avg Riders per Trip** | Total rider-trips / total driver-trips | 2.0+ (ideally 2.5-3.0) | Revenue per trip depends on this. Below 2.0 the economics don't work. |

### Demand Metrics (Rider Side)
| KPI | Formula | Target | Why |
|---|---|---|---|
| **Active Riders** | Riders with ≥1 ride in last 7 days | Growing weekly | Demand health |
| **Rider Activation Rate** | First ride / signup.completed (riders) | 30-50% | How many signups actually take a first ride |
| **Match Rate** | match.created / match.attempted | 80%+ | Below 70% means too few drivers — riders will churn |
| **Rider Retention (Week 4)** | Riders active in week 4 / riders active in week 1 | 40%+ | THE metric that determines if rydlnk works as a daily commute tool |
| **Rides per Rider per Week** | Total rides / active riders / weeks | 3+ for "habit" users | Are people actually commuting with rydlnk or just trying it once? |
| **Time to First Ride** | Days from signup to first ride | <7 days | Long gap = high drop-off risk |

### Matching Quality Metrics
| KPI | Formula | Target | Why |
|---|---|---|---|
| **Match Rate** | match.created / match.attempted | 80%+ | Core product metric |
| **Match-to-Ride Conversion** | ride.completed / match.created | 85%+ | Matches that actually happen |
| **On-Time Rate** | Rides where \|actual_depart - scheduled_depart\| < 10 min / total rides | 90%+ | Reliability is rydlnk's core promise |
| **Cancellation Rate** | ride.cancelled / ride.confirmed | <10% | High cancellations = unreliable product |
| **No-Show Rate** | ride.no_show / ride.confirmed | <5% | Kills trust faster than anything |
| **Avg Wait Time** | Avg minutes from scheduled pickup to actual pickup | <8 minutes | Rider experience |
| **Detour Factor** | actual_distance / direct_distance for rider | <1.3x | Riders don't want 30% longer routes to pick up others |

### Financial Metrics
| KPI | Formula | Target | Why |
|---|---|---|---|
| **Gross Ride Revenue** | Sum of all rider payments | Track weekly | Top-line growth |
| **Platform Revenue** | Gross revenue × 25% | Track weekly | What rydlnk actually earns |
| **Avg Fare per Ride** | Gross revenue / total rides | $3-4 (WVC), $6-10 (Eagle Mtn) | Pricing validation |
| **Revenue per Corridor** | Platform revenue by corridor | Track split | Which corridor is more economically viable |
| **Payment Failure Rate** | payment.failed / payment.charged | <3% | Payment friction loses riders |
| **Driver Payout Speed** | Avg time from ride.completed to payout.completed | <48 hours | Drivers care about fast pay |
| **Gross Margin** | (Platform revenue - Stripe fees - SMS costs) / Platform revenue | 70%+ | Are unit economics positive before overhead |

### Group Metrics (rydlnk's Moat)
| KPI | Formula | Target | Why |
|---|---|---|---|
| **Group Formation Rate** | Groups formed per week / active riders | Track, grow | Persistent groups = retention = moat |
| **Avg Group Lifespan** | Days from group.formed to group.dissolved (or still active) | 30+ days | Longer groups = higher LTV |
| **Group Ride Consistency** | Rides where all group members present / total group rides | 70%+ | Group reliability |
| **Riders in Groups vs Solo** | Riders in persistent groups / total active riders | Growing toward 60%+ | Migration from one-off matches to groups = product-market fit |
| **Group NPS** | NPS score for riders in groups vs solo riders | Groups >> Solo | Validates "same faces, not strangers" thesis |

## Stage 3: Scaling (After product-market fit confirmed)

| KPI | Formula | Target | Why |
|---|---|---|---|
| **Monthly Recurring Rides** | Total rides in month (30-day rolling) | Growing 10-15%/mo | Growth rate |
| **LTV:CAC Ratio** | Lifetime revenue per user / cost to acquire | >3:1 | Unit economics for fundraising |
| **Viral Coefficient (k)** | Avg referrals per user × referral conversion rate | >0.5 (every 2 users bring in 1 more) | Organic growth engine |
| **Corridor Expansion Readiness Score** | Match rate + retention + group formation rate for a corridor | Threshold TBD | When to expand to next corridor |
| **Revenue per City** | Platform revenue by city | Track | Geographic contribution analysis |
| **Blended Take Rate** | Actual platform revenue / gross ride revenue | ~25% (confirm) | Margin monitoring |
| **Rides per Dollar of Marketing Spend** | Total rides / marketing spend | Growing | Marketing efficiency at scale |

---

# 4. CORRIDOR-SPECIFIC KPIs

Track these separately for each corridor because the economics and user behavior are fundamentally different.

| KPI | Eagle Mountain Corridor | WVC Corridor |
|---|---|---|
| Avg fare | $6-10 target | $2-4 target |
| Avg riders per car | 2-3 | 3-4 (more price-sensitive = more sharing) |
| Peak request time | 7:30-8:30 AM | 5:30-6:30 AM |
| Payment method split | 90%+ card | Track cash vs card (expect 30-50% cash/prepaid) |
| Language of app usage | 95%+ English | Track % Spanish usage |
| Referral source | Digital (Nextdoor, FB) | Community (WhatsApp, word-of-mouth) |
| Driver earnings/hour | Track | Track — must be competitive with alternatives |
| Match rate | Track separately | Track separately — WVC has more volume but shift schedules are harder to match |
| Group formation rate | Track | Track — expect faster formation in WVC (community trust accelerates group cohesion) |

---

# 5. DATA COLLECTION FOR WFRC/TDM PARTNERSHIP

When you approach WFRC and UTA about a TDM partnership or grant funding, they'll want to see specific impact metrics. Start collecting these from day one:

| Metric | What It Shows | How to Calculate |
|---|---|---|
| **Vehicles Removed from Road** | Environmental/congestion impact | Rides with 2+ people / avg vehicle occupancy increase → equivalent SOV trips eliminated |
| **Vehicle Miles Traveled (VMT) Reduced** | WFRC's primary planning metric | Sum of (rider_distance × (n_riders - 1)) for all rides — miles that WOULD have been driven by solo cars |
| **Carbon Emissions Avoided** | Environmental impact | VMT reduced × EPA avg emissions factor (404 g CO₂/mile for avg passenger car) |
| **Peak Hour Trip Reduction** | Congestion impact | Rides during AM/PM peak hours × (n_riders - 1) = SOV trips removed from peak congestion |
| **Transit Connections Made** | Multimodal integration | Rides with pickup/dropoff within 0.25 miles of a UTA stop = first/last mile connections |
| **Underserved Population Served** | Equity impact | Rides by users in census tracts with >25% Latino population or <1.5 vehicles/household or no transit within 0.5 miles |
| **Zero-Car Household Riders** | Equity impact | Riders who self-report (or infer from B25044 data) as zero-vehicle households |

**Why this matters now:** WFRC funds TDM programs. UTA's 5-Year Service Plan explicitly seeks alternatives to SOV commuting. If you can show "rydlnk removed 500 vehicles from I-15 during AM peak in our first 90 days," that's a grant-worthy number. Bert Granberg at WFRC is already aware of you — these metrics make the follow-up conversation concrete.

---

# 6. DATABASE SCHEMA RECOMMENDATIONS

Your Supabase (PostgreSQL) tables should be designed to support all the KPIs above. Here's the core schema:

## Core Tables

```sql
-- Users (both riders and drivers)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMPTZ DEFAULT now(),
    email TEXT UNIQUE,
    phone TEXT UNIQUE,
    phone_country_code TEXT,  -- '+1' vs '+52' — Latino market signal
    role TEXT CHECK (role IN ('rider', 'driver', 'both')),
    language TEXT DEFAULT 'en',  -- 'en' or 'es'
    first_name TEXT,
    last_name TEXT,
    city TEXT,
    zip_code TEXT,
    corridor TEXT,  -- auto-assigned based on ZIP: 'eagle_mountain', 'wvc', 'provo_orem', etc.
    status TEXT DEFAULT 'pending',  -- pending, active, suspended, churned
    signup_source TEXT,  -- 'organic', 'referral', 'radio_ad', 'church', 'tienda', etc.
    referral_code TEXT UNIQUE,
    referred_by UUID REFERENCES users(id),
    stripe_customer_id TEXT,
    stripe_connect_account_id TEXT,  -- drivers only
    is_verified BOOLEAN DEFAULT FALSE,
    verified_at TIMESTAMPTZ,
    first_ride_at TIMESTAMPTZ,
    last_ride_at TIMESTAMPTZ,
    total_rides INTEGER DEFAULT 0,
    avg_rating NUMERIC(3,2)
);

-- Driver-specific info
CREATE TABLE driver_profiles (
    user_id UUID PRIMARY KEY REFERENCES users(id),
    license_number TEXT,
    license_state TEXT,
    license_expiry DATE,
    vehicle_year INTEGER,
    vehicle_make TEXT,
    vehicle_model TEXT,
    vehicle_color TEXT,
    vehicle_plate TEXT,
    seats_available INTEGER DEFAULT 3,
    insurance_verified BOOLEAN DEFAULT FALSE,
    background_check_status TEXT,  -- pending, passed, failed
    background_check_date TIMESTAMPTZ,
    activated_at TIMESTAMPTZ,
    total_driver_earnings NUMERIC(10,2) DEFAULT 0
);

-- Schedules (the most valuable data rydlnk collects)
CREATE TABLE schedules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    role TEXT CHECK (role IN ('rider', 'driver')),
    pickup_lat NUMERIC(10,7),
    pickup_lng NUMERIC(10,7),
    pickup_city TEXT,
    pickup_address TEXT,
    dropoff_lat NUMERIC(10,7),
    dropoff_lng NUMERIC(10,7),
    dropoff_city TEXT,
    dropoff_address TEXT,
    corridor TEXT,  -- auto-assigned
    depart_time TIME,
    arrive_by_time TIME,
    days_of_week INTEGER[],  -- {1,2,3,4,5} = Mon-Fri
    is_flexible BOOLEAN DEFAULT FALSE,  -- willing to adjust ±15 min
    flexibility_minutes INTEGER DEFAULT 15,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- Matches
CREATE TABLE matches (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMPTZ DEFAULT now(),
    corridor TEXT,
    driver_id UUID REFERENCES users(id),
    scheduled_depart_time TIMESTAMPTZ,
    pickup_lat NUMERIC(10,7),
    pickup_lng NUMERIC(10,7),
    dropoff_lat NUMERIC(10,7),
    dropoff_lng NUMERIC(10,7),
    estimated_distance_mi NUMERIC(6,2),
    estimated_duration_min INTEGER,
    fare_estimate NUMERIC(8,2),
    n_riders INTEGER,
    match_type TEXT,  -- 'new', 'existing_group', 'one_off'
    group_id UUID REFERENCES groups(id),
    status TEXT DEFAULT 'pending'  -- pending, confirmed, completed, cancelled, no_show
);

-- Match-Rider junction (many riders per match)
CREATE TABLE match_riders (
    match_id UUID REFERENCES matches(id),
    rider_id UUID REFERENCES users(id),
    status TEXT DEFAULT 'pending',  -- pending, confirmed, completed, cancelled, no_show
    fare_amount NUMERIC(8,2),
    payment_method TEXT,  -- 'card', 'ach', 'cash'
    rating_given INTEGER,  -- 1-5, nullable
    rating_tags TEXT[],
    PRIMARY KEY (match_id, rider_id)
);

-- Rides (completed trips — actual data)
CREATE TABLE rides (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    match_id UUID REFERENCES matches(id),
    actual_depart_time TIMESTAMPTZ,
    actual_arrive_time TIMESTAMPTZ,
    actual_distance_mi NUMERIC(6,2),
    actual_duration_min INTEGER,
    pickup_lat NUMERIC(10,7),
    pickup_lng NUMERIC(10,7),
    dropoff_lat NUMERIC(10,7),
    dropoff_lng NUMERIC(10,7),
    n_riders_aboard INTEGER,
    gross_fare NUMERIC(8,2),
    platform_fee NUMERIC(8,2),  -- 25%
    driver_earnings NUMERIC(8,2),  -- 75%
    stripe_payment_id TEXT,
    driver_id UUID REFERENCES users(id),
    corridor TEXT,
    day_of_week INTEGER,
    is_peak_hour BOOLEAN,  -- for WFRC reporting
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Persistent Groups (rydlnk's moat)
CREATE TABLE groups (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    driver_id UUID REFERENCES users(id),
    corridor TEXT,
    avg_depart_time TIME,
    days_of_week INTEGER[],
    formed_at TIMESTAMPTZ DEFAULT now(),
    dissolved_at TIMESTAMPTZ,  -- null if still active
    status TEXT DEFAULT 'active',  -- active, dissolved
    total_rides INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE group_members (
    group_id UUID REFERENCES groups(id),
    user_id UUID REFERENCES users(id),
    joined_at TIMESTAMPTZ DEFAULT now(),
    left_at TIMESTAMPTZ,
    is_active BOOLEAN DEFAULT TRUE,
    PRIMARY KEY (group_id, user_id)
);

-- Payments
CREATE TABLE payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ride_id UUID REFERENCES rides(id),
    rider_id UUID REFERENCES users(id),
    amount NUMERIC(8,2),
    platform_fee NUMERIC(8,2),
    method TEXT,  -- 'card', 'ach', 'cash'
    status TEXT,  -- 'pending', 'succeeded', 'failed', 'refunded'
    stripe_payment_intent_id TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE payouts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    driver_id UUID REFERENCES users(id),
    amount NUMERIC(8,2),
    n_rides INTEGER,
    period_start DATE,
    period_end DATE,
    status TEXT,  -- 'pending', 'completed', 'failed'
    stripe_transfer_id TEXT,
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Events log (for analytics that don't fit in structured tables)
CREATE TABLE events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    event_name TEXT NOT NULL,  -- 'calculator.used', 'referral.sent', etc.
    properties JSONB,  -- flexible key-value pairs
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Index on events for fast analytics queries
CREATE INDEX idx_events_name_created ON events(event_name, created_at);
CREATE INDEX idx_events_user ON events(user_id, created_at);
CREATE INDEX idx_rides_corridor_date ON rides(corridor, created_at);
CREATE INDEX idx_schedules_corridor ON schedules(corridor, is_active);
```

## Key Analytics Views (create these as SQL views for easy querying)

```sql
-- Daily KPI snapshot
CREATE VIEW daily_kpis AS
SELECT
    DATE(created_at) as date,
    corridor,
    COUNT(DISTINCT id) as total_rides,
    COUNT(DISTINCT driver_id) as active_drivers,
    SUM(n_riders_aboard) as total_rider_trips,
    AVG(n_riders_aboard) as avg_riders_per_car,
    SUM(gross_fare) as gross_revenue,
    SUM(platform_fee) as platform_revenue,
    AVG(gross_fare) as avg_fare,
    AVG(actual_duration_min) as avg_ride_duration,
    AVG(actual_distance_mi) as avg_ride_distance
FROM rides
GROUP BY DATE(created_at), corridor;

-- Match rate by corridor
CREATE VIEW match_rates AS
SELECT
    DATE(created_at) as date,
    corridor,
    COUNT(*) FILTER (WHERE status = 'completed') as successful_matches,
    COUNT(*) as total_attempts,
    ROUND(COUNT(*) FILTER (WHERE status = 'completed')::NUMERIC / NULLIF(COUNT(*), 0) * 100, 1) as match_rate_pct
FROM matches
GROUP BY DATE(created_at), corridor;

-- User cohort retention (week over week)
CREATE VIEW weekly_retention AS
WITH user_weeks AS (
    SELECT
        u.id as user_id,
        u.corridor,
        DATE_TRUNC('week', u.created_at) as signup_week,
        DATE_TRUNC('week', r.created_at) as ride_week
    FROM users u
    LEFT JOIN match_riders mr ON mr.rider_id = u.id
    LEFT JOIN matches m ON m.id = mr.match_id
    LEFT JOIN rides r ON r.match_id = m.id
    WHERE u.role IN ('rider', 'both')
)
SELECT
    signup_week,
    corridor,
    COUNT(DISTINCT user_id) as cohort_size,
    COUNT(DISTINCT CASE WHEN ride_week = signup_week THEN user_id END) as week_0,
    COUNT(DISTINCT CASE WHEN ride_week = signup_week + INTERVAL '1 week' THEN user_id END) as week_1,
    COUNT(DISTINCT CASE WHEN ride_week = signup_week + INTERVAL '2 weeks' THEN user_id END) as week_2,
    COUNT(DISTINCT CASE WHEN ride_week = signup_week + INTERVAL '3 weeks' THEN user_id END) as week_3,
    COUNT(DISTINCT CASE WHEN ride_week = signup_week + INTERVAL '4 weeks' THEN user_id END) as week_4
FROM user_weeks
GROUP BY signup_week, corridor;

-- WFRC Impact Report
CREATE VIEW wfrc_impact AS
SELECT
    DATE_TRUNC('month', created_at) as month,
    corridor,
    COUNT(*) as total_rides,
    SUM(n_riders_aboard - 1) as solo_trips_eliminated,
    SUM(actual_distance_mi * (n_riders_aboard - 1)) as vmt_reduced,
    SUM(actual_distance_mi * (n_riders_aboard - 1) * 0.404) as co2_avoided_kg,
    COUNT(*) FILTER (WHERE is_peak_hour) as peak_hour_rides,
    SUM(n_riders_aboard - 1) FILTER (WHERE is_peak_hour) as peak_hour_trips_eliminated
FROM rides
GROUP BY DATE_TRUNC('month', created_at), corridor;
```

---

# 7. WHAT TO TRACK THAT YOU'RE PROBABLY NOT THINKING ABOUT

These are the non-obvious data points that separate a good operation from a great one:

## Schedule Data as Market Intelligence
Every `schedule.set` event is a demand signal with exact origin, destination, and time — before a single ride happens. After 1,000 schedules, you have a more current and granular commuting dataset than Census LODES for your corridors. This is proprietary data no competitor has. Aggregate and anonymize it for your pitch deck: "rydlnk users have registered 1,247 commute schedules across 43 origin-destination pairs on the Eagle Mountain corridor, with peak departure at 7:22 AM."

## Language Usage Patterns
Track not just signup language but actual in-app language usage. If someone signed up in English but switches to Spanish in the app, or vice versa, that tells you about bilingual preferences. This informs marketing — maybe your Spanish radio ads should include the English app URL, not the Spanish one, because bilingual users are comfortable either way.

## Cash Payment Adoption
For WVC corridor specifically: what percentage of riders choose cash/prepaid vs. card? If it's >30%, you have evidence that unbanked/underbanked riders are a real segment and cash payment was the right call. If it's <10%, maybe the card infrastructure is sufficient and cash handling isn't worth the operational complexity.

## Ride Chaining
Does the same rider take rides with rydlnk in the morning AND evening? Or only one direction? If riders only use rydlnk for the morning commute but take Uber home, you have a PM matching problem. Track AM vs PM rides per user.

## Weather Impact
Log weather conditions at ride time (pull from a weather API). Does rain or snow increase ride requests (people who normally drive alone want a carpool when roads are bad)? Or decrease them (people stay home)? This affects demand forecasting.

## Group Social Dynamics
When a group member leaves (group.member_left), track whether other members follow within 2 weeks. If one departure triggers cascading departures, groups are fragile. If the group survives, it's resilient. This tells you how strong your "same faces" moat really is.

## Driver Dead Miles
Track how far a driver drives FROM HOME to FIRST PICKUP, and from LAST DROPOFF back to their normal destination. If a driver lives in Eagle Mountain and their first pickup is in Eagle Mountain, dead miles are near zero (they're driving their normal commute). If their first pickup is 10 miles out of the way, they'll churn. Minimize dead miles in matching.

---

# 8. INSTRUMENTATION PRIORITY

You can't build all this at once with a team of 2-3. Here's the phased rollout:

## Week 1-2: Foundation (MUST HAVE before first ride)
- [ ] Supabase database with core tables (users, schedules, matches, rides, payments)
- [ ] Mixpanel or PostHog SDK in Next.js app
- [ ] Track: signup.completed, schedule.set, calculator.used, page.viewed
- [ ] Google Analytics 4 on website (basic pageview + UTM tracking)
- [ ] Stripe Connect setup with 75/25 split

## Week 3-4: Ride Events (MUST HAVE for pilot)
- [ ] Track: match.attempted, match.created, match.failed, ride.started, ride.completed, ride.cancelled, ride.no_show
- [ ] Track: payment.charged, payment.failed, payout.initiated, payout.completed
- [ ] Daily KPI view in Supabase (create the SQL view)
- [ ] Basic Mixpanel dashboard: signups, match rate, rides per day, revenue

## Month 2: Retention & Groups (build once pilot is running)
- [ ] Track: group.formed, group.member_added, group.member_left, group.dissolved
- [ ] Weekly retention cohort view in Supabase
- [ ] Track: referral.sent, referral.converted
- [ ] Track: ride.rated (post-ride rating flow)
- [ ] Corridor-level KPI splits

## Month 3+: Advanced (build once product-market fit is emerging)
- [ ] WFRC impact report view (VMT reduced, CO₂ avoided, peak trips eliminated)
- [ ] Churn prediction model (use rides, groups, ratings as features)
- [ ] Price sensitivity analysis from real data (replace placeholder elasticity values)
- [ ] Metabase dashboard connected to Supabase for real-time monitoring
- [ ] Weather correlation tracking
- [ ] Dead miles optimization in matching algorithm

---

*Document version: 1.0 | Created: March 6, 2026*
*For use alongside RYDLNK_MASTER_CONTEXT.md*
