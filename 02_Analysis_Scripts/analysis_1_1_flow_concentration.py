"""
Analysis 1.1: Commuting Flow Concentration
- Gini coefficient for flow distribution
- Lorenz curve visualization
- Pareto analysis (what % of corridors carry what % of workers)
- Top corridor identification for rydlnk targeting

Input: utah_commuting_flows_2023.csv (27,275 city pairs)
Output: analysis_1_1_flow_concentration.html (interactive Chart.js report)
"""

import csv
import json
import math
from pathlib import Path

DATA_DIR = Path("/home/joe/Utah_Commuting")
INPUT_CSV = DATA_DIR / "utah_commuting_flows_2023.csv"

# ── Load data ──────────────────────────────────────────────────────────
rows = []
with open(INPUT_CSV, newline="") as f:
    reader = csv.DictReader(f)
    for r in reader:
        workers = int(r["workers"])
        if workers > 0:
            rows.append({
                "home": r["home_city"],
                "work": r["work_city"],
                "workers": workers,
                "young": int(r["age_29_or_younger"]),
                "mid": int(r["age_30_to_54"]),
                "older": int(r["age_55_or_older"]),
                "low_earn": int(r["earn_1250_or_less"]),
                "mid_earn": int(r["earn_1251_to_3333"]),
                "high_earn": int(r["earn_3334_or_more"]),
            })

# Sort by workers ascending for Lorenz curve
rows.sort(key=lambda x: x["workers"])
total_workers = sum(r["workers"] for r in rows)
n = len(rows)

print(f"Loaded {n:,} city pairs, {total_workers:,} total workers")

# ── Gini Coefficient ──────────────────────────────────────────────────
# Standard formula: G = (2 * sum(i * x_i)) / (n * sum(x_i)) - (n+1)/n
cumulative = 0
weighted_sum = 0
for i, r in enumerate(rows, 1):
    weighted_sum += i * r["workers"]
    cumulative += r["workers"]

gini = (2 * weighted_sum) / (n * total_workers) - (n + 1) / n
print(f"Gini coefficient: {gini:.4f}")

# ── Lorenz Curve Points ──────────────────────────────────────────────
lorenz_x = [0.0]  # cumulative % of corridors
lorenz_y = [0.0]  # cumulative % of workers
cum_workers = 0
# Sample ~200 points for smooth curve
step = max(1, n // 200)
for i, r in enumerate(rows):
    cum_workers += r["workers"]
    if (i + 1) % step == 0 or i == n - 1:
        lorenz_x.append(round((i + 1) / n * 100, 2))
        lorenz_y.append(round(cum_workers / total_workers * 100, 2))

# ── Pareto Analysis ──────────────────────────────────────────────────
# What % of corridors carry 50%, 80%, 90% of workers?
rows_desc = sorted(rows, key=lambda x: x["workers"], reverse=True)
cum = 0
pareto_thresholds = {50: None, 80: None, 90: None, 95: None}
for i, r in enumerate(rows_desc):
    cum += r["workers"]
    pct_workers = cum / total_workers * 100
    pct_corridors = (i + 1) / n * 100
    for threshold in pareto_thresholds:
        if pareto_thresholds[threshold] is None and pct_workers >= threshold:
            pareto_thresholds[threshold] = {
                "corridors": i + 1,
                "pct_corridors": round(pct_corridors, 2),
                "pct_workers": round(pct_workers, 2),
            }

for t, v in pareto_thresholds.items():
    print(f"  Top {v['corridors']:,} corridors ({v['pct_corridors']:.1f}%) carry {t}% of workers")

# ── Top 30 Corridors ────────────────────────────────────────────────
top30 = rows_desc[:30]
# Flag self-contained vs inter-city
for r in top30:
    r["is_self"] = r["home"] == r["work"]

# ── Inter-city only top 20 ──────────────────────────────────────────
intercity = [r for r in rows_desc if r["home"] != r["work"]][:20]

# ── Corridor A & B specific data ─────────────────────────────────────
corridor_a_cities = ["Eagle Mountain", "Saratoga Springs"]
corridor_b_home = "West Valley City"
corridor_b_work = "Salt Lake City"

corridor_a_flows = [r for r in rows_desc if r["home"] in corridor_a_cities and r["work"] == "Lehi"]
corridor_b_flow = next((r for r in rows_desc if r["home"] == corridor_b_home and r["work"] == corridor_b_work), None)

# Rank of rydlnk corridors
for i, r in enumerate(rows_desc):
    if r["home"] == "West Valley City" and r["work"] == "Salt Lake City":
        wvc_slc_rank = i + 1
    if r["home"] == "Eagle Mountain" and r["work"] == "Lehi":
        em_lehi_rank = i + 1
    if r["home"] == "Saratoga Springs" and r["work"] == "Lehi":
        ss_lehi_rank = i + 1

print(f"\nrydlnk Corridor Rankings (out of {n:,}):")
print(f"  WVC → SLC: #{wvc_slc_rank} ({corridor_b_flow['workers']:,} workers)")
for f in corridor_a_flows:
    print(f"  {f['home']} → Lehi: {f['workers']:,} workers")

# ── Concentration by origin city ─────────────────────────────────────
from collections import defaultdict
origin_totals = defaultdict(int)
for r in rows:
    origin_totals[r["home"]] += r["workers"]
origin_sorted = sorted(origin_totals.items(), key=lambda x: x[1], reverse=True)[:20]

# ── HHI (Herfindahl-Hirschman Index) for flow concentration ─────────
# Measures market concentration: sum of squared market shares
hhi = sum((r["workers"] / total_workers * 100) ** 2 for r in rows)
print(f"\nHHI: {hhi:.2f} (0=perfect competition, 10000=monopoly)")

# ── Age & Earnings profiles for target corridors ─────────────────────
def profile(r):
    w = r["workers"]
    return {
        "young_pct": round(r["young"] / w * 100, 1),
        "mid_pct": round(r["mid"] / w * 100, 1),
        "older_pct": round(r["older"] / w * 100, 1),
        "low_earn_pct": round(r["low_earn"] / w * 100, 1),
        "mid_earn_pct": round(r["mid_earn"] / w * 100, 1),
        "high_earn_pct": round(r["high_earn"] / w * 100, 1),
    }

wvc_profile = profile(corridor_b_flow) if corridor_b_flow else {}
corridor_a_profiles = {f["home"]: profile(f) for f in corridor_a_flows}

# ── Build the HTML report ────────────────────────────────────────────

# Pareto cumulative data for chart (top 100 corridors)
pareto_labels = []
pareto_cum_pct = []
cum = 0
for i, r in enumerate(rows_desc[:200]):
    cum += r["workers"]
    pareto_labels.append(f"#{i+1}")
    pareto_cum_pct.append(round(cum / total_workers * 100, 2))

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Analysis 1.1: Flow Concentration | rydlnk</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0f172a; color: #e2e8f0; line-height: 1.6; }}
  .header {{ background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); padding: 2rem; border-bottom: 2px solid #3b82f6; }}
  .header h1 {{ font-size: 1.8rem; color: #60a5fa; }}
  .header .subtitle {{ color: #94a3b8; margin-top: 0.25rem; }}
  .container {{ max-width: 1200px; margin: 0 auto; padding: 1.5rem; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 1rem; margin: 1.5rem 0; }}
  .kpi {{ background: #1e293b; border-radius: 12px; padding: 1.25rem; border: 1px solid #334155; }}
  .kpi .value {{ font-size: 2rem; font-weight: 700; color: #60a5fa; }}
  .kpi .label {{ font-size: 0.85rem; color: #94a3b8; margin-top: 0.25rem; }}
  .kpi .detail {{ font-size: 0.75rem; color: #64748b; margin-top: 0.5rem; }}
  .chart-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin: 1.5rem 0; }}
  .chart-box {{ background: #1e293b; border-radius: 12px; padding: 1.5rem; border: 1px solid #334155; }}
  .chart-box.full {{ grid-column: 1 / -1; }}
  .chart-box h3 {{ color: #f1f5f9; margin-bottom: 1rem; font-size: 1.1rem; }}
  .chart-box canvas {{ max-height: 400px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; }}
  th {{ background: #334155; color: #cbd5e1; padding: 0.6rem 0.8rem; text-align: left; position: sticky; top: 0; }}
  td {{ padding: 0.5rem 0.8rem; border-bottom: 1px solid #1e293b; }}
  tr:hover td {{ background: #1e293b; }}
  .highlight {{ background: #1e3a5f !important; }}
  .badge {{ display: inline-block; padding: 0.15rem 0.5rem; border-radius: 9999px; font-size: 0.7rem; font-weight: 600; }}
  .badge-a {{ background: #3b82f620; color: #60a5fa; }}
  .badge-b {{ background: #f59e0b20; color: #fbbf24; }}
  .badge-self {{ background: #64748b20; color: #94a3b8; }}
  .insight {{ background: #1e3a5f; border-left: 4px solid #3b82f6; padding: 1rem 1.25rem; border-radius: 0 8px 8px 0; margin: 1rem 0; }}
  .insight strong {{ color: #60a5fa; }}
  .section {{ margin-top: 2rem; }}
  .section h2 {{ color: #f1f5f9; font-size: 1.3rem; margin-bottom: 0.5rem; padding-bottom: 0.5rem; border-bottom: 1px solid #334155; }}
  @media (max-width: 768px) {{ .chart-row {{ grid-template-columns: 1fr; }} .kpi-grid {{ grid-template-columns: 1fr 1fr; }} }}
</style>
</head>
<body>

<div class="header">
  <div class="container">
    <h1>Analysis 1.1: Commuting Flow Concentration</h1>
    <div class="subtitle">Utah LODES 2023 | {n:,} city pairs | {total_workers:,} worker-commutes</div>
  </div>
</div>

<div class="container">

<!-- KPIs -->
<div class="kpi-grid">
  <div class="kpi">
    <div class="value">{gini:.3f}</div>
    <div class="label">Gini Coefficient</div>
    <div class="detail">1.0 = perfect concentration, 0.0 = uniform. Utah flows are extremely concentrated.</div>
  </div>
  <div class="kpi">
    <div class="value">{pareto_thresholds[50]['pct_corridors']:.1f}%</div>
    <div class="label">Corridors for 50% of Workers</div>
    <div class="detail">{pareto_thresholds[50]['corridors']:,} of {n:,} corridors carry half of all commuters</div>
  </div>
  <div class="kpi">
    <div class="value">{pareto_thresholds[80]['pct_corridors']:.1f}%</div>
    <div class="label">Corridors for 80% of Workers</div>
    <div class="detail">{pareto_thresholds[80]['corridors']:,} corridors — classic Pareto concentration</div>
  </div>
  <div class="kpi">
    <div class="value">#{wvc_slc_rank}</div>
    <div class="label">WVC → SLC Rank</div>
    <div class="detail">{corridor_b_flow['workers']:,} workers — Corridor B</div>
  </div>
</div>

<!-- Insight callout -->
<div class="insight">
  <strong>Key Finding:</strong> Utah's commuting flows exhibit extreme concentration (Gini {gini:.3f}).
  Just {pareto_thresholds[50]['corridors']:,} corridors ({pareto_thresholds[50]['pct_corridors']:.1f}% of all pairs) carry 50% of workers.
  This validates a corridor-focused launch strategy — rydlnk doesn't need to cover the whole state, just the right corridors.
</div>

<!-- Charts Row 1: Lorenz + Pareto -->
<div class="chart-row">
  <div class="chart-box">
    <h3>Lorenz Curve — Flow Inequality</h3>
    <canvas id="lorenzChart"></canvas>
  </div>
  <div class="chart-box">
    <h3>Pareto Accumulation — Top 200 Corridors</h3>
    <canvas id="paretoChart"></canvas>
  </div>
</div>

<!-- Charts Row 2: Top corridors bar chart -->
<div class="chart-row">
  <div class="chart-box full">
    <h3>Top 20 Inter-City Corridors (excludes self-contained)</h3>
    <canvas id="topCorridorsChart"></canvas>
  </div>
</div>

<!-- Corridor profiles -->
<div class="section">
  <h2>rydlnk Target Corridor Profiles</h2>
  <div class="chart-row">
    <div class="chart-box">
      <h3>Corridor B: WVC → SLC — Demographics</h3>
      <canvas id="wvcProfileChart"></canvas>
      <div class="insight" style="margin-top:1rem">
        <strong>{wvc_profile.get('low_earn_pct', 0)}%</strong> earn &le;$1,250/mo ($15K/yr) — price-sensitive segment ideal for $2-4 rides.
        <strong>{wvc_profile.get('young_pct', 0)}%</strong> are under 30 — smartphone-native, app-adoptable.
      </div>
    </div>
    <div class="chart-box">
      <h3>Corridor A: Eagle Mtn / Saratoga → Lehi</h3>
      <canvas id="corrAProfileChart"></canvas>
      <div class="insight" style="margin-top:1rem">
        <strong>{corridor_a_profiles.get('Eagle Mountain', {}).get('high_earn_pct', 0)}%</strong> of Eagle Mtn→Lehi commuters earn &ge;$3,334/mo ($40K+) — can afford $6-10 rides.
      </div>
    </div>
  </div>
</div>

<!-- Full table -->
<div class="section">
  <h2>Top 30 Corridors — Full Detail</h2>
  <div style="overflow-x:auto; max-height: 600px; overflow-y: auto;">
    <table>
      <thead>
        <tr>
          <th>#</th>
          <th>Origin</th>
          <th>Destination</th>
          <th>Workers</th>
          <th>% Total</th>
          <th>&le;29</th>
          <th>30-54</th>
          <th>55+</th>
          <th>Low $</th>
          <th>Mid $</th>
          <th>High $</th>
          <th>Type</th>
        </tr>
      </thead>
      <tbody>
"""

for i, r in enumerate(top30):
    w = r["workers"]
    pct = r["workers"] / total_workers * 100
    p = profile(r)
    css_class = ""
    badge = ""
    if r["home"] == "West Valley City" and r["work"] == "Salt Lake City":
        css_class = "highlight"
        badge = '<span class="badge badge-b">Corridor B</span>'
    elif r["home"] in corridor_a_cities and r["work"] == "Lehi":
        css_class = "highlight"
        badge = '<span class="badge badge-a">Corridor A</span>'
    elif r["is_self"]:
        badge = '<span class="badge badge-self">Self</span>'

    html += f"""        <tr class="{css_class}">
          <td>{i+1}</td>
          <td>{r['home']}</td>
          <td>{r['work']}</td>
          <td>{w:,}</td>
          <td>{pct:.2f}%</td>
          <td>{p['young_pct']}%</td>
          <td>{p['mid_pct']}%</td>
          <td>{p['older_pct']}%</td>
          <td>{p['low_earn_pct']}%</td>
          <td>{p['mid_earn_pct']}%</td>
          <td>{p['high_earn_pct']}%</td>
          <td>{badge}</td>
        </tr>
"""

html += """      </tbody>
    </table>
  </div>
</div>

<!-- Origin city concentration -->
<div class="section">
  <h2>Top 20 Origin Cities by Total Outbound Workers</h2>
  <div class="chart-row">
    <div class="chart-box full">
      <canvas id="originChart"></canvas>
    </div>
  </div>
</div>

</div> <!-- /container -->

<script>
const lorenzX = """ + json.dumps(lorenz_x) + """;
const lorenzY = """ + json.dumps(lorenz_y) + """;

new Chart(document.getElementById('lorenzChart'), {
  type: 'line',
  data: {
    labels: lorenzX,
    datasets: [
      {
        label: 'Actual Distribution',
        data: lorenzY,
        borderColor: '#3b82f6',
        backgroundColor: 'rgba(59,130,246,0.1)',
        fill: true,
        pointRadius: 0,
        borderWidth: 2,
      },
      {
        label: 'Perfect Equality',
        data: lorenzX,
        borderColor: '#64748b',
        borderDash: [5, 5],
        pointRadius: 0,
        borderWidth: 1,
        fill: false,
      }
    ]
  },
  options: {
    responsive: true,
    plugins: {
      legend: { labels: { color: '#94a3b8' } },
      tooltip: {
        callbacks: {
          label: (ctx) => ctx.dataset.label + ': ' + ctx.parsed.y.toFixed(1) + '% of workers'
        }
      }
    },
    scales: {
      x: { title: { display: true, text: '% of Corridors (sorted smallest to largest)', color: '#94a3b8' }, ticks: { color: '#64748b', maxTicksLimit: 10 }, grid: { color: '#1e293b' } },
      y: { title: { display: true, text: '% of Workers', color: '#94a3b8' }, ticks: { color: '#64748b' }, grid: { color: '#1e293b' } }
    }
  }
});

const paretoLabels = """ + json.dumps(pareto_labels) + """;
const paretoCum = """ + json.dumps(pareto_cum_pct) + """;

new Chart(document.getElementById('paretoChart'), {
  type: 'line',
  data: {
    labels: paretoLabels,
    datasets: [{
      label: 'Cumulative % of Workers',
      data: paretoCum,
      borderColor: '#f59e0b',
      backgroundColor: 'rgba(245,158,11,0.1)',
      fill: true,
      pointRadius: 0,
      borderWidth: 2,
    }]
  },
  options: {
    responsive: true,
    plugins: {
      legend: { labels: { color: '#94a3b8' } },
      annotation: {}
    },
    scales: {
      x: { title: { display: true, text: 'Corridor Rank (largest first)', color: '#94a3b8' }, ticks: { color: '#64748b', maxTicksLimit: 10 }, grid: { color: '#1e293b' } },
      y: { title: { display: true, text: 'Cumulative % of Workers', color: '#94a3b8' }, ticks: { color: '#64748b' }, grid: { color: '#1e293b' }, max: 100 }
    }
  }
});

// Top 20 inter-city corridors
const icLabels = """ + json.dumps([f"{r['home']} → {r['work']}" for r in intercity]) + """;
const icValues = """ + json.dumps([r["workers"] for r in intercity]) + """;
const icColors = """ + json.dumps(["#f59e0b" if (r["home"] == "West Valley City" and r["work"] == "Salt Lake City") else "#3b82f6" if (r["home"] in corridor_a_cities and r["work"] == "Lehi") else "#475569" for r in intercity]) + """;

new Chart(document.getElementById('topCorridorsChart'), {
  type: 'bar',
  data: {
    labels: icLabels,
    datasets: [{
      label: 'Workers',
      data: icValues,
      backgroundColor: icColors,
      borderRadius: 4,
    }]
  },
  options: {
    indexAxis: 'y',
    responsive: true,
    plugins: { legend: { display: false } },
    scales: {
      x: { title: { display: true, text: 'Workers', color: '#94a3b8' }, ticks: { color: '#64748b' }, grid: { color: '#1e293b' } },
      y: { ticks: { color: '#cbd5e1', font: { size: 11 } }, grid: { display: false } }
    }
  }
});

// WVC → SLC profile (age + earnings)
""" + (f"""
new Chart(document.getElementById('wvcProfileChart'), {{
  type: 'doughnut',
  data: {{
    labels: ['<$15K/yr', '$15-40K/yr', '>$40K/yr'],
    datasets: [{{
      data: [{wvc_profile['low_earn_pct']}, {wvc_profile['mid_earn_pct']}, {wvc_profile['high_earn_pct']}],
      backgroundColor: ['#ef4444', '#f59e0b', '#22c55e'],
      borderWidth: 0,
    }}]
  }},
  options: {{
    responsive: true,
    plugins: {{
      legend: {{ position: 'bottom', labels: {{ color: '#94a3b8' }} }},
      title: {{ display: true, text: '{corridor_b_flow["workers"]:,} workers — Earnings Distribution', color: '#94a3b8' }}
    }}
  }}
}});
""" if corridor_b_flow else "") + """

// Corridor A profiles
const corrAData = """ + json.dumps([{
    "label": f["home"],
    "workers": f["workers"],
    "earnings": [profile(f)["low_earn_pct"], profile(f)["mid_earn_pct"], profile(f)["high_earn_pct"]]
} for f in corridor_a_flows]) + """;

new Chart(document.getElementById('corrAProfileChart'), {
  type: 'bar',
  data: {
    labels: ['<$15K/yr', '$15-40K/yr', '>$40K/yr'],
    datasets: corrAData.map((d, i) => ({
      label: d.label + ' (' + d.workers.toLocaleString() + ')',
      data: d.earnings,
      backgroundColor: i === 0 ? '#3b82f6' : '#60a5fa',
      borderRadius: 4,
    }))
  },
  options: {
    responsive: true,
    plugins: { legend: { labels: { color: '#94a3b8' } } },
    scales: {
      x: { ticks: { color: '#cbd5e1' }, grid: { color: '#1e293b' } },
      y: { title: { display: true, text: '% of Workers', color: '#94a3b8' }, ticks: { color: '#64748b' }, grid: { color: '#1e293b' } }
    }
  }
});

// Origin city chart
const originLabels = """ + json.dumps([o[0] for o in origin_sorted]) + """;
const originValues = """ + json.dumps([o[1] for o in origin_sorted]) + """;
const originColors = originLabels.map(l => {
  if (l === 'West Valley City') return '#f59e0b';
  if (l === 'Eagle Mountain' || l === 'Saratoga Springs') return '#3b82f6';
  return '#475569';
});

new Chart(document.getElementById('originChart'), {
  type: 'bar',
  data: {
    labels: originLabels,
    datasets: [{
      label: 'Total Outbound Workers',
      data: originValues,
      backgroundColor: originColors,
      borderRadius: 4,
    }]
  },
  options: {
    responsive: true,
    plugins: { legend: { display: false } },
    scales: {
      x: { ticks: { color: '#cbd5e1', maxRotation: 45 }, grid: { color: '#1e293b' } },
      y: { title: { display: true, text: 'Workers', color: '#94a3b8' }, ticks: { color: '#64748b' }, grid: { color: '#1e293b' } }
    }
  }
});
</script>

<div class="container" style="padding-bottom: 3rem;">
  <div class="insight">
    <strong>Analysis 1.1 Summary for Investors:</strong><br>
    Utah commuting is <em>extremely</em> concentrated — Gini of """ + f"{gini:.3f}" + """. A tiny fraction of corridors
    carry the majority of commuters. rydlnk's two target corridors (WVC→SLC at #""" + str(wvc_slc_rank) + """ and Eagle Mountain→Lehi)
    sit squarely in the high-volume sweet spot. This means rydlnk can capture meaningful market share by
    focusing on just 2-3 corridors rather than building a city-wide network.
  </div>
  <p style="color:#64748b; font-size:0.75rem; margin-top:1rem;">
    Source: US Census LODES 8.4 (2023) | Generated """ + "2026-03-06" + """ | rydlnk LLC
  </p>
</div>

</body>
</html>
"""

output_path = DATA_DIR / "analysis_1_1_flow_concentration.html"
with open(output_path, "w") as f:
    f.write(html)

print(f"\nReport written to {output_path}")
