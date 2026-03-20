"""
Analysis 1.3: Transit Gap Identification
Quantifies the gap between commuter demand and transit supply per city.

Input: utah_commuting_flows_2023.csv + UTA_Routes_and_Most_Recent_Ridership.csv
Output: analysis_1_3_transit_gap.html (interactive report)
"""

import csv
import json
import re
from pathlib import Path
from collections import defaultdict

DATA_DIR = Path("/home/joe/Utah_Commuting")

# ── Load LODES city summary ──────────────────────────────────────────
flows = []
with open(DATA_DIR / "utah_commuting_flows_2023.csv") as f:
    for r in csv.DictReader(f):
        flows.append(r)

# Build city summary
origin = defaultdict(lambda: {"residents": 0, "self": 0})
for r in flows:
    w = int(r["workers"])
    origin[r["home_city"]]["residents"] += w
    if r["home_city"] == r["work_city"]:
        origin[r["home_city"]]["self"] += w

city_summary = {}
for city, d in origin.items():
    if d["residents"] >= 2000:
        city_summary[city] = {
            "city": city,
            "residents": d["residents"],
            "self_contained": d["self"],
            "commute_out": d["residents"] - d["self"],
        }

print(f"Cities with 2K+ residents: {len(city_summary)}")

# ── Load UTA ridership ───────────────────────────────────────────────
uta_routes = []
with open(DATA_DIR / "UTA_Routes_and_Most_Recent_Ridership.csv") as f:
    for r in csv.DictReader(f):
        uta_routes.append(r)

print(f"UTA routes loaded: {len(uta_routes)}")

# Parse city field (comma-separated, sometimes abbreviated)
# Map UTA city names to LODES city names
uta_city_map = {
    "SLC": "Salt Lake City",
    "S Ogden": "South Ogden",
    "S Weber": "South Weber",
    "North SL": "North Salt Lake",
    "W Bountiful": "West Bountiful",
    "LIndon": "Lindon",
}

RAIL_TYPES = {"Blue Line", "Red Line", "Green Line", "S Line", "FrontRunner", "BRT"}

transit_by_city = defaultdict(lambda: {
    "routes": set(),
    "total_boardings": 0,
    "rail_boardings": 0,
    "bus_boardings": 0,
    "has_rail": False,
    "has_brt": False,
    "has_frontrunner": False,
    "route_types": set(),
    "min_frequency": 999,
    "frequent_routes": 0,  # 15 min or better
})

for route in uta_routes:
    cities_raw = route.get("city", "")
    route_type = route.get("routetype", "")
    lineabbr = route.get("lineabbr", "")
    linename = route.get("linename", "")
    freq_str = route.get("frequency", "")
    avgbrd_str = route.get("avgbrd", "")

    # Parse average boardings
    try:
        avgbrd = int(avgbrd_str) if avgbrd_str else 0
    except ValueError:
        avgbrd = 0

    # Parse frequency (take minimum number from strings like "15-30", "30 peak")
    freq_nums = re.findall(r'\d+', freq_str)
    freq_min = int(freq_nums[0]) if freq_nums else 60

    is_rail = route_type in RAIL_TYPES
    is_brt = route_type == "BRT"
    is_fr = route_type == "FrontRunner"
    is_frequent = freq_min <= 15

    # Split cities
    cities = [c.strip() for c in cities_raw.split(",")]
    n_cities = len(cities) if cities else 1

    for city_raw in cities:
        city = uta_city_map.get(city_raw, city_raw)
        if not city:
            continue

        t = transit_by_city[city]
        t["routes"].add(lineabbr)
        # Approximate: split boardings evenly across cities on a route
        share = avgbrd / n_cities if n_cities > 0 else avgbrd
        t["total_boardings"] += share
        if is_rail or is_brt or is_fr:
            t["rail_boardings"] += share
        else:
            t["bus_boardings"] += share
        if is_rail:
            t["has_rail"] = True
        if is_brt:
            t["has_brt"] = True
        if is_fr:
            t["has_frontrunner"] = True
        t["route_types"].add(route_type)
        t["min_frequency"] = min(t["min_frequency"], freq_min)
        if is_frequent:
            t["frequent_routes"] += 1

# ── Compute transit gap scores ───────────────────────────────────────
gap_results = []
for city, cs in city_summary.items():
    t = transit_by_city.get(city, {
        "routes": set(), "total_boardings": 0, "rail_boardings": 0,
        "bus_boardings": 0, "has_rail": False, "has_brt": False,
        "has_frontrunner": False, "route_types": set(), "min_frequency": 999,
        "frequent_routes": 0,
    })

    n_routes = len(t["routes"])
    total_boardings = t["total_boardings"]
    commute_out = cs["commute_out"]

    # Transit gap = commuters going out minus transit boardings available
    transit_gap = max(commute_out - total_boardings, 0)

    # Commuters per route (how overloaded is each route)
    commuters_per_route = commute_out / n_routes if n_routes > 0 else float('inf')

    # Transit coverage ratio (what % of outbound demand does transit serve)
    coverage_pct = (total_boardings / commute_out * 100) if commute_out > 0 else 0

    # Composite gap score (higher = worse transit, bigger opportunity)
    # Factors: raw gap, inverse coverage, no rail penalty, frequency penalty
    gap_score = (
        (transit_gap / 1000) * 0.4 +                    # raw gap weight
        (100 - min(coverage_pct, 100)) * 0.3 +          # inverse coverage
        (0 if t["has_rail"] or t["has_frontrunner"] else 20) * 0.2 +  # no rail penalty
        (min(t["min_frequency"], 60) / 60 * 20) * 0.1   # frequency penalty
    )

    gap_results.append({
        "city": city,
        "residents": cs["residents"],
        "commute_out": commute_out,
        "n_routes": n_routes,
        "total_boardings": round(total_boardings),
        "rail_boardings": round(t["rail_boardings"]),
        "bus_boardings": round(t["bus_boardings"]),
        "has_rail": t["has_rail"],
        "has_brt": t["has_brt"],
        "has_frontrunner": t["has_frontrunner"],
        "min_frequency": t["min_frequency"] if t["min_frequency"] < 999 else None,
        "frequent_routes": t["frequent_routes"],
        "transit_gap": transit_gap,
        "coverage_pct": round(coverage_pct, 1),
        "commuters_per_route": round(commuters_per_route) if n_routes > 0 else None,
        "gap_score": round(gap_score, 1),
        "route_types": ", ".join(sorted(t["route_types"])) if t["route_types"] else "None",
    })

gap_results.sort(key=lambda x: x["gap_score"], reverse=True)

# Print top 20
print("\nTOP 20 TRANSIT GAPS (highest gap score = biggest opportunity):")
print(f"{'City':25s} {'CommOut':>8s} {'Routes':>6s} {'Board':>7s} {'Cover%':>7s} {'Gap':>8s} {'Score':>6s} {'Rail':>5s}")
for r in gap_results[:20]:
    rail = "Y" if r["has_rail"] or r["has_frontrunner"] else "N"
    print(f"{r['city']:25s} {int(r['commute_out']):8,d} {int(r['n_routes']):6d} {int(r['total_boardings']):7,d} {r['coverage_pct']:6.1f}% {int(r['transit_gap']):8,d} {r['gap_score']:6.1f} {rail:>5s}")

# ── Highlight rydlnk targets ─────────────────────────────────────────
targets = ["West Valley City", "Eagle Mountain", "Saratoga Springs",
           "Herriman", "Kearns", "Taylorsville", "West Jordan",
           "South Jordan", "Riverton", "Lehi"]

print("\nRYDLNK TARGET CITIES:")
for r in sorted([r for r in gap_results if r["city"] in targets], key=lambda x: -x["gap_score"]):
    rail = "Y" if r["has_rail"] or r["has_frontrunner"] else "N"
    print(f"  {r['city']:25s} CommOut={int(r['commute_out']):,d}  Routes={r['n_routes']}  Boardings={int(r['total_boardings']):,d}  Coverage={r['coverage_pct']:.1f}%  Gap={int(r['transit_gap']):,d}  Rail={rail}  Score={r['gap_score']:.1f}")

# ── Build HTML Report ─────────────────────────────────────────────────

top40 = gap_results[:40]

# Bar chart data: top 20 by gap score
top20 = gap_results[:20]
target_set = set(targets)

# Scatter: commute_out vs coverage_pct (all cities with routes)
scatter_data = [r for r in gap_results if r["commute_out"] > 500]

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Analysis 1.3: Transit Gap Identification | rydlnk</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0f172a; color: #e2e8f0; line-height: 1.6; }}
  .header {{ background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); padding: 2rem; border-bottom: 2px solid #ef4444; }}
  .header h1 {{ font-size: 1.8rem; color: #f87171; }}
  .header .subtitle {{ color: #94a3b8; margin-top: 0.25rem; }}
  .container {{ max-width: 1200px; margin: 0 auto; padding: 1.5rem; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 1rem; margin: 1.5rem 0; }}
  .kpi {{ background: #1e293b; border-radius: 12px; padding: 1.25rem; border: 1px solid #334155; }}
  .kpi .value {{ font-size: 2rem; font-weight: 700; color: #f87171; }}
  .kpi .label {{ font-size: 0.85rem; color: #94a3b8; margin-top: 0.25rem; }}
  .kpi .detail {{ font-size: 0.75rem; color: #64748b; margin-top: 0.5rem; }}
  .chart-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin: 1.5rem 0; }}
  .chart-box {{ background: #1e293b; border-radius: 12px; padding: 1.5rem; border: 1px solid #334155; }}
  .chart-box.full {{ grid-column: 1 / -1; }}
  .chart-box h3 {{ color: #f1f5f9; margin-bottom: 1rem; font-size: 1.1rem; }}
  .chart-box canvas {{ max-height: 450px; }}
  .section {{ margin-top: 2rem; }}
  .section h2 {{ color: #f1f5f9; font-size: 1.3rem; margin-bottom: 0.5rem; padding-bottom: 0.5rem; border-bottom: 1px solid #334155; }}
  .insight {{ background: #1e3a5f; border-left: 4px solid #3b82f6; padding: 1rem 1.25rem; border-radius: 0 8px 8px 0; margin: 1rem 0; }}
  .insight.warn {{ background: #451a1a; border-left-color: #ef4444; }}
  .insight strong {{ color: #60a5fa; }}
  .insight.warn strong {{ color: #f87171; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.8rem; }}
  th {{ background: #334155; color: #cbd5e1; padding: 0.6rem 0.5rem; text-align: left; position: sticky; top: 0; }}
  td {{ padding: 0.5rem 0.5rem; border-bottom: 1px solid #1e293b; }}
  tr:hover td {{ background: #1e293b; }}
  .highlight {{ background: #1e3a5f !important; }}
  .badge {{ display: inline-block; padding: 0.15rem 0.5rem; border-radius: 9999px; font-size: 0.65rem; font-weight: 600; }}
  .badge-danger {{ background: #ef444420; color: #f87171; }}
  .badge-warn {{ background: #f59e0b20; color: #fbbf24; }}
  .badge-ok {{ background: #22c55e20; color: #4ade80; }}
  .badge-target {{ background: #3b82f620; color: #60a5fa; }}
  .bar-fill {{ display: inline-block; height: 14px; border-radius: 3px; vertical-align: middle; }}
  @media (max-width: 768px) {{ .chart-row {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>

<div class="header">
  <div class="container">
    <h1>Analysis 1.3: Transit Gap Identification</h1>
    <div class="subtitle">LODES 2023 outbound commuters vs UTA ridership | {len(gap_results)} cities analyzed</div>
  </div>
</div>

<div class="container">
"""

# Find Eagle Mountain and WVC for KPIs
em = next((r for r in gap_results if r["city"] == "Eagle Mountain"), None)
wvc = next((r for r in gap_results if r["city"] == "West Valley City"), None)
ss = next((r for r in gap_results if r["city"] == "Saratoga Springs"), None)

# Count cities with zero transit
zero_transit = sum(1 for r in gap_results if r["n_routes"] == 0)
low_coverage = sum(1 for r in gap_results if r["coverage_pct"] < 5 and r["commute_out"] > 5000)

html += f"""
<div class="kpi-grid">
  <div class="kpi">
    <div class="value">{em['coverage_pct']:.1f}%</div>
    <div class="label">Eagle Mtn Transit Coverage</div>
    <div class="detail">{em['n_routes']} routes serving {em['commute_out']:,} outbound commuters</div>
  </div>
  <div class="kpi">
    <div class="value">{wvc['coverage_pct']:.1f}%</div>
    <div class="label">WVC Transit Coverage</div>
    <div class="detail">{wvc['n_routes']} routes, but {wvc['commute_out']:,} commuters going out</div>
  </div>
  <div class="kpi">
    <div class="value">{zero_transit}</div>
    <div class="label">Cities with Zero Transit</div>
    <div class="detail">No UTA routes at all</div>
  </div>
  <div class="kpi">
    <div class="value">{low_coverage}</div>
    <div class="label">Cities &lt;5% Coverage</div>
    <div class="detail">With 5,000+ outbound commuters</div>
  </div>
</div>

<div class="insight warn">
  <strong>Critical Finding:</strong> Eagle Mountain has {em['commute_out']:,} outbound commuters but only
  {em['total_boardings']:,} daily transit boardings across {em['n_routes']} route(s) — a {em['coverage_pct']:.1f}% coverage rate.
  Saratoga Springs: {ss['commute_out']:,} commuters, {ss['total_boardings']:,} boardings, {ss['coverage_pct']:.1f}% coverage.
  These are the largest unserved commuter populations in Utah and the core of rydlnk Corridor A.
</div>

<!-- Charts -->
<div class="chart-row">
  <div class="chart-box full">
    <h3>Transit Gap Score — Top 20 Cities (higher = bigger opportunity)</h3>
    <canvas id="gapBarChart"></canvas>
  </div>
</div>

<div class="chart-row">
  <div class="chart-box">
    <h3>Commuters Out vs Transit Coverage %</h3>
    <canvas id="scatterChart"></canvas>
  </div>
  <div class="chart-box">
    <h3>rydlnk Target Cities — Transit Coverage</h3>
    <canvas id="targetChart"></canvas>
  </div>
</div>

<!-- Full table -->
<div class="section">
  <h2>Transit Gap Rankings — Top 40 Cities</h2>
  <div style="overflow-x:auto; max-height:600px; overflow-y:auto;">
    <table>
      <thead>
        <tr>
          <th>#</th>
          <th>City</th>
          <th>Commute Out</th>
          <th>Routes</th>
          <th>Boardings</th>
          <th>Coverage</th>
          <th>Gap</th>
          <th>Rail/BRT</th>
          <th>FrontRunner</th>
          <th>Best Freq</th>
          <th>Gap Score</th>
        </tr>
      </thead>
      <tbody>
"""

for i, r in enumerate(top40):
    is_target = r["city"] in target_set
    css = "highlight" if is_target else ""
    target_badge = ' <span class="badge badge-target">TARGET</span>' if is_target else ""

    # Coverage badge
    if r["coverage_pct"] < 2:
        cov_badge = "badge-danger"
    elif r["coverage_pct"] < 10:
        cov_badge = "badge-warn"
    else:
        cov_badge = "badge-ok"

    freq_str = f"{r['min_frequency']} min" if r["min_frequency"] else "None"
    rail_str = "TRAX" if r["has_rail"] else ("BRT" if r["has_brt"] else "No")
    fr_str = "Yes" if r["has_frontrunner"] else "No"

    # Coverage bar
    bar_width = min(r["coverage_pct"], 100)
    bar_color = "#ef4444" if r["coverage_pct"] < 5 else "#f59e0b" if r["coverage_pct"] < 20 else "#22c55e"

    html += f"""        <tr class="{css}">
          <td>{i+1}</td>
          <td>{r['city']}{target_badge}</td>
          <td>{r['commute_out']:,}</td>
          <td>{r['n_routes']}</td>
          <td>{r['total_boardings']:,}</td>
          <td><span class="bar-fill" style="width:{bar_width}px; background:{bar_color};"></span> <span class="badge {cov_badge}">{r['coverage_pct']:.1f}%</span></td>
          <td>{r['transit_gap']:,}</td>
          <td>{rail_str}</td>
          <td>{fr_str}</td>
          <td>{freq_str}</td>
          <td><strong>{r['gap_score']:.1f}</strong></td>
        </tr>
"""

html += """      </tbody>
    </table>
  </div>
</div>

</div> <!-- /container -->

<script>
// Gap bar chart
const gapLabels = """ + json.dumps([r["city"] for r in top20]) + """;
const gapScores = """ + json.dumps([r["gap_score"] for r in top20]) + """;
const gapColors = """ + json.dumps(["#3b82f6" if r["city"] in target_set else "#475569" for r in top20]) + """;

new Chart(document.getElementById('gapBarChart'), {
  type: 'bar',
  data: {
    labels: gapLabels,
    datasets: [{
      label: 'Gap Score',
      data: gapScores,
      backgroundColor: gapColors,
      borderRadius: 4,
    }]
  },
  options: {
    indexAxis: 'y',
    responsive: true,
    plugins: { legend: { display: false } },
    scales: {
      x: { title: { display: true, text: 'Transit Gap Score (higher = bigger opportunity)', color: '#94a3b8' }, ticks: { color: '#64748b' }, grid: { color: '#1e293b' } },
      y: { ticks: { color: '#cbd5e1', font: { size: 11 } }, grid: { display: false } }
    }
  }
});

// Scatter: commute out vs coverage
const scatterData = """ + json.dumps([{
    "x": r["commute_out"],
    "y": min(r["coverage_pct"], 100),
    "city": r["city"],
    "isTarget": r["city"] in target_set,
} for r in scatter_data]) + """;

new Chart(document.getElementById('scatterChart'), {
  type: 'scatter',
  data: {
    datasets: [
      {
        label: 'Target Cities',
        data: scatterData.filter(d => d.isTarget),
        backgroundColor: '#3b82f6',
        pointRadius: 8,
        pointStyle: 'triangle',
      },
      {
        label: 'Other Cities',
        data: scatterData.filter(d => !d.isTarget),
        backgroundColor: '#475569',
        pointRadius: 4,
      }
    ]
  },
  options: {
    responsive: true,
    plugins: {
      legend: { labels: { color: '#94a3b8' } },
      tooltip: { callbacks: { label: (ctx) => ctx.raw.city + ': ' + ctx.raw.x.toLocaleString() + ' commuters, ' + ctx.raw.y.toFixed(1) + '% coverage' } }
    },
    scales: {
      x: { title: { display: true, text: 'Outbound Commuters', color: '#94a3b8' }, ticks: { color: '#64748b' }, grid: { color: '#1e293b' } },
      y: { title: { display: true, text: 'Transit Coverage %', color: '#94a3b8' }, ticks: { color: '#64748b' }, grid: { color: '#1e293b' }, max: 100 }
    }
  }
});

// Target cities coverage comparison
const targetCities = """ + json.dumps([r for r in sorted([r for r in gap_results if r["city"] in target_set], key=lambda x: x["coverage_pct"])]) + """;

new Chart(document.getElementById('targetChart'), {
  type: 'bar',
  data: {
    labels: targetCities.map(d => d.city),
    datasets: [
      {
        label: 'Transit Boardings',
        data: targetCities.map(d => d.total_boardings),
        backgroundColor: '#22c55e',
        borderRadius: 4,
      },
      {
        label: 'Unserved Commuters',
        data: targetCities.map(d => d.transit_gap),
        backgroundColor: '#ef4444',
        borderRadius: 4,
      }
    ]
  },
  options: {
    indexAxis: 'y',
    responsive: true,
    plugins: { legend: { labels: { color: '#94a3b8' } } },
    scales: {
      x: { stacked: true, ticks: { color: '#64748b' }, grid: { color: '#1e293b' }, title: { display: true, text: 'Workers', color: '#94a3b8' } },
      y: { stacked: true, ticks: { color: '#cbd5e1', font: { size: 10 } }, grid: { display: false } }
    }
  }
});
</script>

<div class="container" style="padding-bottom:3rem;">
  <div class="insight">
    <strong>Analysis 1.3 Summary for Investors:</strong><br>
    Utah has massive transit deserts in its fastest-growing communities. Eagle Mountain ({em['commute_out']:,} outbound commuters)
    and Saratoga Springs ({ss['commute_out']:,}) have transit coverage under {max(em['coverage_pct'], ss['coverage_pct']):.0f}% — essentially zero viable public transit.
    Even West Valley City, with {wvc['n_routes']} bus routes, only covers {wvc['coverage_pct']:.0f}% of its {wvc['commute_out']:,} outbound commuters.
    These gaps represent rydlnk's core market opportunity: hundreds of thousands of daily commuters with no alternative to driving alone.
  </div>
  <p style="color:#64748b; font-size:0.75rem; margin-top:1rem;">
    Source: LODES 8.4 (2023), UTA Routes & Ridership | rydlnk LLC
  </p>
</div>

</body>
</html>
"""

with open(DATA_DIR / "analysis_1_3_transit_gap.html", "w") as f:
    f.write(html)

print(f"\nReport: {DATA_DIR / 'analysis_1_3_transit_gap.html'}")
