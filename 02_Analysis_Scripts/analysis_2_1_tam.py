"""
Analysis 2.1: Total Addressable Market (TAM) by Corridor
Full funnel: LODES flow → growth adj → remove WFH → drive-alone → conversion scenarios → revenue

Input: LODES flows + ACS mode split + ACS WFH rates
Output: analysis_2_1_tam.html (interactive report with funnel, revenue projections)
"""

import csv
import json
from pathlib import Path

DATA_DIR = Path("/home/joe/Utah_Commuting")

# ── Load actual LODES flows for corridor pairs ──────────────────────
flows = {}
with open(DATA_DIR / "utah_commuting_flows_2023.csv") as f:
    for r in csv.DictReader(f):
        key = (r["home_city"], r["work_city"])
        flows[key] = {
            "workers": int(r["workers"]),
            "young": int(r["age_29_or_younger"]),
            "mid": int(r["age_30_to_54"]),
            "older": int(r["age_55_or_older"]),
            "low_earn": int(r["earn_1250_or_less"]),
            "mid_earn": int(r["earn_1251_to_3333"]),
            "high_earn": int(r["earn_3334_or_more"]),
        }

# ── Define corridors with real data ──────────────────────────────────
# ACS values from our S0801 pulls; growth from Utah DWS/QCEW estimates
corridors = [
    {
        "name": "Corridor A: Eagle Mtn/Saratoga → Lehi",
        "short": "Corridor A",
        "pairs": [("Eagle Mountain", "Lehi"), ("Saratoga Springs", "Lehi")],
        "growth_adj": 1.08,          # 8% growth 2023→2026 (Utah County booming)
        "pct_drive_alone": 0.789,    # ACS state avg for these cities (no city-level ACS)
        "pct_wfh": 0.035,            # conservative — these are NOT tech WFH workers commuting
        "pct_already_carpool": 0.071, # state average
        "avg_distance_mi": 14,        # Eagle Mtn to Lehi via Pioneer Crossing
        "avg_commute_min": 25,
        "price_per_ride": 7.00,       # tech corridor, higher willingness to pay
        "color": "#3b82f6",
        "demo_note": "Tech workers, higher income, smartphone-native",
    },
    {
        "name": "Corridor B: West Valley City → SLC",
        "short": "Corridor B",
        "pairs": [("West Valley City", "Salt Lake City")],
        "growth_adj": 1.05,           # 5% growth (more mature market)
        "pct_drive_alone": 0.848,      # ACS actual for WVC
        "pct_wfh": 0.04,              # low WFH — service/trade workers
        "pct_already_carpool": 0.101,  # ACS actual — already high informal carpooling
        "avg_distance_mi": 11,
        "avg_commute_min": 17,
        "price_per_ride": 3.50,        # price-sensitive Latino workers
        "color": "#f59e0b",
        "demo_note": "42.5% Latino, service workers, price-sensitive, bilingual need",
    },
    {
        "name": "Corridor B+: Kearns/Taylorsville → SLC",
        "short": "Corridor B+",
        "pairs": [("Kearns", "Salt Lake City"), ("Taylorsville", "Salt Lake City")],
        "growth_adj": 1.04,
        "pct_drive_alone": 0.789,
        "pct_wfh": 0.035,
        "pct_already_carpool": 0.071,
        "avg_distance_mi": 12,
        "avg_commute_min": 20,
        "price_per_ride": 3.50,
        "color": "#fb923c",
        "demo_note": "Adjacent to Corridor B, similar demographics, zero transit (Kearns)",
    },
    {
        "name": "Expansion: Herriman/Riverton → SLC",
        "short": "Expansion",
        "pairs": [("Herriman", "Salt Lake City"), ("Riverton", "Salt Lake City")],
        "growth_adj": 1.10,           # fastest growing area in SL County
        "pct_drive_alone": 0.789,
        "pct_wfh": 0.035,
        "pct_already_carpool": 0.071,
        "avg_distance_mi": 22,
        "avg_commute_min": 30,
        "price_per_ride": 6.00,
        "color": "#8b5cf6",
        "demo_note": "Young families, rapid growth, 0.2% transit coverage",
    },
    {
        "name": "Expansion: Orem ↔ Provo",
        "short": "Orem-Provo",
        "pairs": [("Orem", "Provo"), ("Provo", "Orem")],
        "growth_adj": 1.06,
        "pct_drive_alone": 0.776,     # ACS actual for Orem
        "pct_wfh": 0.10,
        "pct_already_carpool": 0.096, # ACS actual for Orem
        "avg_distance_mi": 7,
        "avg_commute_min": 15,
        "price_per_ride": 4.00,
        "color": "#22c55e",
        "demo_note": "BYU/UVU student corridor, high density, BRT exists (830X)",
    },
]

# ── Build TAM funnel for each corridor ───────────────────────────────

CONVERSION_SCENARIOS = [
    ("Conservative", 0.01),
    ("Moderate", 0.03),
    ("Optimistic", 0.05),
    ("Aggressive", 0.08),
]

WORKING_DAYS_PER_MONTH = 22
WORKING_DAYS_PER_YEAR = 260
PLATFORM_FEE_PCT = 0.25  # rydlnk keeps 25%

results = []
for c in corridors:
    # Sum LODES flows for all pairs in this corridor
    lodes_total = 0
    pair_details = []
    for pair in c["pairs"]:
        f = flows.get(pair, {"workers": 0})
        lodes_total += f["workers"]
        pair_details.append({"from": pair[0], "to": pair[1], "workers": f["workers"]})

    # Funnel
    current_est = round(lodes_total * c["growth_adj"])
    non_wfh = round(current_est * (1 - c["pct_wfh"]))
    drive_alone = round(non_wfh * c["pct_drive_alone"])
    already_carpool = round(non_wfh * c["pct_already_carpool"])
    tam = drive_alone  # addressable = people driving alone who could switch

    c["lodes_total"] = lodes_total
    c["current_est"] = current_est
    c["non_wfh"] = non_wfh
    c["drive_alone"] = drive_alone
    c["already_carpool"] = already_carpool
    c["tam"] = tam
    c["pair_details"] = pair_details

    # Conversion scenarios
    c["scenarios"] = []
    for label, pct in CONVERSION_SCENARIOS:
        daily_riders = round(tam * pct)
        daily_trips = daily_riders * 2  # round trip
        monthly_trips = daily_trips * WORKING_DAYS_PER_MONTH
        annual_trips = daily_trips * WORKING_DAYS_PER_YEAR
        gross_revenue_monthly = monthly_trips * c["price_per_ride"]
        platform_revenue_monthly = gross_revenue_monthly * PLATFORM_FEE_PCT
        gross_revenue_annual = annual_trips * c["price_per_ride"]
        platform_revenue_annual = gross_revenue_annual * PLATFORM_FEE_PCT

        c["scenarios"].append({
            "label": label,
            "pct": pct,
            "daily_riders": daily_riders,
            "daily_trips": daily_trips,
            "monthly_trips": monthly_trips,
            "annual_trips": annual_trips,
            "gross_monthly": round(gross_revenue_monthly),
            "platform_monthly": round(platform_revenue_monthly),
            "gross_annual": round(gross_revenue_annual),
            "platform_annual": round(platform_revenue_annual),
        })

    print(f"\n{c['name']}")
    print(f"  LODES 2023: {lodes_total:,} → Growth-adjusted: {current_est:,} → Non-WFH: {non_wfh:,}")
    print(f"  Drive alone: {drive_alone:,} (TAM) | Already carpool: {already_carpool:,}")
    print(f"  Price/ride: ${c['price_per_ride']:.2f} | Distance: {c['avg_distance_mi']} mi")
    for s in c["scenarios"]:
        print(f"    {s['label']:15s} {s['pct']*100:.0f}%: {s['daily_riders']:,} riders/day, {s['daily_trips']:,} trips/day, ${s['platform_monthly']:,}/mo platform rev")

# ── Aggregate totals ─────────────────────────────────────────────────
print("\n" + "="*60)
print("COMBINED TAM — ALL CORRIDORS")
print("="*60)
total_tam = sum(c["tam"] for c in corridors)
print(f"Total addressable (drive-alone commuters): {total_tam:,}")
for i, (label, pct) in enumerate(CONVERSION_SCENARIOS):
    total_riders = sum(c["scenarios"][i]["daily_riders"] for c in corridors)
    total_platform_monthly = sum(c["scenarios"][i]["platform_monthly"] for c in corridors)
    total_platform_annual = sum(c["scenarios"][i]["platform_annual"] for c in corridors)
    print(f"  {label:15s}: {total_riders:,} riders/day | ${total_platform_monthly:,}/mo | ${total_platform_annual:,}/yr platform revenue")

# ── Launch corridors only (A + B) ────────────────────────────────────
print("\n" + "="*60)
print("LAUNCH CORRIDORS ONLY (A + B)")
print("="*60)
launch = [c for c in corridors if "Corridor A" in c["short"] or "Corridor B" == c["short"]]
launch_tam = sum(c["tam"] for c in launch)
print(f"Launch TAM: {launch_tam:,}")
for i, (label, pct) in enumerate(CONVERSION_SCENARIOS):
    lr = sum(c["scenarios"][i]["daily_riders"] for c in launch)
    lp = sum(c["scenarios"][i]["platform_monthly"] for c in launch)
    la = sum(c["scenarios"][i]["platform_annual"] for c in launch)
    print(f"  {label:15s}: {lr:,} riders/day | ${lp:,}/mo | ${la:,}/yr")

# ── Build HTML ───────────────────────────────────────────────────────

# Funnel data for Chart.js
funnel_labels = ["LODES 2023", "Growth-Adjusted\n(2026 est)", "Non-WFH", "Drive Alone\n(TAM)", "Already\nCarpooling"]

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Analysis 2.1: TAM by Corridor | rydlnk</title>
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
  .kpi .value { font-size: 1.8rem; font-weight: 700; color: #4ade80; }
  .kpi .label { font-size: 0.85rem; color: #94a3b8; margin-top: 0.25rem; }
  .kpi .detail { font-size: 0.75rem; color: #64748b; margin-top: 0.5rem; }
  .chart-row { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin: 1.5rem 0; }
  .chart-box { background: #1e293b; border-radius: 12px; padding: 1.5rem; border: 1px solid #334155; }
  .chart-box.full { grid-column: 1 / -1; }
  .chart-box h3 { color: #f1f5f9; margin-bottom: 1rem; font-size: 1.1rem; }
  .chart-box canvas { max-height: 400px; }
  .section { margin-top: 2rem; }
  .section h2 { color: #f1f5f9; font-size: 1.3rem; margin-bottom: 0.5rem; padding-bottom: 0.5rem; border-bottom: 1px solid #334155; }
  .insight { background: #1e3a5f; border-left: 4px solid #3b82f6; padding: 1rem 1.25rem; border-radius: 0 8px 8px 0; margin: 1rem 0; }
  .insight strong { color: #60a5fa; }
  .corridor-card { background: #1e293b; border-radius: 12px; padding: 1.5rem; border-left: 4px solid; margin-bottom: 1.5rem; }
  .corridor-card h3 { margin-bottom: 0.5rem; }
  .funnel { display: flex; flex-direction: column; gap: 0.4rem; margin: 1rem 0; }
  .funnel-step { display: flex; align-items: center; gap: 0.75rem; }
  .funnel-bar { height: 28px; border-radius: 4px; display: flex; align-items: center; padding: 0 0.75rem; font-size: 0.8rem; font-weight: 600; color: white; min-width: 60px; transition: width 0.3s; }
  .funnel-label { font-size: 0.8rem; color: #94a3b8; min-width: 120px; text-align: right; }
  .funnel-value { font-size: 0.8rem; color: #cbd5e1; min-width: 80px; }
  .scenario-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.75rem; margin-top: 1rem; }
  .scenario { background: #0f172a; border-radius: 8px; padding: 1rem; text-align: center; }
  .scenario .pct { font-size: 0.75rem; color: #64748b; }
  .scenario .riders { font-size: 1.3rem; font-weight: 700; }
  .scenario .rev { font-size: 0.85rem; color: #4ade80; margin-top: 0.25rem; }
  .scenario .label { font-size: 0.7rem; color: #94a3b8; }
  table { width: 100%; border-collapse: collapse; font-size: 0.8rem; }
  th { background: #334155; color: #cbd5e1; padding: 0.5rem; text-align: right; }
  th:first-child { text-align: left; }
  td { padding: 0.5rem; border-bottom: 1px solid #1e293b; text-align: right; }
  td:first-child { text-align: left; }
  .note { font-size: 0.75rem; color: #64748b; margin-top: 0.5rem; }
  @media (max-width: 768px) { .chart-row, .scenario-grid { grid-template-columns: 1fr; } }
</style>
</head>
<body>

<div class="header">
  <div class="container">
    <h1>Analysis 2.1: Total Addressable Market (TAM)</h1>
    <div class="subtitle">LODES 2023 funnel analysis | 5 corridors | 3 conversion scenarios | Revenue projections</div>
  </div>
</div>

<div class="container">
"""

# KPIs — launch corridors moderate scenario
launch_a = corridors[0]
launch_b = corridors[1]
mod_a = launch_a["scenarios"][1]  # moderate
mod_b = launch_b["scenarios"][1]
total_launch_tam = launch_a["tam"] + launch_b["tam"]
total_launch_riders_mod = mod_a["daily_riders"] + mod_b["daily_riders"]
total_launch_platform_annual = mod_a["platform_annual"] + mod_b["platform_annual"]
total_all_tam = sum(c["tam"] for c in corridors)

html += f"""
<div class="kpi-grid">
  <div class="kpi">
    <div class="value">{total_all_tam:,}</div>
    <div class="label">Total TAM (all corridors)</div>
    <div class="detail">Drive-alone commuters who could switch</div>
  </div>
  <div class="kpi">
    <div class="value">{total_launch_tam:,}</div>
    <div class="label">Launch TAM (A + B)</div>
    <div class="detail">Corridor A + B drive-alone commuters</div>
  </div>
  <div class="kpi">
    <div class="value">{total_launch_riders_mod:,}/day</div>
    <div class="label">Launch Riders (3% conv)</div>
    <div class="detail">Moderate scenario, Corridors A + B</div>
  </div>
  <div class="kpi">
    <div class="value">${total_launch_platform_annual:,}/yr</div>
    <div class="label">Platform Revenue (3%)</div>
    <div class="detail">25% of gross, launch corridors, moderate</div>
  </div>
</div>

<div class="insight">
  <strong>Market Sizing Summary:</strong> {total_all_tam:,} drive-alone commuters across 5 corridors represent
  rydlnk's total addressable market. At just 3% conversion, the two launch corridors alone generate
  {total_launch_riders_mod:,} daily riders and ${total_launch_platform_annual:,}/yr in platform revenue.
  The 25% platform fee model means drivers earn 3x what rydlnk takes — a key retention advantage.
</div>
"""

# ── Corridor cards with funnel + scenarios ───────────────────────────
for c in corridors:
    max_val = c["current_est"]
    html += f"""
<div class="corridor-card" style="border-color: {c['color']};">
  <h3 style="color: {c['color']};">{c['name']}</h3>
  <p class="note">{c['demo_note']} | {c['avg_distance_mi']} mi, {c['avg_commute_min']} min | ${c['price_per_ride']:.2f}/ride</p>

  <div class="funnel">
    <div class="funnel-step">
      <div class="funnel-label">LODES 2023</div>
      <div class="funnel-bar" style="width: {c['lodes_total']/max_val*100:.0f}%; background: {c['color']}88;">{c['lodes_total']:,}</div>
    </div>
    <div class="funnel-step">
      <div class="funnel-label">2026 est ({c['growth_adj']:.0%} growth)</div>
      <div class="funnel-bar" style="width: {c['current_est']/max_val*100:.0f}%; background: {c['color']}99;">{c['current_est']:,}</div>
    </div>
    <div class="funnel-step">
      <div class="funnel-label">Non-WFH</div>
      <div class="funnel-bar" style="width: {c['non_wfh']/max_val*100:.0f}%; background: {c['color']}aa;">{c['non_wfh']:,}</div>
    </div>
    <div class="funnel-step">
      <div class="funnel-label">Drive alone (TAM)</div>
      <div class="funnel-bar" style="width: {c['drive_alone']/max_val*100:.0f}%; background: {c['color']};">{c['drive_alone']:,}</div>
    </div>
    <div class="funnel-step">
      <div class="funnel-label">Already carpool</div>
      <div class="funnel-bar" style="width: {c['already_carpool']/max_val*100:.0f}%; background: #64748b;">{c['already_carpool']:,}</div>
      <div class="funnel-value" style="font-size:0.7rem; color:#94a3b8;">(potential drivers/early adopters)</div>
    </div>
  </div>

  <div class="scenario-grid">
"""
    for s in c["scenarios"]:
        html += f"""    <div class="scenario">
      <div class="pct">{s['label']} ({s['pct']*100:.0f}%)</div>
      <div class="riders" style="color: {c['color']};">{s['daily_riders']:,}</div>
      <div class="label">riders/day</div>
      <div class="rev">${s['platform_monthly']:,}/mo</div>
      <div class="label">platform (25%)</div>
    </div>
"""
    html += """  </div>
</div>
"""

# ── Combined revenue table ───────────────────────────────────────────
html += """
<div class="section">
  <h2>Combined Revenue Projections</h2>
  <table>
    <thead>
      <tr>
        <th>Corridor</th>
        <th>TAM</th>
        <th>Price</th>
        <th>1% riders</th>
        <th>1% rev/yr</th>
        <th>3% riders</th>
        <th>3% rev/yr</th>
        <th>5% riders</th>
        <th>5% rev/yr</th>
        <th>8% riders</th>
        <th>8% rev/yr</th>
      </tr>
    </thead>
    <tbody>
"""

for c in corridors:
    s = c["scenarios"]
    html += f"""      <tr>
        <td><strong>{c['short']}</strong></td>
        <td>{c['tam']:,}</td>
        <td>${c['price_per_ride']:.2f}</td>
        <td>{s[0]['daily_riders']:,}</td>
        <td>${s[0]['platform_annual']:,}</td>
        <td>{s[1]['daily_riders']:,}</td>
        <td>${s[1]['platform_annual']:,}</td>
        <td>{s[2]['daily_riders']:,}</td>
        <td>${s[2]['platform_annual']:,}</td>
        <td>{s[3]['daily_riders']:,}</td>
        <td>${s[3]['platform_annual']:,}</td>
      </tr>
"""

# Totals row
html += "      <tr style='border-top:2px solid #64748b; font-weight:700;'>"
html += "<td>TOTAL</td>"
html += f"<td>{sum(c['tam'] for c in corridors):,}</td>"
html += "<td>--</td>"
for i in range(4):
    tr = sum(c["scenarios"][i]["daily_riders"] for c in corridors)
    ta = sum(c["scenarios"][i]["platform_annual"] for c in corridors)
    html += f"<td>{tr:,}</td><td>${ta:,}</td>"
html += "</tr>\n"

# Launch only row
html += "      <tr style='color:#4ade80;'>"
html += "<td>Launch (A+B)</td>"
html += f"<td>{sum(c['tam'] for c in corridors[:2]):,}</td>"
html += "<td>--</td>"
for i in range(4):
    tr = sum(c["scenarios"][i]["daily_riders"] for c in corridors[:2])
    ta = sum(c["scenarios"][i]["platform_annual"] for c in corridors[:2])
    html += f"<td>{tr:,}</td><td>${ta:,}</td>"
html += "</tr>\n"

html += """    </tbody>
  </table>
</div>

<!-- Charts -->
<div class="chart-row">
  <div class="chart-box">
    <h3>TAM by Corridor</h3>
    <canvas id="tamChart"></canvas>
  </div>
  <div class="chart-box">
    <h3>Platform Revenue at 3% Conversion (annual)</h3>
    <canvas id="revChart"></canvas>
  </div>
</div>

<div class="chart-row">
  <div class="chart-box full">
    <h3>Conversion Sensitivity — Daily Riders by Corridor</h3>
    <canvas id="sensitivityChart"></canvas>
  </div>
</div>

</div>

<script>
const corridorNames = """ + json.dumps([c["short"] for c in corridors]) + """;
const corridorColors = """ + json.dumps([c["color"] for c in corridors]) + """;
const tamValues = """ + json.dumps([c["tam"] for c in corridors]) + """;
const revValues = """ + json.dumps([c["scenarios"][1]["platform_annual"] for c in corridors]) + """;

new Chart(document.getElementById('tamChart'), {
  type: 'bar',
  data: {
    labels: corridorNames,
    datasets: [{
      label: 'Drive-Alone Commuters (TAM)',
      data: tamValues,
      backgroundColor: corridorColors,
      borderRadius: 6,
    }]
  },
  options: {
    responsive: true,
    plugins: { legend: { display: false } },
    scales: {
      y: { ticks: { color: '#64748b', callback: v => v.toLocaleString() }, grid: { color: '#1e293b' } },
      x: { ticks: { color: '#cbd5e1' }, grid: { display: false } }
    }
  }
});

new Chart(document.getElementById('revChart'), {
  type: 'bar',
  data: {
    labels: corridorNames,
    datasets: [{
      label: 'Platform Revenue ($/yr)',
      data: revValues,
      backgroundColor: corridorColors,
      borderRadius: 6,
    }]
  },
  options: {
    responsive: true,
    plugins: { legend: { display: false } },
    scales: {
      y: { ticks: { color: '#64748b', callback: v => '$' + v.toLocaleString() }, grid: { color: '#1e293b' } },
      x: { ticks: { color: '#cbd5e1' }, grid: { display: false } }
    }
  }
});

// Sensitivity: grouped bar for each conversion rate
const convLabels = ['1%', '3%', '5%', '8%'];
const sensDatasets = """ + json.dumps([{
    "label": c["short"],
    "data": [s["daily_riders"] for s in c["scenarios"]],
    "backgroundColor": c["color"],
    "borderRadius": 4,
} for c in corridors]) + """;

new Chart(document.getElementById('sensitivityChart'), {
  type: 'bar',
  data: { labels: convLabels, datasets: sensDatasets },
  options: {
    responsive: true,
    plugins: { legend: { labels: { color: '#94a3b8' } } },
    scales: {
      y: { title: { display: true, text: 'Daily Riders', color: '#94a3b8' }, ticks: { color: '#64748b' }, grid: { color: '#1e293b' } },
      x: { title: { display: true, text: 'Conversion Rate', color: '#94a3b8' }, ticks: { color: '#cbd5e1' }, grid: { display: false } }
    }
  }
});
</script>

<div class="container" style="padding-bottom:3rem;">
  <div class="insight">
    <strong>Analysis 2.1 Key Assumptions & Caveats:</strong><br>
    - LODES counts jobs, not unique workers (dual-job holders counted twice) — TAM may be ~5% inflated<br>
    - Growth adjustments are estimates from Utah DWS QCEW trends, not census projections<br>
    - "Already carpool" workers are potential early adopters/drivers, not excluded from TAM<br>
    - Price per ride is preliminary — Analysis 2.3 will do full pricing sensitivity<br>
    - 25% platform fee is the rydlnk business model (drivers keep 75%, no surge pricing)<br>
    - Revenue assumes 260 working days/year, 2 trips/day per rider
  </div>
  <p style="color:#64748b; font-size:0.75rem; margin-top:1rem;">
    Source: LODES 8.4 (2023), ACS S0801 (2023), Utah DWS QCEW | rydlnk LLC
  </p>
</div>

</body>
</html>
"""

with open(DATA_DIR / "analysis_2_1_tam.html", "w") as f:
    f.write(html)

print(f"\nReport: {DATA_DIR / 'analysis_2_1_tam.html'}")
