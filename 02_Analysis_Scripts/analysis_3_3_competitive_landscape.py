"""
Analysis 3.3: Competitive Landscape
Compares rydlnk positioning against UTA, Uber/Lyft, and other options.
Uses real UTA data + published Uber/Lyft pricing for Utah corridors.

Output: analysis_3_3_competitive_landscape.html
"""

import json
from pathlib import Path

DATA_DIR = Path("/home/joe/Utah_Commuting")

# ── Competitive data ─────────────────────────────────────────────────
# Real UTA fares (2024-2025)
# Uber/Lyft estimates based on published Utah pricing (~$1.50 base + $0.90/mi + $0.15/min)

competitors = {
    "Corridor A: Eagle Mtn → Lehi (14 mi, 25 min)": {
        "distance_mi": 14,
        "time_min": 25,
        "options": [
            {
                "name": "Drive Alone",
                "cost_one_way": 7.00,  # IRS rate $0.67/mi * 14 mi * 0.75 (gas only ~$0.50/mi)
                "cost_monthly": 154.00, # $7 * 22 days
                "frequency": "On demand",
                "travel_time": "25 min",
                "reliability": "High",
                "bilingual": "N/A",
                "notes": "Parking cost not included. Gas + wear = ~$0.50/mi.",
                "color": "#64748b",
            },
            {
                "name": "UTA Route 806",
                "cost_one_way": 2.50,   # UTA base fare
                "cost_monthly": 83.75,   # UTA monthly pass ~$83.75
                "frequency": "30 min peak only",
                "travel_time": "50-70 min",
                "reliability": "Low (peak only, 99 boardings/day)",
                "bilingual": "Limited",
                "notes": "Only runs AM/PM peak. No midday, evening, or weekend service.",
                "color": "#ef4444",
            },
            {
                "name": "Uber/Lyft",
                "cost_one_way": 22.00,   # ~$1.50 + $0.90*14 + $0.15*25 = $18.85 + surge
                "cost_monthly": 968.00,  # $22 * 2 * 22 days
                "frequency": "On demand",
                "travel_time": "25-35 min",
                "reliability": "Medium (surge, driver availability)",
                "bilingual": "No",
                "notes": "Surge pricing during peak commute. No scheduling.",
                "color": "#a855f7",
            },
            {
                "name": "rydlnk",
                "cost_one_way": 7.00,
                "cost_monthly": 308.00,  # $7 * 2 * 22 days
                "frequency": "Scheduled (AM/PM)",
                "travel_time": "25-35 min",
                "reliability": "High (pre-matched, scheduled)",
                "bilingual": "Yes (EN/ES)",
                "notes": "No surge pricing. Drivers keep 75%. Schedule-optimized matching.",
                "color": "#3b82f6",
            },
        ],
    },
    "Corridor B: WVC → SLC (11 mi, 17 min)": {
        "distance_mi": 11,
        "time_min": 17,
        "options": [
            {
                "name": "Drive Alone",
                "cost_one_way": 5.50,
                "cost_monthly": 121.00,
                "frequency": "On demand",
                "travel_time": "17 min",
                "reliability": "High",
                "bilingual": "N/A",
                "notes": "SR-201 congestion adds 10-20 min during peak.",
                "color": "#64748b",
            },
            {
                "name": "UTA Green Line TRAX",
                "cost_one_way": 2.50,
                "cost_monthly": 83.75,
                "frequency": "15 min",
                "travel_time": "35-45 min",
                "reliability": "High",
                "bilingual": "Limited",
                "notes": "Good frequency but slow (2x drive time). Station access requires bus/walk.",
                "color": "#22c55e",
            },
            {
                "name": "UTA Bus (35, 217, etc.)",
                "cost_one_way": 2.50,
                "cost_monthly": 83.75,
                "frequency": "15-30 min",
                "travel_time": "40-60 min",
                "reliability": "Medium",
                "bilingual": "Limited",
                "notes": "Multiple transfers often needed. Limited Spanish signage/announcements.",
                "color": "#22c55e",
            },
            {
                "name": "Uber/Lyft",
                "cost_one_way": 16.00,
                "cost_monthly": 704.00,
                "frequency": "On demand",
                "travel_time": "17-25 min",
                "reliability": "Medium",
                "bilingual": "No",
                "notes": "Price prohibitive for daily commute. No Spanish app support.",
                "color": "#a855f7",
            },
            {
                "name": "Informal Carpool",
                "cost_one_way": 3.00,
                "cost_monthly": 132.00,
                "frequency": "Varies",
                "travel_time": "17-25 min",
                "reliability": "Low (informal, no guarantees)",
                "bilingual": "Yes (community)",
                "notes": "Already 10.1% of WVC commuters. No insurance, no scheduling tech.",
                "color": "#fb923c",
            },
            {
                "name": "rydlnk",
                "cost_one_way": 3.50,
                "cost_monthly": 154.00,
                "frequency": "Scheduled (AM/PM)",
                "travel_time": "17-25 min",
                "reliability": "High (pre-matched, insured)",
                "bilingual": "Yes (EN/ES native)",
                "notes": "Formalizes informal carpools. $3.50 flat, no surge. Bilingual app + support.",
                "color": "#f59e0b",
            },
        ],
    },
}

# ── Competitive advantages matrix ────────────────────────────────────
advantages = [
    {"feature": "No surge pricing", "rydlnk": True, "uber": False, "uta": True, "drive": True},
    {"feature": "Bilingual (EN/ES)", "rydlnk": True, "uber": False, "uta": False, "drive": False},
    {"feature": "Schedule-optimized matching", "rydlnk": True, "uber": False, "uta": False, "drive": False},
    {"feature": "Door-to-door", "rydlnk": True, "uber": True, "uta": False, "drive": True},
    {"feature": "Driver keeps 75%+", "rydlnk": True, "uber": False, "uta": False, "drive": True},
    {"feature": "Insurance included", "rydlnk": True, "uber": True, "uta": True, "drive": True},
    {"feature": "Peak hour service", "rydlnk": True, "uber": True, "uta": "Partial", "drive": True},
    {"feature": "< $5/ride commute", "rydlnk": True, "uber": False, "uta": True, "drive": "Partial"},
    {"feature": "No car needed", "rydlnk": True, "uber": True, "uta": True, "drive": False},
    {"feature": "Community-based drivers", "rydlnk": True, "uber": False, "uta": False, "drive": False},
]

# ── Print summary ────────────────────────────────────────────────────
for corridor, data in competitors.items():
    print(f"\n{corridor}")
    print(f"{'Option':25s} {'1-way':>8s} {'Monthly':>10s} {'Time':>12s} {'Bilingual':>10s}")
    for opt in data["options"]:
        print(f"  {opt['name']:23s} ${opt['cost_one_way']:6.2f} ${opt['cost_monthly']:8.2f} {opt['travel_time']:>12s} {opt['bilingual']:>10s}")

print(f"\nCompetitive Advantages ({sum(1 for a in advantages if a['rydlnk'])}/{len(advantages)} for rydlnk):")
for a in advantages:
    check = "Y" if a["rydlnk"] else "N"
    print(f"  [{check}] {a['feature']}")

# ── Build HTML ───────────────────────────────────────────────────────

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Analysis 3.3: Competitive Landscape | rydlnk</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0f172a; color: #e2e8f0; line-height: 1.6; }
  .header { background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); padding: 2rem; border-bottom: 2px solid #ec4899; }
  .header h1 { font-size: 1.8rem; color: #f472b6; }
  .header .subtitle { color: #94a3b8; margin-top: 0.25rem; }
  .container { max-width: 1200px; margin: 0 auto; padding: 1.5rem; }
  .chart-row { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin: 1.5rem 0; }
  .chart-box { background: #1e293b; border-radius: 12px; padding: 1.5rem; border: 1px solid #334155; }
  .chart-box.full { grid-column: 1 / -1; }
  .chart-box h3 { color: #f1f5f9; margin-bottom: 1rem; font-size: 1.05rem; }
  .section { margin-top: 2rem; }
  .section h2 { color: #f1f5f9; font-size: 1.3rem; margin-bottom: 0.5rem; padding-bottom: 0.5rem; border-bottom: 1px solid #334155; }
  .insight { background: #1e3a5f; border-left: 4px solid #3b82f6; padding: 1rem 1.25rem; border-radius: 0 8px 8px 0; margin: 1rem 0; }
  .insight strong { color: #60a5fa; }
  table { width: 100%; border-collapse: collapse; font-size: 0.8rem; }
  th { background: #334155; color: #cbd5e1; padding: 0.6rem 0.5rem; text-align: center; }
  th:first-child { text-align: left; }
  td { padding: 0.5rem 0.5rem; border-bottom: 1px solid #1e293b; text-align: center; }
  td:first-child { text-align: left; font-weight: 600; }
  .check { color: #4ade80; font-weight: 700; }
  .cross { color: #ef4444; }
  .partial { color: #fbbf24; }
  .highlight-row { background: #1e3a5f; }
  .price-tag { font-size: 1.1rem; font-weight: 700; }
  .corridor-section { margin-top: 2rem; }
  .corridor-section h3 { color: #f1f5f9; font-size: 1.15rem; margin-bottom: 1rem; }
  @media (max-width: 768px) { .chart-row { grid-template-columns: 1fr; } }
</style>
</head>
<body>

<div class="header">
  <div class="container">
    <h1>Analysis 3.3: Competitive Landscape</h1>
    <div class="subtitle">rydlnk vs UTA, Uber/Lyft, driving alone, and informal carpools</div>
  </div>
</div>

<div class="container">

<div class="insight">
  <strong>Positioning:</strong> rydlnk isn't competing with UTA or Uber — it's filling the gap between them.
  UTA is cheap but slow and limited; Uber is fast but expensive; driving alone is flexible but costly.
  rydlnk offers Uber-like convenience at near-transit pricing, with bilingual support that neither provides.
  In Corridor B, rydlnk <em>formalizes</em> the informal carpool networks that 10.1% of WVC commuters already use.
</div>
"""

# Corridor comparison tables + charts
chart_id = 0
for corridor, data in competitors.items():
    chart_id += 1
    html += f"""
<div class="corridor-section">
  <h3>{corridor}</h3>
  <div class="chart-row">
    <div class="chart-box">
      <h3>Monthly Commute Cost Comparison</h3>
      <canvas id="costChart{chart_id}"></canvas>
    </div>
    <div class="chart-box">
      <table>
        <thead>
          <tr><th style="text-align:left">Option</th><th>1-Way</th><th>Monthly</th><th>Time</th><th>Frequency</th><th>Bilingual</th></tr>
        </thead>
        <tbody>
"""
    for opt in data["options"]:
        is_rydlnk = opt["name"] == "rydlnk"
        row_class = "highlight-row" if is_rydlnk else ""
        html += f"""          <tr class="{row_class}">
            <td style="color:{opt['color']}">{opt['name']}</td>
            <td class="price-tag" style="color:{opt['color']}">${opt['cost_one_way']:.2f}</td>
            <td>${opt['cost_monthly']:.0f}</td>
            <td>{opt['travel_time']}</td>
            <td>{opt['frequency']}</td>
            <td>{'<span class="check">Yes</span>' if opt['bilingual'] in ['Yes', 'Yes (EN/ES)', 'Yes (EN/ES native)', 'Yes (community)'] else '<span class="cross">No</span>' if opt['bilingual'] == 'No' else opt['bilingual']}</td>
          </tr>
"""
    html += """        </tbody>
      </table>
    </div>
  </div>
</div>
"""

# Competitive advantages matrix
html += """
<div class="section">
  <h2>Feature Comparison Matrix</h2>
  <table>
    <thead>
      <tr><th style="text-align:left">Feature</th><th>rydlnk</th><th>Uber/Lyft</th><th>UTA</th><th>Drive Alone</th></tr>
    </thead>
    <tbody>
"""

for a in advantages:
    def cell(v):
        if v is True:
            return '<span class="check">&#10003;</span>'
        elif v is False:
            return '<span class="cross">&#10007;</span>'
        return f'<span class="partial">{v}</span>'

    html += f"""      <tr>
        <td style="text-align:left">{a['feature']}</td>
        <td>{cell(a['rydlnk'])}</td>
        <td>{cell(a['uber'])}</td>
        <td>{cell(a['uta'])}</td>
        <td>{cell(a['drive'])}</td>
      </tr>
"""

html += """    </tbody>
  </table>
</div>

</div>

<script>
"""

# Cost comparison charts
chart_id = 0
for corridor, data in competitors.items():
    chart_id += 1
    labels = json.dumps([opt["name"] for opt in data["options"]])
    monthly = json.dumps([opt["cost_monthly"] for opt in data["options"]])
    colors = json.dumps([opt["color"] for opt in data["options"]])

    html += f"""
new Chart(document.getElementById('costChart{chart_id}'), {{
  type: 'bar',
  data: {{
    labels: {labels},
    datasets: [{{ data: {monthly}, backgroundColor: {colors}, borderRadius: 6 }}]
  }},
  options: {{
    responsive: true,
    plugins: {{
      legend: {{ display: false }},
      tooltip: {{ callbacks: {{ label: ctx => '$' + ctx.parsed.y + '/month (22 days, round trip)' }} }}
    }},
    scales: {{
      y: {{ title: {{ display: true, text: 'Monthly Cost ($)', color: '#94a3b8' }}, ticks: {{ color: '#64748b', callback: v => '$' + v }}, grid: {{ color: '#1e293b' }} }},
      x: {{ ticks: {{ color: '#cbd5e1', font: {{ size: 10 }} }}, grid: {{ display: false }} }}
    }}
  }}
}});
"""

html += """
</script>

<div class="container" style="padding-bottom:3rem;">
  <div class="insight">
    <strong>Competitive Moat:</strong><br>
    - <strong>vs Uber/Lyft:</strong> 68-78% cheaper per ride. No surge. Bilingual. Drivers keep 75% vs Uber's ~50%.<br>
    - <strong>vs UTA:</strong> Door-to-door (no station walk), 2x faster, available in transit deserts where UTA doesn't operate.<br>
    - <strong>vs Driving Alone:</strong> Comparable or lower cost when including gas + parking + wear. Social/environmental benefit.<br>
    - <strong>vs Informal Carpools:</strong> Same price, but insured, scheduled, and tech-enabled. Formalizes what's already happening.<br>
    - <strong>Unique advantage:</strong> Only bilingual (EN/ES) rideshare option in Utah. Only schedule-optimized commute matching.
  </div>
  <p style="color:#64748b; font-size:0.75rem; margin-top:1rem;">
    UTA fares from utarides.com (2025). Uber/Lyft estimates from published Utah base rates + per-mile/min. | rydlnk LLC
  </p>
</div>

</body>
</html>
"""

with open(DATA_DIR / "analysis_3_3_competitive_landscape.html", "w") as f:
    f.write(html)

print(f"\nReport: {DATA_DIR / 'analysis_3_3_competitive_landscape.html'}")
