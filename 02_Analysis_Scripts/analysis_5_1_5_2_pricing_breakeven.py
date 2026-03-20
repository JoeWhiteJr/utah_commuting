"""
Analysis 5.1 + 5.2: Pricing Sensitivity, Break-Even, and Monte Carlo Revenue Simulation
The "when do we make money" analysis.

5.1: Price-demand curves, revenue-maximizing price per corridor
5.2: Monte Carlo simulation (10,000 iterations), break-even analysis, unit economics

Input: TAM data from Analysis 2.1
Output: analysis_5_1_5_2_pricing.html
"""

import json
import math
import random
from pathlib import Path

DATA_DIR = Path("/home/joe/Utah_Commuting")
random.seed(42)

# ── Constants ────────────────────────────────────────────────────────
PLATFORM_FEE = 0.25          # rydlnk keeps 25%
WORKING_DAYS_MONTH = 22
WORKING_DAYS_YEAR = 260
N_SIMULATIONS = 10000

# ── Corridor Parameters ──────────────────────────────────────────────
corridors = {
    "Corridor A: Eagle Mtn/Saratoga → Lehi": {
        "short": "Corridor A",
        "color": "#3b82f6",
        "tam": 4444,
        "base_price": 7.00,
        "base_demand_at_zero": 350,        # theoretical max daily riders at $0
        "price_elasticity": -0.15,          # demand drops ~15% per $1 increase
        "mc_daily_rides": (30, 80, 200),    # triangular: min, mode, max
        "mc_avg_fare": (7.00, 1.50),        # normal: mean, std
        "mc_show_rate": (8, 2),             # beta: alpha, beta (mean=0.8)
        "mc_monthly_growth": (0.08, 0.03),  # normal: mean, std
    },
    "Corridor B: WVC → SLC": {
        "short": "Corridor B",
        "color": "#f59e0b",
        "tam": 18614,
        "base_price": 3.50,
        "base_demand_at_zero": 900,
        "price_elasticity": -0.25,          # more price-sensitive
        "mc_daily_rides": (50, 150, 400),
        "mc_avg_fare": (3.50, 0.75),
        "mc_show_rate": (7, 3),             # mean=0.7
        "mc_monthly_growth": (0.10, 0.04),
    },
}

# ── Monthly operating costs (estimates) ──────────────────────────────
MONTHLY_COSTS = {
    "Cloud/Infra (AWS/Vercel)": 500,
    "Twilio SMS/Comms": 300,
    "Payment Processing (Stripe)": 200,     # on top of percentage
    "Insurance (per-trip liability)": 800,
    "Marketing/User Acquisition": 2000,
    "Customer Support (bilingual)": 1500,
    "Misc/Legal/Accounting": 500,
}
TOTAL_MONTHLY_FIXED = sum(MONTHLY_COSTS.values())

# Variable cost per trip (payment processing %)
VARIABLE_COST_PER_TRIP_PCT = 0.029  # Stripe 2.9%

# Founder salaries (not included in break-even — bootstrapped)
FOUNDER_SALARY_NOTE = "Founders taking $0 salary during Year 1"

print(f"Monthly fixed costs: ${TOTAL_MONTHLY_FIXED:,}")
print(f"Variable cost per trip: {VARIABLE_COST_PER_TRIP_PCT*100:.1f}% of gross fare")

# ── 5.1: Price Sensitivity ───────────────────────────────────────────

def demand_model(price, base_demand, elasticity):
    """Log-linear demand: Q = Q0 * e^(elasticity * price)"""
    return base_demand * math.exp(elasticity * price)

price_range = [p / 10 for p in range(10, 151)]  # $1.00 to $15.00

price_analysis = {}
for name, c in corridors.items():
    results = []
    for price in price_range:
        riders = demand_model(price, c["base_demand_at_zero"], c["price_elasticity"])
        daily_trips = riders * 2  # round trips
        gross_daily = daily_trips * price
        platform_daily = gross_daily * PLATFORM_FEE
        variable_cost = gross_daily * VARIABLE_COST_PER_TRIP_PCT
        net_daily = platform_daily - variable_cost

        results.append({
            "price": price,
            "riders": round(riders, 1),
            "daily_trips": round(daily_trips, 1),
            "gross_daily": round(gross_daily, 2),
            "platform_daily": round(platform_daily, 2),
            "net_daily": round(net_daily, 2),
            "platform_monthly": round(net_daily * WORKING_DAYS_MONTH, 2),
            "platform_annual": round(net_daily * WORKING_DAYS_YEAR, 2),
        })

    # Find optimal price (max net daily revenue)
    optimal = max(results, key=lambda x: x["net_daily"])
    price_analysis[name] = {
        "results": results,
        "optimal": optimal,
        "short": c["short"],
        "color": c["color"],
    }

    print(f"\n{c['short']}: Optimal price = ${optimal['price']:.2f}")
    print(f"  At optimal: {optimal['riders']:.0f} riders/day, ${optimal['platform_daily']:.0f}/day platform, ${optimal['platform_annual']:,.0f}/yr")
    print(f"  At base price ${c['base_price']:.2f}: {demand_model(c['base_price'], c['base_demand_at_zero'], c['price_elasticity']):.0f} riders/day")

# ── 5.2: Monte Carlo Simulation ─────────────────────────────────────

def triangular(mn, mode, mx):
    return random.triangular(mn, mx, mode)

def normal_clamped(mean, std, floor=None):
    v = random.gauss(mean, std)
    if floor is not None:
        v = max(v, floor)
    return v

def beta_sample(alpha, beta_param):
    # Using gamma distribution to generate beta samples
    x = sum(-math.log(max(random.random(), 1e-10)) for _ in range(alpha))
    y = sum(-math.log(max(random.random(), 1e-10)) for _ in range(beta_param))
    return x / (x + y) if (x + y) > 0 else 0.5

mc_results = {}
for name, c in corridors.items():
    annual_revenues = []
    monthly_trajectories = []

    for sim in range(N_SIMULATIONS):
        annual_rev = 0
        monthly_revs = []

        # Draw initial daily rides
        base_rides = triangular(*c["mc_daily_rides"])

        for month in range(12):
            # Monthly growth rate
            growth = normal_clamped(c["mc_monthly_growth"][0], c["mc_monthly_growth"][1], floor=-0.05)
            current_rides = base_rides * (1 + growth) ** month

            # Fare variation
            fare = max(normal_clamped(c["mc_avg_fare"][0], c["mc_avg_fare"][1]), 1.0)

            # Driver show rate
            show_rate = beta_sample(c["mc_show_rate"][0], c["mc_show_rate"][1])

            # Monthly revenue
            effective_rides = current_rides * show_rate
            daily_trips = effective_rides * 2  # round trips
            gross_daily = daily_trips * fare
            platform_daily = gross_daily * PLATFORM_FEE
            variable_daily = gross_daily * VARIABLE_COST_PER_TRIP_PCT
            net_daily = platform_daily - variable_daily

            monthly_rev = net_daily * WORKING_DAYS_MONTH
            annual_rev += monthly_rev
            monthly_revs.append(monthly_rev)

        annual_revenues.append(annual_rev)
        if sim < 100:  # save first 100 trajectories for visualization
            monthly_trajectories.append(monthly_revs)

    # Statistics
    annual_revenues.sort()
    n = len(annual_revenues)
    median = annual_revenues[n // 2]
    p10 = annual_revenues[int(n * 0.10)]
    p25 = annual_revenues[int(n * 0.25)]
    p75 = annual_revenues[int(n * 0.75)]
    p90 = annual_revenues[int(n * 0.90)]
    mean = sum(annual_revenues) / n
    prob_100k = sum(1 for r in annual_revenues if r > 100000) / n
    prob_250k = sum(1 for r in annual_revenues if r > 250000) / n
    prob_positive = sum(1 for r in annual_revenues if r > 0) / n

    mc_results[name] = {
        "short": c["short"],
        "color": c["color"],
        "revenues": annual_revenues,
        "trajectories": monthly_trajectories,
        "median": median,
        "mean": mean,
        "p10": p10,
        "p25": p25,
        "p75": p75,
        "p90": p90,
        "prob_100k": prob_100k,
        "prob_250k": prob_250k,
        "min": annual_revenues[0],
        "max": annual_revenues[-1],
    }

    print(f"\n{c['short']} Monte Carlo ({N_SIMULATIONS:,} simulations):")
    print(f"  Median annual platform revenue: ${median:,.0f}")
    print(f"  Mean: ${mean:,.0f}")
    print(f"  10th-90th percentile: ${p10:,.0f} — ${p90:,.0f}")
    print(f"  P(>$100K): {prob_100k:.1%}")
    print(f"  P(>$250K): {prob_250k:.1%}")

# Combined
combined = [mc_results[list(corridors.keys())[0]]["revenues"][i] +
            mc_results[list(corridors.keys())[1]]["revenues"][i]
            for i in range(N_SIMULATIONS)]
combined.sort()
comb_median = combined[N_SIMULATIONS // 2]
comb_p10 = combined[int(N_SIMULATIONS * 0.10)]
comb_p90 = combined[int(N_SIMULATIONS * 0.90)]
comb_prob_100k = sum(1 for r in combined if r > 100000) / N_SIMULATIONS
comb_prob_250k = sum(1 for r in combined if r > 250000) / N_SIMULATIONS
comb_prob_500k = sum(1 for r in combined if r > 500000) / N_SIMULATIONS

print(f"\nCOMBINED (Both Corridors):")
print(f"  Median: ${comb_median:,.0f}")
print(f"  10th-90th: ${comb_p10:,.0f} — ${comb_p90:,.0f}")
print(f"  P(>$100K): {comb_prob_100k:.1%}")
print(f"  P(>$250K): {comb_prob_250k:.1%}")
print(f"  P(>$500K): {comb_prob_500k:.1%}")

# ── Break-Even Analysis ──────────────────────────────────────────────
annual_fixed = TOTAL_MONTHLY_FIXED * 12

print(f"\n{'='*60}")
print(f"BREAK-EVEN ANALYSIS")
print(f"{'='*60}")
print(f"Annual fixed costs: ${annual_fixed:,}")

for name, c in corridors.items():
    short = c["short"]
    price = c["base_price"]
    net_per_trip = price * PLATFORM_FEE - price * VARIABLE_COST_PER_TRIP_PCT
    trips_to_break_even_annual = annual_fixed / net_per_trip if net_per_trip > 0 else float('inf')
    trips_per_day = trips_to_break_even_annual / WORKING_DAYS_YEAR
    riders_per_day = trips_per_day / 2  # round trips

    print(f"\n  {short} at ${price:.2f}/ride:")
    print(f"    Net per trip (platform - variable): ${net_per_trip:.2f}")
    print(f"    Trips needed annually: {trips_to_break_even_annual:,.0f}")
    print(f"    = {trips_per_day:.0f} trips/day = {riders_per_day:.0f} riders/day")
    print(f"    = {riders_per_day / c['tam'] * 100:.2f}% of TAM")

# Combined break-even
# Use weighted average net per trip
a_price = list(corridors.values())[0]["base_price"]
b_price = list(corridors.values())[1]["base_price"]
a_tam = list(corridors.values())[0]["tam"]
b_tam = list(corridors.values())[1]["tam"]
# Assume 20% of rides from A, 80% from B (proportional to TAM)
a_share = a_tam / (a_tam + b_tam)
b_share = b_tam / (a_tam + b_tam)
avg_net = a_share * (a_price * PLATFORM_FEE - a_price * VARIABLE_COST_PER_TRIP_PCT) + \
          b_share * (b_price * PLATFORM_FEE - b_price * VARIABLE_COST_PER_TRIP_PCT)
combined_trips_be = annual_fixed / avg_net
combined_riders_be = combined_trips_be / 2 / WORKING_DAYS_YEAR

prob_break_even = sum(1 for r in combined if r > annual_fixed) / N_SIMULATIONS

print(f"\n  COMBINED break-even:")
print(f"    Weighted avg net/trip: ${avg_net:.2f}")
print(f"    Total riders/day needed: {combined_riders_be:.0f}")
print(f"    Monte Carlo P(break even): {prob_break_even:.1%}")

# ── Build histogram buckets for Chart.js ─────────────────────────────

def make_histogram(values, n_bins=50):
    mn, mx = min(values), max(values)
    bin_width = (mx - mn) / n_bins
    bins = [0] * n_bins
    labels = []
    for i in range(n_bins):
        low = mn + i * bin_width
        labels.append(round(low))
        for v in values:
            if low <= v < low + bin_width:
                bins[i] += 1
    return labels, bins

# ── Build HTML Report ─────────────────────────────────────────────────

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Analysis 5.1+5.2: Pricing & Break-Even | rydlnk</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0f172a; color: #e2e8f0; line-height: 1.6; }
  .header { background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); padding: 2rem; border-bottom: 2px solid #22c55e; }
  .header h1 { font-size: 1.8rem; color: #4ade80; }
  .header .subtitle { color: #94a3b8; margin-top: 0.25rem; }
  .container { max-width: 1200px; margin: 0 auto; padding: 1.5rem; }
  .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin: 1.5rem 0; }
  .kpi { background: #1e293b; border-radius: 12px; padding: 1.25rem; border: 1px solid #334155; }
  .kpi .value { font-size: 1.6rem; font-weight: 700; color: #4ade80; }
  .kpi .label { font-size: 0.85rem; color: #94a3b8; margin-top: 0.25rem; }
  .kpi .detail { font-size: 0.75rem; color: #64748b; margin-top: 0.5rem; }
  .chart-row { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin: 1.5rem 0; }
  .chart-box { background: #1e293b; border-radius: 12px; padding: 1.5rem; border: 1px solid #334155; }
  .chart-box.full { grid-column: 1 / -1; }
  .chart-box h3 { color: #f1f5f9; margin-bottom: 1rem; font-size: 1.05rem; }
  .section { margin-top: 2rem; }
  .section h2 { color: #f1f5f9; font-size: 1.3rem; margin-bottom: 0.5rem; padding-bottom: 0.5rem; border-bottom: 1px solid #334155; }
  .insight { background: #1e3a5f; border-left: 4px solid #3b82f6; padding: 1rem 1.25rem; border-radius: 0 8px 8px 0; margin: 1rem 0; }
  .insight strong { color: #60a5fa; }
  .insight.green { border-left-color: #22c55e; }
  .insight.green strong { color: #4ade80; }
  table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
  th { background: #334155; color: #cbd5e1; padding: 0.6rem 0.5rem; text-align: right; }
  th:first-child { text-align: left; }
  td { padding: 0.5rem 0.5rem; border-bottom: 1px solid #1e293b; text-align: right; }
  td:first-child { text-align: left; }
  .cost-table td:first-child { text-align: left; font-weight: 400; }
  @media (max-width: 768px) { .chart-row { grid-template-columns: 1fr; } }
</style>
</head>
<body>

<div class="header">
  <div class="container">
    <h1>Analysis 5.1 + 5.2: Pricing, Break-Even & Revenue Simulation</h1>
    <div class="subtitle">Price optimization | Unit economics | 10,000 Monte Carlo simulations | Year 1 projections</div>
  </div>
</div>

<div class="container">
"""

html += f"""
<div class="kpi-grid">
  <div class="kpi">
    <div class="value">${comb_median:,.0f}/yr</div>
    <div class="label">Median Combined Revenue</div>
    <div class="detail">Both corridors, 10K simulations</div>
  </div>
  <div class="kpi">
    <div class="value">{prob_break_even:.0%}</div>
    <div class="label">P(Break Even) Year 1</div>
    <div class="detail">vs ${annual_fixed:,}/yr fixed costs</div>
  </div>
  <div class="kpi">
    <div class="value">{combined_riders_be:.0f}/day</div>
    <div class="label">Break-Even Riders</div>
    <div class="detail">Combined, at blended pricing</div>
  </div>
  <div class="kpi">
    <div class="value">${comb_p10:,.0f}-${comb_p90:,.0f}</div>
    <div class="label">80% Confidence Range</div>
    <div class="detail">10th to 90th percentile</div>
  </div>
</div>

<div class="insight green">
  <strong>Bottom Line:</strong> At median projections, the combined launch corridors generate
  ${comb_median:,.0f}/yr in Year 1 platform revenue against ${annual_fixed:,}/yr in operating costs.
  The Monte Carlo simulation shows a {prob_break_even:.0%} probability of breaking even in Year 1.
  Break-even requires just {combined_riders_be:.0f} riders/day — {combined_riders_be / (a_tam + b_tam) * 100:.1f}% of the combined TAM.
</div>

<!-- 5.1: Price Sensitivity -->
<div class="section">
  <h2>5.1: Price Sensitivity — Revenue-Maximizing Price</h2>
</div>

<div class="chart-row">
"""

# Price sensitivity charts
for name, pa in price_analysis.items():
    opt = pa["optimal"]
    prices = [r["price"] for r in pa["results"]]
    riders = [r["riders"] for r in pa["results"]]
    revenue = [r["platform_daily"] for r in pa["results"]]

    html += f"""
  <div class="chart-box">
    <h3>{pa['short']}: Price vs Revenue</h3>
    <p style="font-size:0.8rem; color:#94a3b8; margin-bottom:0.5rem;">
      Optimal: <strong style="color:{pa['color']};">${opt['price']:.2f}/ride</strong> →
      {opt['riders']:.0f} riders/day, ${opt['platform_annual']:,.0f}/yr platform revenue
    </p>
    <canvas id="price_{pa['short'].replace(' ', '_')}"></canvas>
  </div>
"""

html += "</div>\n"

# Unit economics table
html += f"""
<div class="section">
  <h2>Unit Economics</h2>
  <div class="chart-row">
    <div class="chart-box">
      <h3>Per-Trip Economics</h3>
      <table>
        <thead><tr><th style="text-align:left">Metric</th><th>Corridor A ($7)</th><th>Corridor B ($3.50)</th></tr></thead>
        <tbody>
          <tr><td style="text-align:left">Gross Fare</td><td>$7.00</td><td>$3.50</td></tr>
          <tr><td style="text-align:left">Driver Payout (75%)</td><td>$5.25</td><td>$2.63</td></tr>
          <tr><td style="text-align:left">Platform Revenue (25%)</td><td>$1.75</td><td>$0.88</td></tr>
          <tr><td style="text-align:left">Payment Processing (2.9%)</td><td>-$0.20</td><td>-$0.10</td></tr>
          <tr style="font-weight:700; border-top:2px solid #334155;">
            <td style="text-align:left">Net per Trip</td><td style="color:#4ade80;">$1.55</td><td style="color:#4ade80;">$0.78</td></tr>
        </tbody>
      </table>
    </div>
    <div class="chart-box">
      <h3>Monthly Operating Costs</h3>
      <table class="cost-table">
        <thead><tr><th style="text-align:left">Item</th><th>Monthly</th></tr></thead>
        <tbody>
"""

for item, cost in MONTHLY_COSTS.items():
    html += f"          <tr><td>{item}</td><td>${cost:,}</td></tr>\n"

html += f"""          <tr style="font-weight:700; border-top:2px solid #334155;">
            <td>Total Fixed Costs</td><td style="color:#f87171;">${TOTAL_MONTHLY_FIXED:,}/mo (${annual_fixed:,}/yr)</td></tr>
          <tr><td style="color:#64748b; font-size:0.75rem;">Founder salaries</td><td style="color:#64748b; font-size:0.75rem;">$0 (Year 1)</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</div>

<!-- Break-even chart -->
<div class="chart-row">
  <div class="chart-box full">
    <h3>Break-Even: Daily Riders Needed at Various Price Points</h3>
    <canvas id="breakEvenChart" height="80"></canvas>
  </div>
</div>

<!-- 5.2: Monte Carlo -->
<div class="section">
  <h2>5.2: Monte Carlo Revenue Simulation (Year 1)</h2>
  <p style="font-size:0.85rem; color:#94a3b8; margin-bottom:1rem;">
    10,000 simulations with randomized: initial daily rides (triangular), fare variation (normal),
    driver show rate (beta), monthly growth rate (normal). All distributions based on TAM analysis and market comparables.
  </p>
</div>

<div class="chart-row">
"""

# MC histograms
for name, mc in mc_results.items():
    labels, bins = make_histogram(mc["revenues"], 40)
    html += f"""
  <div class="chart-box">
    <h3>{mc['short']}: Year 1 Revenue Distribution</h3>
    <p style="font-size:0.8rem; color:#94a3b8;">
      Median: <strong style="color:{mc['color']};">${mc['median']:,.0f}</strong> |
      P10-P90: ${mc['p10']:,.0f} — ${mc['p90']:,.0f}
    </p>
    <canvas id="mc_{mc['short'].replace(' ', '_')}"></canvas>
  </div>
"""

html += "</div>\n"

# Combined histogram
comb_labels, comb_bins = make_histogram(combined, 40)

html += f"""
<div class="chart-row">
  <div class="chart-box full">
    <h3>Combined Year 1 Revenue — Both Corridors</h3>
    <p style="font-size:0.8rem; color:#94a3b8;">
      Median: <strong style="color:#22c55e;">${comb_median:,.0f}</strong> |
      P10-P90: ${comb_p10:,.0f} — ${comb_p90:,.0f} |
      P(>$100K): {comb_prob_100k:.0%} | P(>$250K): {comb_prob_250k:.0%} | P(>$500K): {comb_prob_500k:.0%}
    </p>
    <canvas id="mc_combined" height="80"></canvas>
  </div>
</div>

<!-- Probability table -->
<div class="section">
  <h2>Revenue Probability Table</h2>
  <table>
    <thead>
      <tr><th style="text-align:left">Threshold</th><th>Corridor A</th><th>Corridor B</th><th>Combined</th></tr>
    </thead>
    <tbody>
"""

thresholds = [25000, 50000, 75000, 100000, 150000, 200000, 250000, 350000, 500000]
mc_a = mc_results[list(corridors.keys())[0]]["revenues"]
mc_b = mc_results[list(corridors.keys())[1]]["revenues"]
for t in thresholds:
    pa = sum(1 for r in mc_a if r > t) / N_SIMULATIONS
    pb = sum(1 for r in mc_b if r > t) / N_SIMULATIONS
    pc = sum(1 for r in combined if r > t) / N_SIMULATIONS
    style_a = "color:#4ade80;" if pa > 0.5 else ("color:#fbbf24;" if pa > 0.2 else "color:#f87171;")
    style_b = "color:#4ade80;" if pb > 0.5 else ("color:#fbbf24;" if pb > 0.2 else "color:#f87171;")
    style_c = "color:#4ade80;" if pc > 0.5 else ("color:#fbbf24;" if pc > 0.2 else "color:#f87171;")
    html += f"""      <tr>
        <td style="text-align:left">P(> ${t:,})</td>
        <td style="{style_a}">{pa:.0%}</td>
        <td style="{style_b}">{pb:.0%}</td>
        <td style="{style_c}">{pc:.0%}</td>
      </tr>
"""

html += f"""      <tr style="border-top:2px solid #334155; font-weight:700;">
        <td style="text-align:left">P(Break Even > ${annual_fixed:,})</td>
        <td>{sum(1 for r in mc_a if r > annual_fixed) / N_SIMULATIONS:.0%}</td>
        <td>{sum(1 for r in mc_b if r > annual_fixed) / N_SIMULATIONS:.0%}</td>
        <td style="color:#4ade80;">{prob_break_even:.0%}</td>
      </tr>
    </tbody>
  </table>
</div>
"""

# ── JavaScript Charts ─────────────────────────────────────────────────
html += "\n<script>\n"

# Price sensitivity charts
for name, pa in price_analysis.items():
    canvas_id = f"price_{pa['short'].replace(' ', '_')}"
    prices_json = json.dumps([r["price"] for r in pa["results"]])
    riders_json = json.dumps([r["riders"] for r in pa["results"]])
    revenue_json = json.dumps([r["platform_daily"] for r in pa["results"]])
    opt_price = pa["optimal"]["price"]

    html += f"""
new Chart(document.getElementById('{canvas_id}'), {{
  type: 'line',
  data: {{
    labels: {prices_json},
    datasets: [
      {{ label: 'Daily Riders', data: {riders_json}, borderColor: '{pa["color"]}', yAxisID: 'y1', pointRadius: 0, borderWidth: 2 }},
      {{ label: 'Platform $/day', data: {revenue_json}, borderColor: '#4ade80', yAxisID: 'y2', pointRadius: 0, borderWidth: 2 }},
    ]
  }},
  options: {{
    responsive: true,
    plugins: {{
      legend: {{ labels: {{ color: '#94a3b8' }} }},
      annotation: {{ annotations: {{ optimal: {{ type: 'line', xMin: {opt_price}, xMax: {opt_price}, borderColor: '#ef4444', borderDash: [5,5], label: {{ display: true, content: 'Optimal ${opt_price:.2f}', color: '#ef4444' }} }} }} }}
    }},
    scales: {{
      x: {{ title: {{ display: true, text: 'Price ($)', color: '#94a3b8' }}, ticks: {{ color: '#64748b', maxTicksLimit: 15 }}, grid: {{ color: '#1e293b' }} }},
      y1: {{ position: 'left', title: {{ display: true, text: 'Riders/day', color: '{pa["color"]}' }}, ticks: {{ color: '#64748b' }}, grid: {{ color: '#1e293b' }} }},
      y2: {{ position: 'right', title: {{ display: true, text: 'Platform $/day', color: '#4ade80' }}, ticks: {{ color: '#64748b' }}, grid: {{ display: false }} }},
    }}
  }}
}});
"""

# Break-even chart
be_prices = [p / 10 for p in range(20, 121, 5)]  # $2 to $12
be_data_a = []
be_data_b = []
for p in be_prices:
    net_a = p * PLATFORM_FEE - p * VARIABLE_COST_PER_TRIP_PCT
    net_b = p * PLATFORM_FEE - p * VARIABLE_COST_PER_TRIP_PCT
    riders_a = (TOTAL_MONTHLY_FIXED / net_a / WORKING_DAYS_MONTH / 2) if net_a > 0 else 999
    be_data_a.append(round(riders_a, 1))

html += f"""
new Chart(document.getElementById('breakEvenChart'), {{
  type: 'line',
  data: {{
    labels: {json.dumps(be_prices)},
    datasets: [{{
      label: 'Riders/day to break even (fixed costs only)',
      data: {json.dumps(be_data_a)},
      borderColor: '#f87171',
      backgroundColor: '#f8717120',
      fill: true,
      pointRadius: 2,
      borderWidth: 2,
    }}]
  }},
  options: {{
    responsive: true,
    plugins: {{ legend: {{ labels: {{ color: '#94a3b8' }} }} }},
    scales: {{
      x: {{ title: {{ display: true, text: 'Average Fare ($)', color: '#94a3b8' }}, ticks: {{ color: '#64748b' }}, grid: {{ color: '#1e293b' }} }},
      y: {{ title: {{ display: true, text: 'Daily Riders Needed', color: '#94a3b8' }}, ticks: {{ color: '#64748b' }}, grid: {{ color: '#1e293b' }} }}
    }}
  }}
}});
"""

# MC histograms
for name, mc in mc_results.items():
    canvas_id = f"mc_{mc['short'].replace(' ', '_')}"
    labels, bins = make_histogram(mc["revenues"], 40)
    html += f"""
new Chart(document.getElementById('{canvas_id}'), {{
  type: 'bar',
  data: {{
    labels: {json.dumps(labels)}.map(v => '$' + (v/1000).toFixed(0) + 'K'),
    datasets: [{{ data: {json.dumps(bins)}, backgroundColor: '{mc["color"]}80', borderColor: '{mc["color"]}', borderWidth: 1 }}]
  }},
  options: {{
    responsive: true,
    plugins: {{ legend: {{ display: false }} }},
    scales: {{
      x: {{ ticks: {{ color: '#64748b', maxTicksLimit: 10 }}, grid: {{ display: false }} }},
      y: {{ ticks: {{ color: '#64748b' }}, grid: {{ color: '#1e293b' }}, title: {{ display: true, text: 'Simulations', color: '#94a3b8' }} }}
    }}
  }}
}});
"""

# Combined MC
html += f"""
new Chart(document.getElementById('mc_combined'), {{
  type: 'bar',
  data: {{
    labels: {json.dumps(comb_labels)}.map(v => '$' + (v/1000).toFixed(0) + 'K'),
    datasets: [{{ data: {json.dumps(comb_bins)}, backgroundColor: '#22c55e80', borderColor: '#22c55e', borderWidth: 1 }}]
  }},
  options: {{
    responsive: true,
    plugins: {{ legend: {{ display: false }} }},
    scales: {{
      x: {{ ticks: {{ color: '#64748b', maxTicksLimit: 10 }}, grid: {{ display: false }} }},
      y: {{ ticks: {{ color: '#64748b' }}, grid: {{ color: '#1e293b' }}, title: {{ display: true, text: 'Simulations', color: '#94a3b8' }} }}
    }}
  }}
}});
"""

html += "</script>\n"

html += f"""
<div class="container" style="padding-bottom:3rem;">
  <div class="insight">
    <strong>Key Assumptions & Caveats:</strong><br>
    - Price elasticity estimates (-0.15 Corridor A, -0.25 Corridor B) are pre-launch assumptions — replace with real data after pilot<br>
    - Monte Carlo uses triangular distribution for initial rides, normal for fares/growth, beta for driver show rate<br>
    - Fixed costs assume lean startup (no office, no full-time employees besides founders)<br>
    - Founder salaries not included — this is operating break-even, not full profitability<br>
    - Year 1 assumes launch in month 1 with immediate rider acquisition (optimistic)<br>
    - Driver supply is modeled via "show rate" (beta distribution), not separately simulated
  </div>
  <p style="color:#64748b; font-size:0.75rem; margin-top:1rem;">
    Source: TAM from Analysis 2.1, elasticity from transit/rideshare literature | 10,000 Monte Carlo iterations | rydlnk LLC
  </p>
</div>

</body>
</html>
"""

with open(DATA_DIR / "analysis_5_1_5_2_pricing.html", "w") as f:
    f.write(html)

print(f"\nReport: {DATA_DIR / 'analysis_5_1_5_2_pricing.html'}")
