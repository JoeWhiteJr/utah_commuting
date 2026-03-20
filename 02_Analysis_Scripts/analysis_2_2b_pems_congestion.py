"""
Analysis 2.2b: Congestion Cost & Reliability (PeMS Data)
Uses UDOT PeMS 5-minute detector data to quantify congestion on rydlnk corridors.

Input: 8 PeMS Excel exports (TTI + Delay for I-15 N, I-15 S, SR-201 E, SR-201 W)
Output: analysis_2_2b_pems_congestion.html
"""

import json
import math
from pathlib import Path
from collections import defaultdict
import openpyxl

DATA_DIR = Path("/home/joe/Utah_Commuting")

# ── Load all PeMS datasets ───────────────────────────────────────────

DATASETS = [
    ("pems_i15n_travel_time_index.xlsx", "I-15 Northbound", "TTI", "#3b82f6", "Corridor A: toward SLC (AM commute)"),
    ("pems_i15n_delay.xlsx", "I-15 Northbound", "Delay", "#3b82f6", ""),
    ("pems_i15s_travel_time_index.xlsx", "I-15 Southbound", "TTI", "#60a5fa", "Corridor A: toward Lehi (PM return)"),
    ("pems_i15s_delay.xlsx", "I-15 Southbound", "Delay", "#60a5fa", ""),
    ("pems_sr201e_travel_time_index.xlsx", "SR-201 Eastbound", "TTI", "#f59e0b", "Corridor B: WVC toward SLC (AM commute)"),
    ("pems_sr201e_delay.xlsx", "SR-201 Eastbound", "Delay", "#f59e0b", ""),
    ("pems_sr201w_travel_time_index.xlsx", "SR-201 Westbound", "TTI", "#fb923c", "Corridor B: SLC toward WVC (PM return)"),
    ("pems_sr201w_delay.xlsx", "SR-201 Westbound", "Delay", "#fb923c", ""),
]

all_data = {}

for fname, road, metric, color, desc in DATASETS:
    wb = openpyxl.load_workbook(DATA_DIR / fname, read_only=True, data_only=True)
    ws = wb["Report Data"]

    hourly = defaultdict(list)
    daily_total = defaultdict(float)
    daily_peak = defaultdict(float)

    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row[0] or not hasattr(row[0], "weekday"):
            continue
        dt = row[0]
        val = row[1] if row[1] else 0
        if dt.weekday() < 5:
            hourly[dt.hour].append(val)
            date_str = dt.strftime("%Y-%m-%d")
            daily_total[date_str] += val
            daily_peak[date_str] = max(daily_peak[date_str], val)

    wb.close()

    key = f"{road}_{metric}"
    all_data[key] = {
        "road": road,
        "metric": metric,
        "color": color,
        "desc": desc,
        "hourly": {h: {"avg": sum(v)/len(v), "max": max(v), "min": min(v),
                       "p90": sorted(v)[int(len(v)*0.9)] if v else 0,
                       "n": len(v)}
                   for h, v in hourly.items()},
        "daily_total": daily_total,
        "daily_peak": daily_peak,
        "n_days": len(daily_total),
    }

# ── Compute key metrics ──────────────────────────────────────────────

# Per-commuter delay estimate
# I-15 has ~200,000 AADT (both directions combined), ~100K per direction
# SR-201 has ~110,000 AADT, ~55K per direction
# Peak hour carries ~8% of daily traffic

CORRIDOR_PARAMS = {
    "I-15 Northbound": {"peak_hr_vehicles": 8000, "distance_mi": 20, "freeflow_min": 18},
    "I-15 Southbound": {"peak_hr_vehicles": 8000, "distance_mi": 20, "freeflow_min": 18},
    "SR-201 Eastbound": {"peak_hr_vehicles": 4500, "distance_mi": 9.6, "freeflow_min": 9},
    "SR-201 Westbound": {"peak_hr_vehicles": 4500, "distance_mi": 9.6, "freeflow_min": 9},
}

summary = []
for road, params in CORRIDOR_PARAMS.items():
    tti_key = f"{road}_TTI"
    delay_key = f"{road}_Delay"

    tti = all_data.get(tti_key, {})
    delay = all_data.get(delay_key, {})

    # Find worst commute hour
    if "Northbound" in road or "Eastbound" in road:
        # AM commute direction
        am_hours = [7, 8]
        pm_hours = [16, 17]
    else:
        # PM return direction
        am_hours = [7, 8]
        pm_hours = [16, 17]

    peak_delay_hour = max(range(24), key=lambda h: delay.get("hourly", {}).get(h, {}).get("avg", 0))
    peak_delay_avg = delay.get("hourly", {}).get(peak_delay_hour, {}).get("avg", 0)
    peak_delay_max = delay.get("hourly", {}).get(peak_delay_hour, {}).get("max", 0)

    peak_tti_hour = max(range(24), key=lambda h: tti.get("hourly", {}).get(h, {}).get("avg", 0))
    peak_tti_avg = tti.get("hourly", {}).get(peak_tti_hour, {}).get("avg", 0)
    peak_tti_max = tti.get("hourly", {}).get(peak_tti_hour, {}).get("max", 0)

    # Per-commuter delay: veh-hours of delay / vehicles in that hour * 60 = minutes
    per_commuter_min_avg = (peak_delay_avg / params["peak_hr_vehicles"] * 60) if params["peak_hr_vehicles"] > 0 else 0
    per_commuter_min_max = (peak_delay_max / params["peak_hr_vehicles"] * 60) if params["peak_hr_vehicles"] > 0 else 0

    # Actual travel time
    actual_min_avg = params["freeflow_min"] * peak_tti_avg
    actual_min_worst = params["freeflow_min"] * peak_tti_max

    # Daily totals
    daily_delays = list(delay.get("daily_total", {}).values())
    daily_avg = sum(daily_delays) / len(daily_delays) if daily_delays else 0
    daily_worst = max(daily_delays) if daily_delays else 0

    # Annual cost (at $20/hr value of time, typical USDOT)
    annual_veh_hrs_delay = daily_avg * 260
    annual_cost = annual_veh_hrs_delay * 20

    s = {
        "road": road,
        "color": all_data[tti_key]["color"],
        "desc": all_data[tti_key]["desc"],
        "distance_mi": params["distance_mi"],
        "freeflow_min": params["freeflow_min"],
        "peak_delay_hour": peak_delay_hour,
        "peak_delay_avg": round(peak_delay_avg, 1),
        "peak_delay_max": round(peak_delay_max, 1),
        "peak_tti_hour": peak_tti_hour,
        "peak_tti_avg": round(peak_tti_avg, 2),
        "peak_tti_max": round(peak_tti_max, 2),
        "per_commuter_avg": round(per_commuter_min_avg, 1),
        "per_commuter_worst": round(per_commuter_min_max, 1),
        "actual_min_avg": round(actual_min_avg, 1),
        "actual_min_worst": round(actual_min_worst, 1),
        "daily_avg_delay": round(daily_avg, 0),
        "daily_worst_delay": round(daily_worst, 0),
        "annual_veh_hrs": round(annual_veh_hrs_delay, 0),
        "annual_cost": round(annual_cost, 0),
    }
    summary.append(s)

    print(f"\n{road} ({s['desc']})")
    print(f"  Peak hour: {peak_delay_hour}:00 | TTI avg={peak_tti_avg:.2f} max={peak_tti_max:.2f}")
    print(f"  Delay: avg={peak_delay_avg:.0f} veh-hrs, max={peak_delay_max:.0f} veh-hrs")
    print(f"  Per commuter: avg +{per_commuter_min_avg:.1f} min, worst +{per_commuter_min_max:.1f} min")
    print(f"  Free-flow: {params['freeflow_min']} min → actual avg: {actual_min_avg:.0f} min, worst: {actual_min_worst:.0f} min")
    print(f"  Daily total delay: avg={daily_avg:.0f}, worst={daily_worst:.0f} veh-hrs")
    print(f"  Annual cost: ${annual_cost:,.0f} (at $20/hr VOT)")

# ── Corridor-level rollups ───────────────────────────────────────────
print("\n" + "="*60)
corr_a_daily = sum(s["daily_avg_delay"] for s in summary if "I-15" in s["road"])
corr_b_daily = sum(s["daily_avg_delay"] for s in summary if "SR-201" in s["road"])
corr_a_annual = sum(s["annual_cost"] for s in summary if "I-15" in s["road"])
corr_b_annual = sum(s["annual_cost"] for s in summary if "SR-201" in s["road"])
total_annual = corr_a_annual + corr_b_annual

print(f"Corridor A (I-15): {corr_a_daily:,.0f} veh-hrs/day, ${corr_a_annual:,.0f}/yr cost")
print(f"Corridor B (SR-201): {corr_b_daily:,.0f} veh-hrs/day, ${corr_b_annual:,.0f}/yr cost")
print(f"TOTAL: ${total_annual:,.0f}/yr in wasted commuter time")

# ── Build hourly profiles for charts ─────────────────────────────────

chart_profiles = {}
for key, data in all_data.items():
    if data["metric"] == "Delay":
        hours = list(range(24))
        avgs = [round(data["hourly"].get(h, {}).get("avg", 0), 1) for h in hours]
        maxes = [round(data["hourly"].get(h, {}).get("max", 0), 1) for h in hours]
        chart_profiles[data["road"]] = {
            "avg": avgs,
            "max": maxes,
            "color": data["color"],
        }

# ── Build HTML ───────────────────────────────────────────────────────

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Analysis 2.2b: Congestion Cost & Reliability | rydlnk</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0f172a; color: #e2e8f0; line-height: 1.6; }
  .header { background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); padding: 2rem; border-bottom: 2px solid #ef4444; }
  .header h1 { font-size: 1.8rem; color: #f87171; }
  .header .subtitle { color: #94a3b8; margin-top: 0.25rem; }
  .container { max-width: 1200px; margin: 0 auto; padding: 1.5rem; }
  .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin: 1.5rem 0; }
  .kpi { background: #1e293b; border-radius: 12px; padding: 1.25rem; border: 1px solid #334155; text-align: center; }
  .kpi .value { font-size: 1.8rem; font-weight: 700; color: #f87171; }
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
  .insight.red { background: #451a1a; border-left-color: #ef4444; }
  .insight.red strong { color: #f87171; }
  table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
  th { background: #334155; color: #cbd5e1; padding: 0.6rem 0.5rem; text-align: center; }
  th:first-child { text-align: left; }
  td { padding: 0.5rem 0.5rem; border-bottom: 1px solid #1e293b; text-align: center; }
  td:first-child { text-align: left; font-weight: 600; }
  .worst { color: #f87171; font-weight: 700; }
  @media (max-width: 768px) { .chart-row { grid-template-columns: 1fr; } }
</style>
</head>
<body>

<div class="header">
  <div class="container">
    <h1>Analysis 2.2b: Congestion Cost & Travel Time Reliability</h1>
    <div class="subtitle">UDOT PeMS detector data | Jan-Feb 2026 weekdays | I-15 (Pt of Mountain) + SR-201 (WVC)</div>
  </div>
</div>

<div class="container">
"""

# KPIs
i15s = next(s for s in summary if s["road"] == "I-15 Southbound")
sr201w = next(s for s in summary if s["road"] == "SR-201 Westbound")

html += f"""
<div class="kpi-grid">
  <div class="kpi">
    <div class="value">{i15s['peak_tti_max']:.1f}x</div>
    <div class="label">Worst TTI — I-15 South</div>
    <div class="detail">PM commute takes {i15s['peak_tti_max']:.0%} of free-flow time on worst days</div>
  </div>
  <div class="kpi">
    <div class="value">{sr201w['peak_tti_max']:.1f}x</div>
    <div class="label">Worst TTI — SR-201 West</div>
    <div class="detail">WVC return commute: {sr201w['actual_min_worst']:.0f} min vs {sr201w['freeflow_min']} min free-flow</div>
  </div>
  <div class="kpi">
    <div class="value">{corr_a_daily + corr_b_daily:,.0f}</div>
    <div class="label">Vehicle-Hours Wasted/Day</div>
    <div class="detail">Both corridors combined, avg weekday</div>
  </div>
  <div class="kpi">
    <div class="value">${total_annual:,.0f}</div>
    <div class="label">Annual Congestion Cost</div>
    <div class="detail">At $20/hr USDOT value of time</div>
  </div>
</div>

<div class="insight red">
  <strong>The commute home is the worst part.</strong> I-15 Southbound through Point of the Mountain
  averages <strong>{i15s['peak_delay_avg']:,.0f} vehicle-hours of delay at {i15s['peak_delay_hour']}:00</strong> every weekday,
  peaking at {i15s['peak_delay_max']:,.0f} on the worst days. SR-201 Westbound (SLC → WVC return) adds another
  {sr201w['peak_delay_avg']:,.0f} veh-hrs at {sr201w['peak_delay_hour']}:00. These commuters are rydlnk's core market —
  people stuck in traffic who would pay for a predictable, shared ride.
</div>
"""

# Summary table
html += """
<div class="section">
  <h2>Congestion Summary by Direction</h2>
  <table>
    <thead>
      <tr>
        <th>Road / Direction</th>
        <th>Distance</th>
        <th>Free-Flow</th>
        <th>Peak Hour</th>
        <th>Avg TTI</th>
        <th>Worst TTI</th>
        <th>Avg Delay<br>(veh-hrs)</th>
        <th>Worst Delay<br>(veh-hrs)</th>
        <th>Per Commuter<br>(avg / worst)</th>
        <th>Daily Total</th>
      </tr>
    </thead>
    <tbody>
"""

for s in summary:
    html += f"""      <tr>
        <td style="color:{s['color']}">{s['road']}<br><span style="font-size:0.7rem;color:#94a3b8;">{s['desc']}</span></td>
        <td>{s['distance_mi']} mi</td>
        <td>{s['freeflow_min']} min</td>
        <td>{s['peak_delay_hour']}:00</td>
        <td>{s['peak_tti_avg']:.2f}</td>
        <td class="worst">{s['peak_tti_max']:.2f}</td>
        <td>{s['peak_delay_avg']:,.0f}</td>
        <td class="worst">{s['peak_delay_max']:,.0f}</td>
        <td>+{s['per_commuter_avg']:.0f} / +{s['per_commuter_worst']:.0f} min</td>
        <td>{s['daily_avg_delay']:,.0f}</td>
      </tr>
"""

html += f"""      <tr style="border-top:2px solid #334155; font-weight:700;">
        <td>Corridor A Total (I-15)</td><td colspan="8"></td><td>{corr_a_daily:,.0f}</td>
      </tr>
      <tr style="font-weight:700;">
        <td>Corridor B Total (SR-201)</td><td colspan="8"></td><td>{corr_b_daily:,.0f}</td>
      </tr>
    </tbody>
  </table>
  <p style="font-size:0.75rem; color:#94a3b8; margin-top:0.5rem;">
    Source: UDOT PeMS, Jan 2-Feb 28 2026, weekdays only. TTI = Travel Time Index (1.0 = free-flow). Delay measured vs 60 mph threshold.
    Per-commuter estimates assume ~8,000 veh/hr (I-15) and ~4,500 veh/hr (SR-201) during peak.
  </p>
</div>
"""

# Hourly delay charts
html += """
<div class="chart-row">
  <div class="chart-box">
    <h3>Corridor A: I-15 Hourly Delay (veh-hours)</h3>
    <canvas id="i15Chart"></canvas>
  </div>
  <div class="chart-box">
    <h3>Corridor B: SR-201 Hourly Delay (veh-hours)</h3>
    <canvas id="sr201Chart"></canvas>
  </div>
</div>

<div class="chart-row">
  <div class="chart-box full">
    <h3>All Corridors — Peak Hour Delay Comparison</h3>
    <canvas id="compareChart" height="70"></canvas>
  </div>
</div>
"""

# What this means for rydlnk
html += f"""
<div class="section">
  <h2>What This Means for rydlnk</h2>
</div>

<div class="insight">
  <strong>Congestion validates the matching windows.</strong> I-15 delay peaks at 4-6 PM (southbound return)
  and 7-8 AM (northbound commute). SR-201 peaks at 7-8 AM (eastbound to SLC) and 4-6 PM (westbound return).
  rydlnk's algorithm should schedule rides for <strong>6:30-8:30 AM</strong> and <strong>3:30-6:00 PM</strong>
  to capture maximum congestion pain.
</div>

<div class="insight">
  <strong>The reliability argument.</strong> On an average day, I-15 through Point of the Mountain adds
  ~{i15s['per_commuter_avg']:.0f} minutes to a commuter's drive. But on the <strong>worst 10% of days</strong>,
  it adds {i15s['per_commuter_worst']:.0f}+ minutes. This unpredictability is what drives commuters to seek
  alternatives — rydlnk offers a <em>predictable, scheduled</em> departure time that removes the uncertainty.
</div>

<div class="insight">
  <strong>Annual congestion cost: ${total_annual:,.0f}.</strong> At the USDOT standard value of time ($20/hr),
  the congestion on just these two corridors costs commuters ${total_annual:,.0f} per year in lost time.
  Even capturing 1% of this wasted time through shared rides represents a ${total_annual * 0.01:,.0f}/yr
  value proposition.
</div>
"""

# Charts JS
hour_labels = json.dumps([f"{h}:00" for h in range(24)])

html += f"""
</div>

<script>
const hourLabels = {hour_labels};

// I-15 Chart
new Chart(document.getElementById('i15Chart'), {{
  type: 'line',
  data: {{
    labels: hourLabels,
    datasets: [
      {{
        label: 'NB avg (→SLC)',
        data: {json.dumps(chart_profiles['I-15 Northbound']['avg'])},
        borderColor: '#3b82f6',
        backgroundColor: '#3b82f620',
        fill: true, tension: 0.3, pointRadius: 2, borderWidth: 2,
      }},
      {{
        label: 'SB avg (→Lehi)',
        data: {json.dumps(chart_profiles['I-15 Southbound']['avg'])},
        borderColor: '#60a5fa',
        backgroundColor: '#60a5fa20',
        fill: true, tension: 0.3, pointRadius: 2, borderWidth: 2,
      }},
      {{
        label: 'SB worst day',
        data: {json.dumps(chart_profiles['I-15 Southbound']['max'])},
        borderColor: '#ef4444',
        borderDash: [5,5], pointRadius: 0, borderWidth: 1,
      }},
    ]
  }},
  options: {{
    responsive: true,
    plugins: {{ legend: {{ labels: {{ color: '#94a3b8' }} }} }},
    scales: {{
      x: {{ ticks: {{ color: '#64748b', maxTicksLimit: 12 }}, grid: {{ color: '#1e293b' }} }},
      y: {{ title: {{ display: true, text: 'Delay (Veh-Hours)', color: '#94a3b8' }}, ticks: {{ color: '#64748b' }}, grid: {{ color: '#1e293b' }} }}
    }}
  }}
}});

// SR-201 Chart
new Chart(document.getElementById('sr201Chart'), {{
  type: 'line',
  data: {{
    labels: hourLabels,
    datasets: [
      {{
        label: 'EB avg (→SLC)',
        data: {json.dumps(chart_profiles['SR-201 Eastbound']['avg'])},
        borderColor: '#f59e0b',
        backgroundColor: '#f59e0b20',
        fill: true, tension: 0.3, pointRadius: 2, borderWidth: 2,
      }},
      {{
        label: 'WB avg (→WVC)',
        data: {json.dumps(chart_profiles['SR-201 Westbound']['avg'])},
        borderColor: '#fb923c',
        backgroundColor: '#fb923c20',
        fill: true, tension: 0.3, pointRadius: 2, borderWidth: 2,
      }},
      {{
        label: 'EB worst day',
        data: {json.dumps(chart_profiles['SR-201 Eastbound']['max'])},
        borderColor: '#ef4444',
        borderDash: [5,5], pointRadius: 0, borderWidth: 1,
      }},
    ]
  }},
  options: {{
    responsive: true,
    plugins: {{ legend: {{ labels: {{ color: '#94a3b8' }} }} }},
    scales: {{
      x: {{ ticks: {{ color: '#64748b', maxTicksLimit: 12 }}, grid: {{ color: '#1e293b' }} }},
      y: {{ title: {{ display: true, text: 'Delay (Veh-Hours)', color: '#94a3b8' }}, ticks: {{ color: '#64748b' }}, grid: {{ color: '#1e293b' }} }}
    }}
  }}
}});

// Comparison bar
new Chart(document.getElementById('compareChart'), {{
  type: 'bar',
  data: {{
    labels: {json.dumps([s['road'] for s in summary])},
    datasets: [
      {{
        label: 'Avg Peak Delay (veh-hrs)',
        data: {json.dumps([s['peak_delay_avg'] for s in summary])},
        backgroundColor: {json.dumps([s['color'] for s in summary])},
        borderRadius: 6,
      }},
      {{
        label: 'Worst Peak Delay (veh-hrs)',
        data: {json.dumps([s['peak_delay_max'] for s in summary])},
        backgroundColor: {json.dumps([s['color'] + '40' for s in summary])},
        borderColor: {json.dumps([s['color'] for s in summary])},
        borderWidth: 1,
        borderRadius: 6,
      }},
    ]
  }},
  options: {{
    responsive: true,
    plugins: {{ legend: {{ labels: {{ color: '#94a3b8' }} }} }},
    scales: {{
      x: {{ ticks: {{ color: '#cbd5e1' }}, grid: {{ display: false }} }},
      y: {{ title: {{ display: true, text: 'Vehicle-Hours of Delay', color: '#94a3b8' }}, ticks: {{ color: '#64748b' }}, grid: {{ color: '#1e293b' }} }}
    }}
  }}
}});
</script>

<div class="container" style="padding-bottom:3rem;">
  <p style="color:#64748b; font-size:0.75rem; margin-top:1rem;">
    Source: UDOT PeMS (Performance Measurement System), Jan-Feb 2026 weekdays. I-15 MP 270-290 (Point of the Mountain).
    SR-201 MP 3.19-16.66 (West Valley City corridor). Value of time at USDOT standard $20/hr. | rydlnk LLC
  </p>
</div>

</body>
</html>
"""

with open(DATA_DIR / "analysis_2_2b_pems_congestion.html", "w") as f:
    f.write(html)

print(f"\nReport: {DATA_DIR / 'analysis_2_2b_pems_congestion.html'}")
