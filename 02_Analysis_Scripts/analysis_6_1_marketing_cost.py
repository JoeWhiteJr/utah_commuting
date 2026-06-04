"""
Analysis 6.1: Marketing Cost Analysis & Customer Acquisition Modeling
Can rydlnk bootstrap to critical mass, or does it need paid marketing?

Models 4 spend tiers ($0-$5K/mo) across 9 channels, projects rider AND driver
acquisition curves, compares corridors for launch order, and models referral virality.

Input: TAM/pricing from Analysis 2.1, 5.1+5.2; KPI framework
Output: analysis_6_1_marketing_cost.html
"""

import json
import random
from pathlib import Path

DATA_DIR = Path("/home/joe/utah_commuting")
random.seed(42)

# ── Constants (from existing analyses) ───────────────────────────────
PLATFORM_FEE = 0.25
WORKING_DAYS_MONTH = 22
WORKING_DAYS_YEAR = 260
STRIPE_FEE_PCT = 0.029
STRIPE_FEE_FIXED = 0.05  # amortized from weekly billing
MONTHLY_FIXED_COSTS = 5800
TRIPS_PER_RIDER_PER_DAY = 2  # round trip
RIDER_CHURN_MONTHLY = 0.15
DRIVER_CHURN_MONTHLY = 0.20
DRIVER_CAC_MULTIPLIER = 3.5  # drivers cost ~3.5x more to acquire than riders
MATCHING_EFFICIENCY = 0.6  # accounts for schedule/geo mismatches
SEATS_PER_DRIVER = 3  # avg available seats
CRITICAL_MASS_RIDERS = 30
CRITICAL_MASS_DRIVERS = 10
CRITICAL_MASS_MATCH_RATE = 0.80
SOLO_DISCOUNT = 0.85  # solo riders pay 85% of shared price

# Rider mix (from financial model — launch phase)
SOLO_RATE = 0.30
TWO_RIDER_RATE = 0.60
THREE_RIDER_RATE = 0.10


# ── Driver Pay Formula (from financial-model.md) ─────────────────────
# driver_pay = $2.00 + ($0.70 × miles) + ($0.18 × minutes) + ($1.00 × extra_pickups)
# rider_price = (driver_pay / 0.75 + $0.05) / (1 - 0.029)
# solo_rider_price = rider_price × 0.85

def calc_driver_pay(miles: float, minutes: float, extra_pickups: int) -> float:
    return 2.00 + (0.70 * miles) + (0.18 * minutes) + (1.00 * extra_pickups)


def calc_rider_price(driver_pay: float) -> float:
    return (driver_pay / 0.75 + STRIPE_FEE_FIXED) / (1 - STRIPE_FEE_PCT)


def calc_corridor_economics(miles: float, minutes: float) -> dict:
    """Derive blended per-rider-trip economics for a corridor using the driver pay formula.

    Key: calc_rider_price() returns the TOTAL fare for the ride (covers driver + platform + Stripe).
    For multi-rider rides, each rider pays total_fare / n_riders.
    """
    # Solo (1 rider, 0 extra pickups, 15% discount)
    solo_driver_pay = calc_driver_pay(miles, minutes, 0)
    solo_total_fare = calc_rider_price(solo_driver_pay)
    solo_rider_price = solo_total_fare * SOLO_DISCOUNT  # solo discount absorbed by platform
    solo_stripe = solo_rider_price * STRIPE_FEE_PCT + STRIPE_FEE_FIXED
    solo_platform = solo_rider_price - solo_driver_pay - solo_stripe

    # 2 riders (1 extra pickup) — each rider pays total / 2
    two_driver_pay = calc_driver_pay(miles, minutes, 1)
    two_total_fare = calc_rider_price(two_driver_pay)
    two_rider_price = two_total_fare / 2  # split between 2 riders
    two_stripe = two_total_fare * STRIPE_FEE_PCT + STRIPE_FEE_FIXED
    two_platform_total = two_total_fare - two_driver_pay - two_stripe
    two_platform_per_rider = two_platform_total / 2

    # 3 riders (2 extra pickups) — each rider pays total / 3
    three_driver_pay = calc_driver_pay(miles, minutes, 2)
    three_total_fare = calc_rider_price(three_driver_pay)
    three_rider_price = three_total_fare / 3  # split between 3 riders
    three_stripe = three_total_fare * STRIPE_FEE_PCT + STRIPE_FEE_FIXED
    three_platform_total = three_total_fare - three_driver_pay - three_stripe
    three_platform_per_rider = three_platform_total / 3

    # Blended (30% solo / 60% 2-rider / 10% 3-rider)
    blended_rider_price = (
        SOLO_RATE * solo_rider_price
        + TWO_RIDER_RATE * two_rider_price
        + THREE_RIDER_RATE * three_rider_price
    )
    blended_platform_per_rider = (
        SOLO_RATE * solo_platform
        + TWO_RIDER_RATE * two_platform_per_rider
        + THREE_RIDER_RATE * three_platform_per_rider
    )

    return {
        "solo_rider_price": round(solo_rider_price, 2),
        "two_rider_price": round(two_rider_price, 2),
        "three_rider_price": round(three_rider_price, 2),
        "blended_rider_price": round(blended_rider_price, 2),
        "blended_platform_per_rider": round(blended_platform_per_rider, 2),
        "solo_platform": round(solo_platform, 2),
        "two_platform_per_rider": round(two_platform_per_rider, 2),
        "three_platform_per_rider": round(three_platform_per_rider, 2),
    }


# ── Corridor Parameters ──────────────────────────────────────────────
# Derive pricing from driver pay formula using actual corridor distances/times
# Corridor A: Eagle Mtn → Lehi = 14 miles, 25 minutes
# Corridor B: WVC → SLC = 11 miles, 17 minutes

CORRIDOR_A_ECON = calc_corridor_economics(14, 25)
CORRIDOR_B_ECON = calc_corridor_economics(11, 17)

print("Corridor A economics (14 mi, 25 min):")
for k, v in CORRIDOR_A_ECON.items():
    print(f"  {k}: ${v}")
print("Corridor B economics (11 mi, 17 min):")
for k, v in CORRIDOR_B_ECON.items():
    print(f"  {k}: ${v}")

CORRIDORS = {
    "Corridor A": {
        "label": "Eagle Mtn/Saratoga → Lehi",
        "color": "#3b82f6",
        "tam": 4444,
        "blended_rider_price": CORRIDOR_A_ECON["blended_rider_price"],
        "net_per_trip": CORRIDOR_A_ECON["blended_platform_per_rider"],
        "econ": CORRIDOR_A_ECON,
        "monthly_growth": 0.08,
        "demo": "tech",
        "pct_latino": 0.083,
        "miles": 14,
        "minutes": 25,
    },
    "Corridor B": {
        "label": "WVC → SLC",
        "color": "#f59e0b",
        "tam": 18614,
        "blended_rider_price": CORRIDOR_B_ECON["blended_rider_price"],
        "net_per_trip": CORRIDOR_B_ECON["blended_platform_per_rider"],
        "econ": CORRIDOR_B_ECON,
        "monthly_growth": 0.10,
        "demo": "latino_service",
        "pct_latino": 0.425,
        "miles": 11,
        "minutes": 17,
    },
}

# ── Marketing Channels ───────────────────────────────────────────────
# Each channel: cost model, conversion funnel, corridor effectiveness
CHANNELS = [
    {
        "id": "meta_ads",
        "name": "Meta Ads (FB/IG)",
        "type": "paid_digital",
        "cost_model": "cpm",
        "cpm": 9.0,  # midpoint Utah
        "ctr": 0.012,  # 1.2%
        "click_to_signup": 0.035,  # 3.5%
        "signup_to_active": 0.60,
        "corridor_weight": {"Corridor A": 0.70, "Corridor B": 0.40},
        "acquires": "riders",
        "min_monthly": 100,
    },
    {
        "id": "google_ads",
        "name": "Google Ads (Search)",
        "type": "paid_digital",
        "cost_model": "cpc",
        "cpc": 2.75,  # midpoint Utah
        "click_to_signup": 0.055,  # 5.5% (higher intent)
        "signup_to_active": 0.65,
        "corridor_weight": {"Corridor A": 0.80, "Corridor B": 0.30},
        "acquires": "riders",
        "min_monthly": 150,
    },
    {
        "id": "nextdoor",
        "name": "NextDoor Sponsored",
        "type": "paid_digital",
        "cost_model": "cpm",
        "cpm": 11.0,
        "ctr": 0.008,  # 0.8%
        "click_to_signup": 0.045,  # 4.5% (neighborhood trust)
        "signup_to_active": 0.55,
        "corridor_weight": {"Corridor A": 0.60, "Corridor B": 0.20},
        "acquires": "riders",
        "min_monthly": 100,
    },
    {
        "id": "flyers",
        "name": "Flyers / QR Codes",
        "type": "grassroots",
        "cost_model": "flat",
        "cost_per_unit": 0.10,  # per printed flyer
        "units_per_month_free": 200,  # DIY at home
        "scan_rate": 0.012,  # 1.2% scan QR
        "scan_to_signup": 0.20,
        "signup_to_active": 0.50,
        "corridor_weight": {"Corridor A": 0.50, "Corridor B": 0.80},
        "acquires": "both",
        "min_monthly": 0,
    },
    {
        "id": "church",
        "name": "Church / Newsletter",
        "type": "grassroots",
        "cost_model": "placement",
        "cost_per_placement": 100,  # avg donation/sponsorship
        "reach_per_placement": 300,
        "conv_rate": 0.035,  # 3.5% of reached
        "signup_to_active": 0.55,
        "corridor_weight": {"Corridor A": 0.30, "Corridor B": 0.90},
        "acquires": "both",
        "min_monthly": 0,
    },
    {
        "id": "radio",
        "name": "Spanish Radio",
        "type": "paid_local",
        "cost_model": "spot",
        "cost_per_spot": 100,  # 30-sec spot avg
        "inquiries_per_spot": 2.0,
        "inquiry_to_signup": 0.40,
        "signup_to_active": 0.50,
        "corridor_weight": {"Corridor A": 0.0, "Corridor B": 0.90},
        "acquires": "riders",
        "min_monthly": 200,
    },
    {
        "id": "whatsapp",
        "name": "WhatsApp / Community",
        "type": "organic",
        "cost_model": "free",
        "hours_per_week": 12,
        "contacts_per_week": 40,
        "contact_to_signup": 0.10,  # 10% personal outreach
        "signup_to_active": 0.60,
        "corridor_weight": {"Corridor A": 0.10, "Corridor B": 0.95},
        "acquires": "both",
        "min_monthly": 0,
    },
    {
        "id": "referral",
        "name": "Referral Program",
        "type": "incentive",
        "cost_model": "per_referral",
        "credit_per_referral": 7.50,  # ride credit to referrer
        "pct_users_refer": 0.20,  # 20% of actives refer per month
        "referral_conversion": 0.35,  # 35% of referred sign up
        "signup_to_active": 0.70,  # referred users more committed
        "corridor_weight": {"Corridor A": 0.60, "Corridor B": 0.70},
        "acquires": "both",
        "min_monthly": 0,
    },
    {
        "id": "employer",
        "name": "Employer Partnerships",
        "type": "organic",
        "cost_model": "free",
        "hours_per_week": 8,
        "companies_per_month": 3,
        "employees_reached_per_company": 200,
        "enrollment_rate": 0.08,  # 8%
        "signup_to_active": 0.65,
        "corridor_weight": {"Corridor A": 0.80, "Corridor B": 0.40},
        "acquires": "riders",
        "min_monthly": 0,
    },
]

# ── Spend Tiers ──────────────────────────────────────────────────────
TIERS = [
    {
        "name": "Tier 0: Bootstrap",
        "monthly_spend": 0,
        "description": "Sweat equity only — community outreach, DIY flyers, WhatsApp, employer calls",
        "allocation": {},  # only organic/free channels
    },
    {
        "name": "Tier 1: Minimal",
        "monthly_spend": 500,
        "description": "Boosted Meta posts + printed flyers + referral credits",
        "allocation": {
            "meta_ads": 200,
            "flyers": 50,
            "referral": 250,
        },
    },
    {
        "name": "Tier 2: Moderate",
        "monthly_spend": 2000,
        "description": "Multi-channel paid — current financial model assumption",
        "allocation": {
            "meta_ads": 600,
            "google_ads": 400,
            "nextdoor": 200,
            "flyers": 100,
            "church": 200,
            "radio": 200,
            "referral": 300,
        },
    },
    {
        "name": "Tier 3: Aggressive",
        "monthly_spend": 5000,
        "description": "All channels active, fast ramp to critical mass",
        "allocation": {
            "meta_ads": 1500,
            "google_ads": 1000,
            "nextdoor": 400,
            "flyers": 200,
            "church": 400,
            "radio": 500,
            "referral": 1000,
        },
    },
]


# ── Channel Acquisition Functions ────────────────────────────────────

def get_channel(channel_id: str) -> dict:
    for ch in CHANNELS:
        if ch["id"] == channel_id:
            return ch
    return {}


def calc_channel_riders(channel: dict, corridor: str, spend: float) -> float:
    """Estimate monthly rider acquisitions for a channel+corridor+spend."""
    weight = channel["corridor_weight"].get(corridor, 0)
    if weight == 0:
        return 0.0

    model = channel["cost_model"]

    if model == "cpm":
        impressions = (spend / channel["cpm"]) * 1000
        clicks = impressions * channel["ctr"]
        signups = clicks * channel["click_to_signup"]
        active = signups * channel["signup_to_active"]
    elif model == "cpc":
        clicks = spend / channel["cpc"]
        signups = clicks * channel["click_to_signup"]
        active = signups * channel["signup_to_active"]
    elif model == "flat":
        # Flyers: spend buys printed flyers, plus free DIY flyers
        paid_flyers = spend / channel["cost_per_unit"] if spend > 0 else 0
        total_flyers = paid_flyers + channel["units_per_month_free"]
        scans = total_flyers * channel["scan_rate"]
        signups = scans * channel["scan_to_signup"]
        active = signups * channel["signup_to_active"]
    elif model == "placement":
        placements = max(1, spend / channel["cost_per_placement"]) if spend > 0 else 1
        reached = placements * channel["reach_per_placement"]
        signups = reached * channel["conv_rate"]
        active = signups * channel["signup_to_active"]
    elif model == "spot":
        if spend == 0:
            return 0.0
        spots = spend / channel["cost_per_spot"]
        inquiries = spots * channel["inquiries_per_spot"]
        signups = inquiries * channel["inquiry_to_signup"]
        active = signups * channel["signup_to_active"]
    elif model == "free":
        # Organic channels — fixed output regardless of spend
        if "contacts_per_week" in channel:
            contacts_monthly = channel["contacts_per_week"] * 4.3
            signups = contacts_monthly * channel["contact_to_signup"]
            active = signups * channel["signup_to_active"]
        elif "companies_per_month" in channel:
            reached = channel["companies_per_month"] * channel["employees_reached_per_company"]
            signups = reached * channel["enrollment_rate"]
            active = signups * channel["signup_to_active"]
        else:
            active = 0.0
    elif model == "per_referral":
        # Referral is handled separately in simulation (depends on active users)
        return 0.0
    else:
        return 0.0

    return active * weight


def calc_referral_riders(active_users: int, channel: dict, corridor: str) -> float:
    """Monthly referral acquisitions based on current active user count."""
    weight = channel["corridor_weight"].get(corridor, 0)
    referrals_sent = active_users * channel["pct_users_refer"]
    signups = referrals_sent * channel["referral_conversion"]
    active = signups * channel["signup_to_active"]
    return active * weight


def calc_referral_cost(new_referral_riders: float, channel: dict) -> float:
    """Cost of referral credits for acquired riders."""
    return new_referral_riders * channel["credit_per_referral"]


def calc_channel_cac(channel: dict, corridor: str, spend: float) -> float:
    """Compute CAC for a single channel. Returns inf if no acquisitions."""
    riders = calc_channel_riders(channel, corridor, spend)
    if riders <= 0:
        return float('inf')
    effective_spend = spend if spend > 0 else (channel.get("hours_per_week", 0) * 4.3 * 25)  # imputed $25/hr for time
    return effective_spend / riders


def calc_match_rate(riders: int, drivers: int) -> float:
    """Simplified match rate model with efficiency factor."""
    if riders == 0:
        return 0.0
    supply = drivers * SEATS_PER_DRIVER * MATCHING_EFFICIENCY
    return min(1.0, supply / riders)


def calc_ltv(net_per_trip: float, months_retained: float) -> float:
    """Lifetime value per rider."""
    return net_per_trip * TRIPS_PER_RIDER_PER_DAY * WORKING_DAYS_MONTH * months_retained


# ── Simulation ───────────────────────────────────────────────────────

def simulate_tier(tier: dict, corridor_name: str, months: int = 12) -> list[dict]:
    """Month-by-month simulation of rider and driver acquisition."""
    corridor = CORRIDORS[corridor_name]
    referral_channel = get_channel("referral")
    referral_spend_budget = tier["allocation"].get("referral", 0)

    active_riders = 0.0
    active_drivers = 0.0
    cumulative_spend = 0.0
    cumulative_revenue = 0.0
    snapshots = []

    for month in range(1, months + 1):
        # ── Paid channel acquisitions ──
        new_paid_riders = 0.0
        month_spend = 0.0

        for ch_id, ch_spend in tier["allocation"].items():
            if ch_id == "referral":
                continue  # handled below
            ch = get_channel(ch_id)
            if ch:
                new_paid_riders += calc_channel_riders(ch, corridor_name, ch_spend)
                month_spend += ch_spend

        # ── Organic channel acquisitions (always active) ──
        new_organic_riders = 0.0
        for ch in CHANNELS:
            if ch["cost_model"] in ("free", "flat") and ch["id"] not in tier["allocation"]:
                new_organic_riders += calc_channel_riders(ch, corridor_name, 0)
            elif ch["cost_model"] == "placement" and ch["id"] not in tier["allocation"]:
                # Church/community — 1 free placement per month via relationships
                new_organic_riders += calc_channel_riders(ch, corridor_name, 0)

        # ── Referral acquisitions (based on current active users) ──
        new_referral_riders = 0.0
        referral_cost = 0.0
        if active_riders > 0:
            new_referral_riders = calc_referral_riders(
                int(active_riders), referral_channel, corridor_name
            )
            # Cap referral spend at budget
            potential_cost = calc_referral_cost(new_referral_riders, referral_channel)
            if referral_spend_budget > 0 and potential_cost > referral_spend_budget:
                ratio = referral_spend_budget / potential_cost
                new_referral_riders *= ratio
                referral_cost = referral_spend_budget
            else:
                referral_cost = potential_cost
            month_spend += referral_cost

        # ── Total new riders this month ──
        total_new_riders = new_paid_riders + new_organic_riders + new_referral_riders

        # ── Driver acquisition (the harder side of the marketplace) ──
        # Sources:
        # 1. ~15% of ALL new signups register as drivers (some people want to earn)
        # 2. ~30% of "both" channel users register as drivers (community channels)
        # 3. Organic: gig workers switching from Uber/Lyft (75% vs ~50% take is compelling)
        # 4. Driver referrals: existing drivers recruit friends
        driver_from_all_signups = total_new_riders * 0.15
        driver_from_both_channels = 0.0
        for ch in CHANNELS:
            if ch["acquires"] == "both":
                ch_spend = tier["allocation"].get(ch["id"], 0)
                ch_riders = calc_channel_riders(ch, corridor_name, ch_spend)
                driver_from_both_channels += ch_riders * 0.30
        # Organic: Uber/Lyft drivers finding rydlnk (grows with brand awareness)
        organic_drivers = 3.0 + min(active_riders * 0.02, 5.0)  # 3 base + awareness effect
        # Driver referrals (existing drivers recruit)
        driver_referrals = active_drivers * 0.10 if active_drivers > 5 else 0
        new_drivers = driver_from_all_signups + driver_from_both_channels + organic_drivers + driver_referrals

        # ── Apply churn ──
        churned_riders = active_riders * RIDER_CHURN_MONTHLY
        churned_drivers = active_drivers * DRIVER_CHURN_MONTHLY

        # ── Update active counts ──
        active_riders = max(0, active_riders - churned_riders + total_new_riders)
        active_drivers = max(0, active_drivers - churned_drivers + new_drivers)

        # ── Matching and revenue ──
        match_rate = calc_match_rate(int(active_riders), int(active_drivers))
        matched_riders = active_riders * match_rate
        daily_revenue = matched_riders * TRIPS_PER_RIDER_PER_DAY * corridor["net_per_trip"]
        monthly_revenue = daily_revenue * WORKING_DAYS_MONTH

        cumulative_spend += month_spend
        cumulative_revenue += monthly_revenue

        # ── Critical mass check ──
        hit_critical = (
            active_riders >= CRITICAL_MASS_RIDERS
            and active_drivers >= CRITICAL_MASS_DRIVERS
            and match_rate >= CRITICAL_MASS_MATCH_RATE
        )

        snapshots.append({
            "month": month,
            "new_paid_riders": round(new_paid_riders, 1),
            "new_organic_riders": round(new_organic_riders, 1),
            "new_referral_riders": round(new_referral_riders, 1),
            "total_new_riders": round(total_new_riders, 1),
            "new_drivers": round(new_drivers, 1),
            "churned_riders": round(churned_riders, 1),
            "churned_drivers": round(churned_drivers, 1),
            "active_riders": round(active_riders, 1),
            "active_drivers": round(active_drivers, 1),
            "match_rate": round(match_rate, 3),
            "monthly_revenue": round(monthly_revenue, 2),
            "month_spend": round(month_spend, 2),
            "cumulative_spend": round(cumulative_spend, 2),
            "cumulative_revenue": round(cumulative_revenue, 2),
            "critical_mass": hit_critical,
        })

    return snapshots


# ── Run All Simulations ──────────────────────────────────────────────

all_results = {}
for tier in TIERS:
    tier_results = {}
    for cor_name in CORRIDORS:
        snapshots = simulate_tier(tier, cor_name, months=12)
        tier_results[cor_name] = snapshots
    all_results[tier["name"]] = tier_results

# ── Channel CAC Comparison ───────────────────────────────────────────

channel_cac_data = {}
test_spend = 500  # standardized spend for comparison
for ch in CHANNELS:
    channel_cac_data[ch["id"]] = {
        "name": ch["name"],
        "type": ch["type"],
        "acquires": ch["acquires"],
    }
    for cor_name in CORRIDORS:
        riders = calc_channel_riders(ch, cor_name, test_spend)
        cac = calc_channel_cac(ch, cor_name, test_spend)
        channel_cac_data[ch["id"]][cor_name] = {
            "riders_at_500": round(riders, 1),
            "cac": round(cac, 2) if cac < 10000 else None,
        }

# ── LTV Calculations ────────────────────────────────────────────────

ltv_data = {}
for cor_name, cor in CORRIDORS.items():
    ltv_6mo = calc_ltv(cor["net_per_trip"], 6)
    ltv_12mo = calc_ltv(cor["net_per_trip"], 12)
    ltv_data[cor_name] = {"ltv_6mo": round(ltv_6mo, 2), "ltv_12mo": round(ltv_12mo, 2)}

# ── Viral/Referral Modeling ──────────────────────────────────────────

def viral_growth(base_users: int, viral_coeff: float, months: int = 12) -> list[int]:
    """Model referral compounding from a base."""
    users = [base_users]
    for _ in range(months):
        new = int(users[-1] * viral_coeff)
        churned = int(users[-1] * RIDER_CHURN_MONTHLY)
        users.append(max(0, users[-1] + new - churned))
    return users

viral_scenarios = {}
for label, coeff in [("Pessimistic (k=0.1)", 0.10), ("Moderate (k=0.3)", 0.30), ("Optimistic (k=0.6)", 0.60)]:
    viral_scenarios[label] = viral_growth(30, coeff, 12)

# ── Sensitivity Analysis ─────────────────────────────────────────────

sensitivity_results = {}
# Test: what if CAC is 2x higher (lower conversion rates)?
# Test: what if churn is 2x higher?
for scenario_name, churn_mult, conv_mult in [
    ("Base Case", 1.0, 1.0),
    ("2x CAC (half conversions)", 1.0, 0.5),
    ("2x Churn", 2.0, 1.0),
    ("Worst Case (2x CAC + 2x Churn)", 2.0, 0.5),
]:
    # Temporarily adjust globals for simulation
    orig_rider_churn = RIDER_CHURN_MONTHLY
    orig_driver_churn = DRIVER_CHURN_MONTHLY

    # Modify channel conversion rates
    orig_channels = []
    for ch in CHANNELS:
        orig = {}
        for key in ["click_to_signup", "scan_to_signup", "conv_rate",
                     "inquiry_to_signup", "contact_to_signup", "enrollment_rate",
                     "referral_conversion"]:
            if key in ch:
                orig[key] = ch[key]
                ch[key] = ch[key] * conv_mult
        orig_channels.append(orig)

    # Hack: override module-level churn for this run
    scenario_snaps = {}
    tier2 = TIERS[2]  # Moderate tier
    for cor_name in CORRIDORS:
        snaps = []
        active_riders = 0.0
        active_drivers = 0.0
        referral_channel = get_channel("referral")
        referral_budget = tier2["allocation"].get("referral", 0)

        for month in range(1, 13):
            new_paid = 0.0
            month_spend_s = 0.0
            for ch_id, ch_spend in tier2["allocation"].items():
                if ch_id == "referral":
                    continue
                ch = get_channel(ch_id)
                if ch:
                    new_paid += calc_channel_riders(ch, cor_name, ch_spend)
                    month_spend_s += ch_spend

            new_organic = 0.0
            for ch in CHANNELS:
                if ch["cost_model"] in ("free", "flat") and ch["id"] not in tier2["allocation"]:
                    new_organic += calc_channel_riders(ch, cor_name, 0)

            new_ref = 0.0
            ref_cost = 0.0
            if active_riders > 0:
                new_ref = calc_referral_riders(int(active_riders), referral_channel, cor_name)
                pot_cost = calc_referral_cost(new_ref, referral_channel)
                if referral_budget > 0 and pot_cost > referral_budget:
                    ratio = referral_budget / pot_cost
                    new_ref *= ratio
                    ref_cost = referral_budget
                else:
                    ref_cost = pot_cost
                month_spend_s += ref_cost

            total_new = new_paid + new_organic + new_ref
            # Mirror updated driver model from simulate_tier
            drv_from_signups = total_new * 0.15
            drv_from_both = 0.0
            for ch in CHANNELS:
                if ch["acquires"] == "both":
                    ch_sp = tier2["allocation"].get(ch["id"], 0)
                    drv_from_both += calc_channel_riders(ch, cor_name, ch_sp) * 0.30
            drv_organic = 3.0 + min(active_riders * 0.02, 5.0)
            drv_referrals = active_drivers * 0.10 if active_drivers > 5 else 0
            new_drivers = drv_from_signups + drv_from_both + drv_organic + drv_referrals

            r_churn = orig_rider_churn * churn_mult
            d_churn = orig_driver_churn * churn_mult
            active_riders = max(0, active_riders * (1 - r_churn) + total_new)
            active_drivers = max(0, active_drivers * (1 - d_churn) + new_drivers)

            snaps.append({
                "month": month,
                "active_riders": round(active_riders, 1),
                "active_drivers": round(active_drivers, 1),
            })
        scenario_snaps[cor_name] = snaps

    sensitivity_results[scenario_name] = scenario_snaps

    # Restore channel conversion rates
    for i, ch in enumerate(CHANNELS):
        for key, val in orig_channels[i].items():
            ch[key] = val


# ── Corridor Comparison Scoring ──────────────────────────────────────

corridor_scores = {}
for cor_name, cor in CORRIDORS.items():
    scores = {}
    for tier in TIERS:
        snaps = all_results[tier["name"]][cor_name]
        # Time to critical mass (month number, or "never")
        critical_month = None
        for s in snaps:
            if s["critical_mass"]:
                critical_month = s["month"]
                break

        # Month 12 stats
        m12 = snaps[-1]
        total_spend = m12["cumulative_spend"]
        total_revenue = m12["cumulative_revenue"]
        roi = (total_revenue - total_spend) / total_spend if total_spend > 0 else float('inf')

        # Blended CAC
        total_riders_acquired = sum(s["total_new_riders"] for s in snaps)
        blended_cac = total_spend / total_riders_acquired if total_riders_acquired > 0 else 0

        # LTV:CAC
        ltv = ltv_data[cor_name]["ltv_6mo"]
        ltv_cac = ltv / blended_cac if blended_cac > 0 else float('inf')

        scores[tier["name"]] = {
            "critical_month": critical_month,
            "m12_riders": m12["active_riders"],
            "m12_drivers": m12["active_drivers"],
            "m12_match_rate": m12["match_rate"],
            "total_spend": total_spend,
            "total_revenue": total_revenue,
            "roi_12mo": roi,
            "blended_cac": round(blended_cac, 2),
            "ltv_cac": round(ltv_cac, 1) if ltv_cac < 1000 else ">100",
            "revenue_per_mktg_dollar": round(total_revenue / total_spend, 2) if total_spend > 0 else "∞",
        }
    corridor_scores[cor_name] = scores


# ── Print Summary ────────────────────────────────────────────────────

print("=" * 70)
print("MARKETING COST ANALYSIS — SIMULATION RESULTS")
print("=" * 70)

for tier in TIERS:
    print(f"\n{'─' * 60}")
    print(f"  {tier['name']} (${tier['monthly_spend']:,}/mo)")
    print(f"  {tier['description']}")
    print(f"{'─' * 60}")
    for cor_name in CORRIDORS:
        snaps = all_results[tier["name"]][cor_name]
        scores = corridor_scores[cor_name][tier["name"]]
        m12 = snaps[-1]
        print(f"\n  {cor_name} ({CORRIDORS[cor_name]['label']}):")
        print(f"    Month 12: {m12['active_riders']:.0f} riders, {m12['active_drivers']:.0f} drivers")
        print(f"    Match rate: {m12['match_rate']:.0%}")
        cm = scores["critical_month"]
        print(f"    Critical mass: {'Month ' + str(cm) if cm else 'Not reached in 12 months'}")
        print(f"    12-mo spend: ${scores['total_spend']:,.0f}")
        print(f"    12-mo revenue: ${scores['total_revenue']:,.0f}")
        print(f"    Blended CAC: ${scores['blended_cac']:.2f}")
        print(f"    LTV:CAC (6mo): {scores['ltv_cac']}")

print("\n\nChannel CAC Comparison (at $500/mo spend):")
print(f"  {'Channel':<28} {'Cor A CAC':>12} {'Cor A Riders':>14} {'Cor B CAC':>12} {'Cor B Riders':>14}")
for ch_id, data in channel_cac_data.items():
    a = data.get("Corridor A", {})
    b = data.get("Corridor B", {})
    a_cac = f"${a['cac']:.0f}" if a.get("cac") else "N/A"
    b_cac = f"${b['cac']:.0f}" if b.get("cac") else "N/A"
    a_rid = f"{a.get('riders_at_500', 0):.1f}"
    b_rid = f"{b.get('riders_at_500', 0):.1f}"
    print(f"  {data['name']:<28} {a_cac:>12} {a_rid:>14} {b_cac:>12} {b_rid:>14}")


# ── Build HTML Report ────────────────────────────────────────────────

ACCENT = "#6d28d9"
ACCENT_LIGHT = "#8b5cf6"

# Helper: corridor recommendation
# Score: (1) time-to-critical-mass at Tier 1, (2) revenue per $ at Tier 2, (3) strategic value
rec_scores = {}
for cor_name in CORRIDORS:
    t1_scores = corridor_scores[cor_name]["Tier 1: Minimal"]
    t2_scores = corridor_scores[cor_name]["Tier 2: Moderate"]
    cm = t1_scores["critical_month"]
    speed_score = (13 - cm) / 12 if cm else 0  # 0-1, higher=faster
    rev_per_dollar = t2_scores["revenue_per_mktg_dollar"] if isinstance(t2_scores["revenue_per_mktg_dollar"], float) else 10
    efficiency_score = min(rev_per_dollar / 5, 1.0)  # normalize to 0-1
    tam_score = CORRIDORS[cor_name]["tam"] / 20000  # normalize
    rec_scores[cor_name] = round(speed_score * 0.4 + efficiency_score * 0.3 + tam_score * 0.3, 3)

recommended_corridor = max(rec_scores, key=rec_scores.get)
second_corridor = [c for c in rec_scores if c != recommended_corridor][0]

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Analysis 6.1: Marketing Cost & Acquisition | rydlnk</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-annotation@3.0.1/dist/chartjs-plugin-annotation.min.js"></script>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0f172a; color: #e2e8f0; line-height: 1.6; }}
  .header {{ background: linear-gradient(135deg, #1e1338 0%, #0f172a 100%); padding: 2rem; border-bottom: 2px solid {ACCENT}; }}
  .header h1 {{ font-size: 1.8rem; color: {ACCENT_LIGHT}; }}
  .header .subtitle {{ color: #94a3b8; margin-top: 0.25rem; }}
  .container {{ max-width: 1200px; margin: 0 auto; padding: 1.5rem; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin: 1.5rem 0; }}
  .kpi {{ background: #1e293b; border-radius: 12px; padding: 1.25rem; border: 1px solid #334155; }}
  .kpi .value {{ font-size: 1.6rem; font-weight: 700; color: {ACCENT_LIGHT}; }}
  .kpi .label {{ font-size: 0.85rem; color: #94a3b8; margin-top: 0.25rem; }}
  .kpi .detail {{ font-size: 0.75rem; color: #64748b; margin-top: 0.5rem; }}
  .chart-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin: 1.5rem 0; }}
  .chart-box {{ background: #1e293b; border-radius: 12px; padding: 1.5rem; border: 1px solid #334155; }}
  .chart-box.full {{ grid-column: 1 / -1; }}
  .chart-box h3 {{ color: #f1f5f9; margin-bottom: 1rem; font-size: 1.05rem; }}
  .section {{ margin-top: 2rem; }}
  .section h2 {{ color: #f1f5f9; font-size: 1.3rem; margin-bottom: 0.5rem; padding-bottom: 0.5rem; border-bottom: 1px solid #334155; }}
  .insight {{ background: #1e1338; border-left: 4px solid {ACCENT}; padding: 1rem 1.25rem; border-radius: 0 8px 8px 0; margin: 1rem 0; }}
  .insight strong {{ color: {ACCENT_LIGHT}; }}
  .insight.green {{ background: #1e3a2f; border-left-color: #22c55e; }}
  .insight.green strong {{ color: #4ade80; }}
  .insight.yellow {{ background: #3a2f1e; border-left-color: #f59e0b; }}
  .insight.yellow strong {{ color: #fbbf24; }}
  .insight.red {{ background: #3a1e1e; border-left-color: #ef4444; }}
  .insight.red strong {{ color: #f87171; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; margin: 0.5rem 0; }}
  th {{ background: #334155; color: #cbd5e1; padding: 0.6rem 0.5rem; text-align: right; }}
  th:first-child {{ text-align: left; }}
  td {{ padding: 0.5rem 0.5rem; border-bottom: 1px solid #1e293b; text-align: right; }}
  td:first-child {{ text-align: left; }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 0.7rem; font-weight: 600; }}
  .badge-green {{ background: #14532d; color: #4ade80; }}
  .badge-yellow {{ background: #422006; color: #fbbf24; }}
  .badge-red {{ background: #450a0a; color: #f87171; }}
  .tier-cards {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin: 1rem 0; }}
  .tier-card {{ background: #1e293b; border-radius: 12px; padding: 1.25rem; border: 1px solid #334155; }}
  .tier-card h4 {{ color: {ACCENT_LIGHT}; font-size: 0.95rem; margin-bottom: 0.5rem; }}
  .tier-card .spend {{ font-size: 1.3rem; font-weight: 700; color: #f1f5f9; }}
  .tier-card .desc {{ font-size: 0.75rem; color: #94a3b8; margin-top: 0.5rem; }}
  @media (max-width: 900px) {{ .chart-row {{ grid-template-columns: 1fr; }} .tier-cards {{ grid-template-columns: 1fr 1fr; }} }}
  @media (max-width: 600px) {{ .tier-cards {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>

<div class="header">
  <div class="container">
    <h1>Analysis 6.1: Marketing Cost & Customer Acquisition</h1>
    <div class="subtitle">Channel cost modeling | 4 spend tiers | Rider + driver acquisition curves | Corridor launch comparison</div>
  </div>
</div>

<div class="container">
"""

# ── KPI Cards ────────────────────────────────────────────────────────
t2_a = corridor_scores["Corridor A"]["Tier 2: Moderate"]
t2_b = corridor_scores["Corridor B"]["Tier 2: Moderate"]
# Blended CAC across corridors at Tier 2
t2_total_spend = t2_a["total_spend"] + t2_b["total_spend"]
t2_total_riders = sum(s["total_new_riders"] for s in all_results["Tier 2: Moderate"]["Corridor A"]) + \
                  sum(s["total_new_riders"] for s in all_results["Tier 2: Moderate"]["Corridor B"])
blended_cac_t2 = t2_total_spend / t2_total_riders if t2_total_riders > 0 else 0

# Weeks to critical mass (recommended corridor, Tier 2)
rec_t2 = corridor_scores[recommended_corridor]["Tier 2: Moderate"]
cm_weeks = rec_t2["critical_month"] * 4.3 if rec_t2["critical_month"] else None

# LTV:CAC
ltv_6mo_rec = ltv_data[recommended_corridor]["ltv_6mo"]
ltv_cac_t2 = ltv_6mo_rec / blended_cac_t2 if blended_cac_t2 > 0 else 0

# 12-month ROI
total_rev_t2 = t2_a["total_revenue"] + t2_b["total_revenue"]
roi_t2 = (total_rev_t2 - t2_total_spend) / t2_total_spend if t2_total_spend > 0 else 0

html += f"""
<div class="kpi-grid">
  <div class="kpi">
    <div class="value">${blended_cac_t2:.0f}</div>
    <div class="label">Blended CAC (Tier 2)</div>
    <div class="detail">Both corridors, rider acquisition</div>
  </div>
  <div class="kpi">
    <div class="value">{'~' + str(int(cm_weeks)) + ' wks' if cm_weeks else 'N/A'}</div>
    <div class="label">Weeks to Critical Mass</div>
    <div class="detail">{recommended_corridor}, Tier 2</div>
  </div>
  <div class="kpi">
    <div class="value">{ltv_cac_t2:.1f}x</div>
    <div class="label">LTV:CAC Ratio (6mo)</div>
    <div class="detail">Target: >3.0x</div>
  </div>
  <div class="kpi">
    <div class="value">{roi_t2:.0%}</div>
    <div class="label">12-Month Marketing ROI</div>
    <div class="detail">${total_rev_t2:,.0f} rev / ${t2_total_spend:,.0f} spend</div>
  </div>
</div>
"""

# ── Tier Overview Cards ──────────────────────────────────────────────
html += """
<div class="section">
  <h2>Spend Tiers</h2>
</div>
<div class="tier-cards">
"""
for tier in TIERS:
    html += f"""
  <div class="tier-card">
    <h4>{tier['name']}</h4>
    <div class="spend">${tier['monthly_spend']:,}/mo</div>
    <div class="desc">{tier['description']}</div>
  </div>
"""
html += "</div>\n"

# ── Section 1: Channel Cost Matrix ───────────────────────────────────
html += """
<div class="section">
  <h2>1. Channel Cost Matrix</h2>
  <p style="font-size:0.85rem; color:#94a3b8; margin-bottom:1rem;">
    Estimated CAC per channel at $500/mo spend. Corridor weight reflects channel effectiveness for that market.
  </p>
</div>
<div class="chart-row">
  <div class="chart-box full">
    <table>
      <thead>
        <tr>
          <th style="text-align:left">Channel</th>
          <th>Type</th>
          <th>Corridor A CAC</th>
          <th>Cor A Riders/mo</th>
          <th>Corridor B CAC</th>
          <th>Cor B Riders/mo</th>
          <th>Acquires</th>
        </tr>
      </thead>
      <tbody>
"""

for ch_id, data in channel_cac_data.items():
    a = data.get("Corridor A", {})
    b = data.get("Corridor B", {})
    a_cac_str = f"${a['cac']:.0f}" if a.get("cac") else "N/A"
    b_cac_str = f"${b['cac']:.0f}" if b.get("cac") else "N/A"
    a_cac_val = a.get("cac", 9999)
    b_cac_val = b.get("cac", 9999)
    a_badge = "badge-green" if a_cac_val and a_cac_val < 30 else ("badge-yellow" if a_cac_val and a_cac_val < 60 else "badge-red")
    b_badge = "badge-green" if b_cac_val and b_cac_val < 30 else ("badge-yellow" if b_cac_val and b_cac_val < 60 else "badge-red")
    html += f"""        <tr>
          <td style="text-align:left">{data['name']}</td>
          <td>{data['type']}</td>
          <td><span class="badge {a_badge}">{a_cac_str}</span></td>
          <td>{a.get('riders_at_500', 0):.1f}</td>
          <td><span class="badge {b_badge}">{b_cac_str}</span></td>
          <td>{b.get('riders_at_500', 0):.1f}</td>
          <td>{data['acquires']}</td>
        </tr>
"""

html += """      </tbody>
    </table>
  </div>
</div>
"""

# Channel CAC bar chart
ch_names_json = json.dumps([ch["name"] for ch in CHANNELS])
ch_cac_a_json = json.dumps([channel_cac_data[ch["id"]].get("Corridor A", {}).get("cac") or 0 for ch in CHANNELS])
ch_cac_b_json = json.dumps([channel_cac_data[ch["id"]].get("Corridor B", {}).get("cac") or 0 for ch in CHANNELS])

html += """
<div class="chart-row">
  <div class="chart-box full">
    <h3>CAC by Channel ($500/mo spend)</h3>
    <canvas id="cacChart" height="70"></canvas>
  </div>
</div>
"""

# ── Section 2: Tier Comparison — Acquisition Curves ──────────────────
html += """
<div class="section">
  <h2>2. Tier Comparison: Rider & Driver Acquisition</h2>
  <p style="font-size:0.85rem; color:#94a3b8; margin-bottom:1rem;">
    12-month projection of active riders (solid) and drivers (dashed) per tier.
    Horizontal line = critical mass threshold (30 riders + 10 drivers + 80% match rate).
    Churn: 15%/mo riders, 20%/mo drivers.
  </p>
</div>
"""

# Create 4 chart panels (one per tier)
for tier in TIERS:
    tier_key = tier["name"]
    html += """
<div class="chart-row">
"""
    for cor_name, cor in CORRIDORS.items():
        snaps = all_results[tier_key][cor_name]
        m12 = snaps[-1]
        scores = corridor_scores[cor_name][tier_key]
        cm = scores["critical_month"]
        cm_str = f"Month {cm}" if cm else "Not reached"

        html += f"""
  <div class="chart-box">
    <h3>{tier_key} — {cor_name}</h3>
    <p style="font-size:0.78rem; color:#94a3b8;">
      M12: {m12['active_riders']:.0f} riders, {m12['active_drivers']:.0f} drivers, {m12['match_rate']:.0%} match |
      Critical mass: <strong style="color:{'#4ade80' if cm else '#f87171'};">{cm_str}</strong>
    </p>
    <canvas id="tier_{tier_key.split(':')[0].strip().replace(' ', '')}_{cor_name.replace(' ', '_')}" height="140"></canvas>
  </div>
"""
    html += "</div>\n"

# Tier comparison summary table
html += """
<div class="chart-row">
  <div class="chart-box full">
    <h3>Tier Comparison Summary</h3>
    <table>
      <thead>
        <tr>
          <th style="text-align:left">Tier</th>
          <th>$/mo</th>
          <th>Cor A Critical Mass</th>
          <th>Cor A M12 Riders</th>
          <th>Cor B Critical Mass</th>
          <th>Cor B M12 Riders</th>
          <th>12-mo Total Spend</th>
          <th>12-mo Total Revenue</th>
        </tr>
      </thead>
      <tbody>
"""
for tier in TIERS:
    a_s = corridor_scores["Corridor A"][tier["name"]]
    b_s = corridor_scores["Corridor B"][tier["name"]]
    a_cm = f"Month {a_s['critical_month']}" if a_s["critical_month"] else '<span class="badge badge-red">Never</span>'
    b_cm = f"Month {b_s['critical_month']}" if b_s["critical_month"] else '<span class="badge badge-red">Never</span>'
    total_spend = a_s["total_spend"] + b_s["total_spend"]
    total_rev = a_s["total_revenue"] + b_s["total_revenue"]
    html += f"""        <tr>
          <td style="text-align:left">{tier['name']}</td>
          <td>${tier['monthly_spend']:,}</td>
          <td>{a_cm}</td>
          <td>{a_s['m12_riders']:.0f}</td>
          <td>{b_cm}</td>
          <td>{b_s['m12_riders']:.0f}</td>
          <td>${total_spend:,.0f}</td>
          <td>${total_rev:,.0f}</td>
        </tr>
"""
html += """      </tbody>
    </table>
  </div>
</div>
"""

# ── Section 3: Corridor Launch Comparison ────────────────────────────
html += f"""
<div class="section">
  <h2>3. Corridor Launch Recommendation</h2>
</div>
<div class="insight{'green' if recommended_corridor == 'Corridor B' else ''}">
  <strong>Recommendation: Launch {recommended_corridor} ({CORRIDORS[recommended_corridor]['label']}) first.</strong><br>
  Score: {rec_scores[recommended_corridor]:.3f} vs {rec_scores[second_corridor]:.3f} for {second_corridor}.<br>
  Scoring weights: Speed to critical mass (40%), Revenue per marketing dollar (30%), TAM size (30%).
</div>

<div class="chart-row">
  <div class="chart-box">
    <h3>Corridor Scoring Breakdown</h3>
    <table>
      <thead><tr><th style="text-align:left">Factor</th><th>Corridor A</th><th>Corridor B</th></tr></thead>
      <tbody>
        <tr>
          <td style="text-align:left">TAM</td>
          <td>{CORRIDORS['Corridor A']['tam']:,}</td>
          <td>{CORRIDORS['Corridor B']['tam']:,}</td>
        </tr>
        <tr>
          <td style="text-align:left">Net/trip</td>
          <td>${CORRIDORS['Corridor A']['net_per_trip']:.2f}</td>
          <td>${CORRIDORS['Corridor B']['net_per_trip']:.2f}</td>
        </tr>
        <tr>
          <td style="text-align:left">Tier 2 Blended CAC</td>
          <td>${corridor_scores['Corridor A']['Tier 2: Moderate']['blended_cac']:.2f}</td>
          <td>${corridor_scores['Corridor B']['Tier 2: Moderate']['blended_cac']:.2f}</td>
        </tr>
        <tr>
          <td style="text-align:left">LTV:CAC (6mo)</td>
          <td>{corridor_scores['Corridor A']['Tier 2: Moderate']['ltv_cac']}</td>
          <td>{corridor_scores['Corridor B']['Tier 2: Moderate']['ltv_cac']}</td>
        </tr>
        <tr>
          <td style="text-align:left">Tier 1 Critical Mass</td>
          <td>{'Month ' + str(corridor_scores['Corridor A']['Tier 1: Minimal']['critical_month']) if corridor_scores['Corridor A']['Tier 1: Minimal']['critical_month'] else 'Never'}</td>
          <td>{'Month ' + str(corridor_scores['Corridor B']['Tier 1: Minimal']['critical_month']) if corridor_scores['Corridor B']['Tier 1: Minimal']['critical_month'] else 'Never'}</td>
        </tr>
        <tr style="font-weight:700; border-top: 2px solid #334155;">
          <td style="text-align:left">Composite Score</td>
          <td style="color:{'#4ade80' if recommended_corridor == 'Corridor A' else '#94a3b8'};">{rec_scores['Corridor A']:.3f}</td>
          <td style="color:{'#4ade80' if recommended_corridor == 'Corridor B' else '#94a3b8'};">{rec_scores['Corridor B']:.3f}</td>
        </tr>
      </tbody>
    </table>
  </div>
  <div class="chart-box">
    <h3>Time to Critical Mass by Tier</h3>
    <canvas id="criticalMassChart" height="180"></canvas>
  </div>
</div>
"""

# ── Section 4: Referral / Viral Modeling ─────────────────────────────
html += """
<div class="section">
  <h2>4. Referral / Viral Growth Modeling</h2>
  <p style="font-size:0.85rem; color:#94a3b8; margin-bottom:1rem;">
    Starting from 30 active users, modeling growth under 3 viral coefficient scenarios.
    Viral coefficient (k) = avg referrals per user &times; referral conversion rate.
    Net growth = new referrals &minus; churn (15%/mo).
  </p>
</div>
<div class="chart-row">
  <div class="chart-box full">
    <h3>User Growth Under Referral Scenarios</h3>
    <canvas id="viralChart" height="80"></canvas>
  </div>
</div>
"""

# ── Section 5: Break-Even Timeline ───────────────────────────────────
html += """
<div class="section">
  <h2>5. Marketing Break-Even Timeline</h2>
  <p style="font-size:0.85rem; color:#94a3b8; margin-bottom:1rem;">
    Cumulative marketing spend vs cumulative platform revenue. The crossover point is when marketing has paid for itself.
  </p>
</div>
<div class="chart-row">
  <div class="chart-box full">
    <h3>Cumulative Spend vs Revenue (Both Corridors Combined)</h3>
    <canvas id="breakEvenTimeline" height="90"></canvas>
  </div>
</div>
"""

# ── Section 6: Driver Acquisition Focus ──────────────────────────────
html += """
<div class="section">
  <h2>6. Driver Acquisition</h2>
"""

# Driver-specific insight
html += """
  <div class="insight yellow">
    <strong>Driver acquisition is the harder side.</strong> Industry driver CAC is 3-5x rider CAC.
    At Tier 2, driver acquisition comes primarily from "both" channels (flyers, community, referrals)
    plus organic word-of-mouth (~2/month baseline). The target ratio is 1 driver per 3-4 riders.
  </div>
</div>
<div class="chart-row">
  <div class="chart-box full">
    <h3>Rider:Driver Ratio Over Time (Tier 2)</h3>
    <canvas id="driverRatioChart" height="80"></canvas>
  </div>
</div>
"""

# ── Section 7: Sensitivity Analysis ──────────────────────────────────
html += """
<div class="section">
  <h2>7. Sensitivity Analysis (Tier 2)</h2>
  <p style="font-size:0.85rem; color:#94a3b8; margin-bottom:1rem;">
    How do results change if our assumptions are wrong? Testing: 2x CAC (half conversion rates), 2x churn, and both combined.
  </p>
</div>
<div class="chart-row">
"""

for cor_name in CORRIDORS:
    html += f"""
  <div class="chart-box">
    <h3>{cor_name}: Rider Growth Under Stress</h3>
    <canvas id="sensitivity_{cor_name.replace(' ', '_')}" height="160"></canvas>
  </div>
"""

html += "</div>\n"

# Sensitivity summary table
html += """
<div class="chart-row">
  <div class="chart-box full">
    <h3>Month 12 Active Riders Under Stress Scenarios (Tier 2)</h3>
    <table>
      <thead>
        <tr>
          <th style="text-align:left">Scenario</th>
          <th>Corridor A Riders</th>
          <th>Corridor B Riders</th>
        </tr>
      </thead>
      <tbody>
"""
for sc_name, sc_data in sensitivity_results.items():
    a_r = sc_data["Corridor A"][-1]["active_riders"]
    b_r = sc_data["Corridor B"][-1]["active_riders"]
    html += f"""        <tr>
          <td style="text-align:left">{sc_name}</td>
          <td>{a_r:.0f}</td>
          <td>{b_r:.0f}</td>
        </tr>
"""
html += """      </tbody>
    </table>
  </div>
</div>
"""

# ── LTV Table ────────────────────────────────────────────────────────
html += f"""
<div class="section">
  <h2>8. Unit Economics: LTV & Payback</h2>
</div>
<div class="chart-row">
  <div class="chart-box full">
    <table>
      <thead>
        <tr>
          <th style="text-align:left">Metric</th>
          <th>Corridor A (14mi, blended ${CORRIDORS['Corridor A']['blended_rider_price']}/ride)</th>
          <th>Corridor B (11mi, blended ${CORRIDORS['Corridor B']['blended_rider_price']}/ride)</th>
        </tr>
      </thead>
      <tbody>
"""
for cor_name, cor in CORRIDORS.items():
    ltv6 = ltv_data[cor_name]["ltv_6mo"]
    ltv12 = ltv_data[cor_name]["ltv_12mo"]

econ_a = CORRIDORS['Corridor A']['econ']
econ_b = CORRIDORS['Corridor B']['econ']
html += f"""
        <tr><td style="text-align:left; font-weight:600; color:#64748b;" colspan="3">Pricing (from driver pay formula: $2 + $0.70/mi + $0.18/min + $1/pickup)</td></tr>
        <tr><td style="text-align:left">Solo rider price (15% off)</td><td>${econ_a['solo_rider_price']:.2f}</td><td>${econ_b['solo_rider_price']:.2f}</td></tr>
        <tr><td style="text-align:left">2-rider price (each)</td><td>${econ_a['two_rider_price']:.2f}</td><td>${econ_b['two_rider_price']:.2f}</td></tr>
        <tr><td style="text-align:left">3-rider price (each)</td><td>${econ_a['three_rider_price']:.2f}</td><td>${econ_b['three_rider_price']:.2f}</td></tr>
        <tr><td style="text-align:left">Blended avg rider price (30/60/10 mix)</td><td style="color:#60a5fa;">${econ_a['blended_rider_price']:.2f}</td><td style="color:#60a5fa;">${econ_b['blended_rider_price']:.2f}</td></tr>
        <tr><td style="text-align:left; font-weight:600; color:#64748b;" colspan="3">Platform Unit Economics</td></tr>
        <tr><td style="text-align:left">Blended net per rider-trip</td><td>${CORRIDORS['Corridor A']['net_per_trip']:.2f}</td><td>${CORRIDORS['Corridor B']['net_per_trip']:.2f}</td></tr>
        <tr><td style="text-align:left">Trips/day (round trip)</td><td>2</td><td>2</td></tr>
        <tr><td style="text-align:left">Working days/month</td><td>22</td><td>22</td></tr>
        <tr><td style="text-align:left">LTV (6 months)</td><td style="color:#4ade80;">${ltv_data['Corridor A']['ltv_6mo']:.2f}</td><td style="color:#4ade80;">${ltv_data['Corridor B']['ltv_6mo']:.2f}</td></tr>
        <tr><td style="text-align:left">LTV (12 months)</td><td style="color:#4ade80;">${ltv_data['Corridor A']['ltv_12mo']:.2f}</td><td style="color:#4ade80;">${ltv_data['Corridor B']['ltv_12mo']:.2f}</td></tr>
        <tr><td style="text-align:left">Tier 2 Blended CAC</td><td>${corridor_scores['Corridor A']['Tier 2: Moderate']['blended_cac']:.2f}</td><td>${corridor_scores['Corridor B']['Tier 2: Moderate']['blended_cac']:.2f}</td></tr>
        <tr style="font-weight:700; border-top: 2px solid #334155;">
          <td style="text-align:left">LTV:CAC (6mo)</td>
          <td style="color:#4ade80;">{corridor_scores['Corridor A']['Tier 2: Moderate']['ltv_cac']}x</td>
          <td style="color:#4ade80;">{corridor_scores['Corridor B']['Tier 2: Moderate']['ltv_cac']}x</td>
        </tr>
      </tbody>
    </table>
  </div>
</div>
"""

# ── Footer ───────────────────────────────────────────────────────────
html += """
<div style="margin-top:3rem; padding:1.5rem; text-align:center; color:#64748b; font-size:0.75rem; border-top:1px solid #334155;">
  Analysis 6.1 | rydlnk Marketing Cost & Acquisition Modeling | Generated with Python (stdlib only)<br>
  Pricing: Driver pay formula ($2 + $0.70/mi + $0.18/min + $1/pickup), 30/60/10 solo/2-rider/3-rider mix, 15% solo discount<br>
  Assumptions: Rider churn 15%/mo, Driver churn 20%/mo, Matching efficiency 60%, Driver CAC ~3.5x rider CAC<br>
  Channel cost benchmarks based on Utah market digital advertising rates and local media pricing
</div>
"""

# ── JavaScript Charts ────────────────────────────────────────────────
html += "\n<script>\n"

# Chart defaults
html += """
Chart.defaults.color = '#94a3b8';
Chart.defaults.borderColor = '#334155';
Chart.defaults.font.family = "-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif";
"""

# 1. Channel CAC bar chart
html += f"""
new Chart(document.getElementById('cacChart'), {{
  type: 'bar',
  data: {{
    labels: {ch_names_json},
    datasets: [
      {{ label: 'Corridor A CAC', data: {ch_cac_a_json}, backgroundColor: '#3b82f680', borderColor: '#3b82f6', borderWidth: 1 }},
      {{ label: 'Corridor B CAC', data: {ch_cac_b_json}, backgroundColor: '#f59e0b80', borderColor: '#f59e0b', borderWidth: 1 }},
    ]
  }},
  options: {{
    responsive: true,
    plugins: {{ legend: {{ position: 'top' }} }},
    scales: {{
      y: {{ title: {{ display: true, text: 'CAC ($)' }}, beginAtZero: true }}
    }}
  }}
}});
"""

# 2. Tier acquisition curves (8 charts: 4 tiers x 2 corridors)
for tier in TIERS:
    tier_key = tier["name"]
    tier_id = tier_key.split(":")[0].strip().replace(" ", "")
    for cor_name, cor in CORRIDORS.items():
        snaps = all_results[tier_key][cor_name]
        months = json.dumps([s["month"] for s in snaps])
        riders = json.dumps([s["active_riders"] for s in snaps])
        drivers = json.dumps([s["active_drivers"] for s in snaps])
        canvas_id = f"tier_{tier_id}_{cor_name.replace(' ', '_')}"

        html += f"""
new Chart(document.getElementById('{canvas_id}'), {{
  type: 'line',
  data: {{
    labels: {months},
    datasets: [
      {{ label: 'Active Riders', data: {riders}, borderColor: '{cor['color']}', backgroundColor: '{cor['color']}20', fill: true, pointRadius: 2, borderWidth: 2, tension: 0.3 }},
      {{ label: 'Active Drivers', data: {drivers}, borderColor: '#22c55e', borderDash: [6, 3], pointRadius: 2, borderWidth: 2, tension: 0.3 }},
    ]
  }},
  options: {{
    responsive: true,
    plugins: {{
      legend: {{ position: 'top', labels: {{ boxWidth: 12 }} }},
      annotation: {{
        annotations: {{
          critRiders: {{ type: 'line', yMin: {CRITICAL_MASS_RIDERS}, yMax: {CRITICAL_MASS_RIDERS}, borderColor: '#f8717180', borderWidth: 1, borderDash: [4, 4], label: {{ display: true, content: '30 riders', position: 'end', font: {{ size: 9 }}, color: '#f87171' }} }},
          critDrivers: {{ type: 'line', yMin: {CRITICAL_MASS_DRIVERS}, yMax: {CRITICAL_MASS_DRIVERS}, borderColor: '#4ade8060', borderWidth: 1, borderDash: [4, 4] }},
        }}
      }}
    }},
    scales: {{
      y: {{ title: {{ display: true, text: 'Active Users' }}, beginAtZero: true }},
      x: {{ title: {{ display: true, text: 'Month' }} }}
    }}
  }}
}});
"""

# 3. Critical mass comparison chart
cm_tier_labels = json.dumps([t["name"].split(":")[0].strip() + ": $" + str(t["monthly_spend"]) for t in TIERS])
cm_a_months = json.dumps([corridor_scores["Corridor A"][t["name"]]["critical_month"] or 13 for t in TIERS])
cm_b_months = json.dumps([corridor_scores["Corridor B"][t["name"]]["critical_month"] or 13 for t in TIERS])

html += f"""
new Chart(document.getElementById('criticalMassChart'), {{
  type: 'bar',
  data: {{
    labels: {cm_tier_labels},
    datasets: [
      {{ label: 'Corridor A', data: {cm_a_months}, backgroundColor: '#3b82f6', borderRadius: 4 }},
      {{ label: 'Corridor B', data: {cm_b_months}, backgroundColor: '#f59e0b', borderRadius: 4 }},
    ]
  }},
  options: {{
    responsive: true,
    indexAxis: 'y',
    plugins: {{ legend: {{ position: 'top' }} }},
    scales: {{
      x: {{ title: {{ display: true, text: 'Months to Critical Mass (13 = never)' }}, min: 0, max: 13 }}
    }}
  }}
}});
"""

# 4. Viral growth chart
viral_labels = json.dumps(list(range(0, 13)))
viral_datasets = []
viral_colors = ["#f87171", "#fbbf24", "#4ade80"]
for i, (label, data) in enumerate(viral_scenarios.items()):
    viral_datasets.append(
        f"{{ label: '{label}', data: {json.dumps(data)}, borderColor: '{viral_colors[i]}', pointRadius: 2, borderWidth: 2, tension: 0.3 }}"
    )

html += f"""
new Chart(document.getElementById('viralChart'), {{
  type: 'line',
  data: {{
    labels: {viral_labels},
    datasets: [{', '.join(viral_datasets)}]
  }},
  options: {{
    responsive: true,
    plugins: {{ legend: {{ position: 'top' }} }},
    scales: {{
      y: {{ title: {{ display: true, text: 'Active Users' }}, beginAtZero: true }},
      x: {{ title: {{ display: true, text: 'Month' }} }}
    }}
  }}
}});
"""

# 5. Break-even timeline (combined both corridors per tier)
be_months = json.dumps(list(range(1, 13)))
be_datasets = []
tier_colors = ["#94a3b8", "#60a5fa", ACCENT_LIGHT, "#f59e0b"]
for i, tier in enumerate(TIERS):
    # Combined spend and revenue
    a_snaps = all_results[tier["name"]]["Corridor A"]
    b_snaps = all_results[tier["name"]]["Corridor B"]
    combined_spend = [round(a_snaps[m]["cumulative_spend"] + b_snaps[m]["cumulative_spend"], 0) for m in range(12)]
    combined_rev = [round(a_snaps[m]["cumulative_revenue"] + b_snaps[m]["cumulative_revenue"], 0) for m in range(12)]
    short_name = tier["name"].split(":")[0].strip()

    be_datasets.append(
        f"{{ label: '{short_name} Spend', data: {json.dumps(combined_spend)}, borderColor: '{tier_colors[i]}', borderDash: [6, 3], pointRadius: 0, borderWidth: 1.5 }}"
    )
    be_datasets.append(
        f"{{ label: '{short_name} Revenue', data: {json.dumps(combined_rev)}, borderColor: '{tier_colors[i]}', pointRadius: 2, borderWidth: 2, tension: 0.3 }}"
    )

html += f"""
new Chart(document.getElementById('breakEvenTimeline'), {{
  type: 'line',
  data: {{
    labels: {be_months},
    datasets: [{', '.join(be_datasets)}]
  }},
  options: {{
    responsive: true,
    plugins: {{ legend: {{ position: 'top', labels: {{ boxWidth: 12, font: {{ size: 10 }} }} }} }},
    scales: {{
      y: {{ title: {{ display: true, text: 'Cumulative $' }}, beginAtZero: true }},
      x: {{ title: {{ display: true, text: 'Month' }} }}
    }}
  }}
}});
"""

# 6. Driver ratio chart (Tier 2)
dr_months = json.dumps(list(range(1, 13)))
dr_datasets = []
for cor_name, cor in CORRIDORS.items():
    snaps = all_results["Tier 2: Moderate"][cor_name]
    ratios = [round(s["active_riders"] / s["active_drivers"], 1) if s["active_drivers"] > 0 else 0 for s in snaps]
    dr_datasets.append(
        f"{{ label: '{cor_name}', data: {json.dumps(ratios)}, borderColor: '{cor['color']}', pointRadius: 2, borderWidth: 2, tension: 0.3 }}"
    )

html += f"""
new Chart(document.getElementById('driverRatioChart'), {{
  type: 'line',
  data: {{
    labels: {dr_months},
    datasets: [{', '.join(dr_datasets)}]
  }},
  options: {{
    responsive: true,
    plugins: {{
      legend: {{ position: 'top' }},
      annotation: {{
        annotations: {{
          target: {{ type: 'box', yMin: 3, yMax: 4, backgroundColor: '#4ade8010', borderColor: '#4ade8040', borderWidth: 1, label: {{ display: true, content: 'Target 3:1-4:1', position: 'start', font: {{ size: 9 }}, color: '#4ade80' }} }}
        }}
      }}
    }},
    scales: {{
      y: {{ title: {{ display: true, text: 'Riders per Driver' }}, beginAtZero: true }},
      x: {{ title: {{ display: true, text: 'Month' }} }}
    }}
  }}
}});
"""

# 7. Sensitivity charts
sens_colors = {"Base Case": "#4ade80", "2x CAC (half conversions)": "#fbbf24", "2x Churn": "#f97316", "Worst Case (2x CAC + 2x Churn)": "#f87171"}
for cor_name in CORRIDORS:
    canvas_id = f"sensitivity_{cor_name.replace(' ', '_')}"
    sens_datasets = []
    for sc_name, sc_data in sensitivity_results.items():
        riders = [s["active_riders"] for s in sc_data[cor_name]]
        sens_datasets.append(
            f"{{ label: '{sc_name}', data: {json.dumps(riders)}, borderColor: '{sens_colors[sc_name]}', pointRadius: 1, borderWidth: 2, tension: 0.3 }}"
        )
    html += f"""
new Chart(document.getElementById('{canvas_id}'), {{
  type: 'line',
  data: {{
    labels: {json.dumps(list(range(1, 13)))},
    datasets: [{', '.join(sens_datasets)}]
  }},
  options: {{
    responsive: true,
    plugins: {{ legend: {{ position: 'top', labels: {{ boxWidth: 10, font: {{ size: 9 }} }} }} }},
    scales: {{
      y: {{ title: {{ display: true, text: 'Active Riders' }}, beginAtZero: true }},
      x: {{ title: {{ display: true, text: 'Month' }} }}
    }}
  }}
}});
"""

html += "\n</script>\n"
html += "</div>\n</body>\n</html>"

# ── Write HTML ───────────────────────────────────────────────────────
output_path = DATA_DIR / "03_Reports_Output" / "analysis_6_1_marketing_cost.html"
with open(output_path, "w") as f:
    f.write(html)

print(f"\nHTML report written to: {output_path}")
print(f"  File size: {output_path.stat().st_size / 1024:.0f} KB")
