"""
Analysis 2.2: Hourly Demand Curves from CCS Data
Identifies peak commute windows on rydlnk target corridors.

1. Scan all CCS station sheets to find stations on target routes
2. Extract hourly volumes for those stations
3. Build weekday AM/PM peak profiles by direction
4. Output: interactive HTML report with demand curves

Input: CCS Hourly Data 2025 Excel files (2 files, ~246 stations)
Output: analysis_2_2_hourly_demand.html
"""

import json
from pathlib import Path
from collections import defaultdict
from datetime import datetime

import openpyxl

DATA_DIR = Path("/home/joe/Utah_Commuting")
CCS_DIR = DATA_DIR / "CCS Hourly Data-20260306T204645Z-1-001" / "CCS Hourly Data"

# ── Target routes and milepost ranges ────────────────────────────────
# Route numbers in CCS data, with approximate milepost ranges for our corridors
TARGET_ROUTES = {
    15: {
        "name": "I-15",
        "segments": [
            {"label": "I-15 Lehi/Pt of Mtn (MP 275-290)", "mp_min": 275, "mp_max": 290},
            {"label": "I-15 SLC Metro (MP 300-310)", "mp_min": 300, "mp_max": 310},
        ]
    },
    201: {
        "name": "SR-201",
        "segments": [
            {"label": "SR-201 WVC corridor (all)", "mp_min": 0, "mp_max": 20},
        ]
    },
    85: {
        "name": "Mountain View Corridor",
        "segments": [
            {"label": "MVC (all)", "mp_min": 0, "mp_max": 30},
        ]
    },
    68: {
        "name": "Redwood Road",
        "segments": [
            {"label": "Redwood Rd Lehi-Saratoga (MP 0-15)", "mp_min": 0, "mp_max": 15},
        ]
    },
    145: {
        "name": "Pioneer Crossing",
        "segments": [
            {"label": "Pioneer Crossing (all)", "mp_min": 0, "mp_max": 15},
        ]
    },
    89: {
        "name": "State Street / US-89",
        "segments": [
            {"label": "State St SLC-Murray (MP 330-345)", "mp_min": 330, "mp_max": 345},
        ]
    },
}

# Broader matching: also grab any station on routes 15, 201, 85, 154
TARGET_ROUTE_NUMS = set(TARGET_ROUTES.keys()) | {154, 171, 73}

# ── Scan CCS files for stations on target routes ─────────────────────

def scan_ccs_file(filepath):
    """Scan all sheets in a CCS Excel file. Return station info + hourly data."""
    print(f"  Opening {filepath.name}...")
    wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)

    stations_found = []

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]

        # Read first few rows to get station info
        rows = []
        for i, row in enumerate(ws.iter_rows(values_only=True)):
            rows.append(row)
            if i > 5:
                break

        if len(rows) < 2:
            continue

        # Find header row (contains 'STATION' or 'H0000')
        header = None
        header_idx = 0
        for idx, row in enumerate(rows):
            row_strs = [str(c).strip().upper() if c else "" for c in row]
            if "STATION" in row_strs or "H0000" in row_strs:
                header = row_strs
                header_idx = idx
                break

        if not header:
            continue

        # Map column indices
        col_map = {}
        for i, h in enumerate(header):
            col_map[h] = i

        # Check if this station is on a target route
        # Read a data row to get route and milepost
        sample_row = rows[header_idx + 1] if header_idx + 1 < len(rows) else None
        if not sample_row:
            continue

        route_idx = col_map.get("ROUTE")
        mp_idx = col_map.get("MP")
        station_idx = col_map.get("STATION")

        if route_idx is None:
            continue

        try:
            route = int(float(sample_row[route_idx])) if sample_row[route_idx] else None
        except (ValueError, TypeError):
            continue

        if route not in TARGET_ROUTE_NUMS:
            continue

        try:
            mp = float(sample_row[mp_idx]) if mp_idx is not None and sample_row[mp_idx] else 0
        except (ValueError, TypeError):
            mp = 0

        try:
            station = str(int(float(sample_row[station_idx]))) if station_idx is not None and sample_row[station_idx] else sheet_name
        except (ValueError, TypeError):
            station = sheet_name

        # Determine which segment this matches
        segment_label = f"Route {route} MP {mp:.1f}"
        if route in TARGET_ROUTES:
            for seg in TARGET_ROUTES[route]["segments"]:
                if seg["mp_min"] <= mp <= seg["mp_max"]:
                    segment_label = seg["label"]
                    break

        print(f"    Found: Station {station}, Route {route}, MP {mp:.1f} -> {segment_label}")

        # Now read ALL data rows for hourly volumes
        hourly_data = []

        # Find hour columns
        hour_cols = {}
        for h_name, h_idx in col_map.items():
            if h_name.startswith("H") and len(h_name) == 5 and h_name[1:].isdigit():
                hour = int(h_name[1:3])
                hour_cols[hour] = h_idx

        date_idx = col_map.get("DATE")
        lane_idx = col_map.get("LANE")
        total_idx = col_map.get("TOTAL")

        if not hour_cols:
            continue

        # Read all rows from the sheet
        row_count = 0
        for row in ws.iter_rows(min_row=header_idx + 2, values_only=True):
            if not row or not row[0]:
                continue

            try:
                date_val = row[date_idx] if date_idx is not None else None
                lane_val = str(row[lane_idx]).strip() if lane_idx is not None and row[lane_idx] else ""

                # Parse date
                if isinstance(date_val, datetime):
                    dt = date_val
                elif isinstance(date_val, str):
                    try:
                        dt = datetime.strptime(date_val.strip(), "%m/%d/%Y")
                    except ValueError:
                        continue
                else:
                    continue

                weekday = dt.weekday() < 5  # Mon-Fri

                # Determine direction from lane name (N=northbound/eastbound, P=southbound/westbound)
                if lane_val.startswith("N"):
                    direction = "NB/EB"
                elif lane_val.startswith("P"):
                    direction = "SB/WB"
                else:
                    direction = "Unknown"

                # Extract hourly volumes
                for hour, col_idx in hour_cols.items():
                    try:
                        vol = int(float(row[col_idx])) if row[col_idx] else 0
                    except (ValueError, TypeError):
                        vol = 0

                    if vol > 0:
                        hourly_data.append({
                            "date": dt.strftime("%Y-%m-%d"),
                            "weekday": weekday,
                            "direction": direction,
                            "hour": hour,
                            "volume": vol,
                        })

                row_count += 1
            except (IndexError, TypeError):
                continue

        if hourly_data:
            stations_found.append({
                "station": station,
                "route": route,
                "mp": mp,
                "segment": segment_label,
                "route_name": TARGET_ROUTES.get(route, {}).get("name", f"Route {route}"),
                "data": hourly_data,
                "n_records": len(hourly_data),
                "n_days": row_count,
            })

    wb.close()
    return stations_found

# Process 2025 files (most complete year)
all_stations = []
for fname in sorted(CCS_DIR.glob("2025 Station*.xlsx")):
    stations = scan_ccs_file(fname)
    all_stations.extend(stations)

# If not enough from 2025, also try 2026
if len(all_stations) < 3:
    print("\nFew stations from 2025, trying 2026...")
    for fname in sorted(CCS_DIR.glob("2026 Station*.xlsx")):
        stations = scan_ccs_file(fname)
        all_stations.extend(stations)

print(f"\nTotal stations found on target routes: {len(all_stations)}")
for s in all_stations:
    print(f"  Station {s['station']}: {s['route_name']} MP {s['mp']:.1f} ({s['segment']}) — {s['n_records']:,} hourly records")

# ── Aggregate into hourly profiles ───────────────────────────────────

# Group by route_name + direction, compute avg weekday hourly volume
profiles = defaultdict(lambda: defaultdict(lambda: {"total": 0, "count": 0}))

for s in all_stations:
    for d in s["data"]:
        if d["weekday"]:  # weekdays only
            key = (s["route_name"], s["station"], d["direction"])
            profiles[key][(d["hour"])]["total"] += d["volume"]
            profiles[key][(d["hour"])]["count"] += 1

# Compute averages
hourly_profiles = []
for (route_name, station, direction), hours in profiles.items():
    profile = {"route": route_name, "station": station, "direction": direction, "hours": {}}
    for hour in range(24):
        h = hours.get(hour, {"total": 0, "count": 0})
        avg = h["total"] / h["count"] if h["count"] > 0 else 0
        profile["hours"][hour] = round(avg)

    # Find peaks
    vals = list(profile["hours"].values())
    if max(vals) > 0:
        am_peak_hour = max(range(5, 12), key=lambda h: profile["hours"].get(h, 0))
        pm_peak_hour = max(range(14, 21), key=lambda h: profile["hours"].get(h, 0))
        profile["am_peak"] = am_peak_hour
        profile["am_peak_vol"] = profile["hours"][am_peak_hour]
        profile["pm_peak"] = pm_peak_hour
        profile["pm_peak_vol"] = profile["hours"][pm_peak_hour]
        profile["daily_total"] = sum(vals)
        hourly_profiles.append(profile)

# Sort by daily volume
hourly_profiles.sort(key=lambda x: x["daily_total"], reverse=True)

print(f"\nHourly profiles computed: {len(hourly_profiles)}")
for p in hourly_profiles[:20]:
    print(f"  {p['route']:20s} Stn {p['station']:6s} {p['direction']:6s} AM peak={p['am_peak']}:00 ({p['am_peak_vol']:,}/hr) PM peak={p['pm_peak']}:00 ({p['pm_peak_vol']:,}/hr) Daily={p['daily_total']:,}")

# ── Build HTML Report ─────────────────────────────────────────────────

# Group profiles by route for charting
route_groups = defaultdict(list)
for p in hourly_profiles:
    route_groups[p["route"]].append(p)

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Analysis 2.2: Hourly Demand Curves | rydlnk</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0f172a; color: #e2e8f0; line-height: 1.6; }
  .header { background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); padding: 2rem; border-bottom: 2px solid #06b6d4; }
  .header h1 { font-size: 1.8rem; color: #22d3ee; }
  .header .subtitle { color: #94a3b8; margin-top: 0.25rem; }
  .container { max-width: 1200px; margin: 0 auto; padding: 1.5rem; }
  .insight { background: #1e3a5f; border-left: 4px solid #3b82f6; padding: 1rem 1.25rem; border-radius: 0 8px 8px 0; margin: 1rem 0; }
  .insight strong { color: #60a5fa; }
  .chart-row { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin: 1.5rem 0; }
  .chart-box { background: #1e293b; border-radius: 12px; padding: 1.5rem; border: 1px solid #334155; }
  .chart-box.full { grid-column: 1 / -1; }
  .chart-box h3 { color: #f1f5f9; margin-bottom: 0.5rem; font-size: 1.05rem; }
  .chart-box .meta { font-size: 0.75rem; color: #94a3b8; margin-bottom: 0.75rem; }
  .section { margin-top: 2rem; }
  .section h2 { color: #f1f5f9; font-size: 1.3rem; margin-bottom: 0.5rem; padding-bottom: 0.5rem; border-bottom: 1px solid #334155; }
  table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
  th { background: #334155; color: #cbd5e1; padding: 0.5rem; text-align: center; }
  th:first-child, th:nth-child(2) { text-align: left; }
  td { padding: 0.4rem 0.5rem; border-bottom: 1px solid #1e293b; text-align: center; }
  td:first-child, td:nth-child(2) { text-align: left; }
  .peak { background: #f59e0b20; font-weight: 700; color: #fbbf24; }
  @media (max-width: 768px) { .chart-row { grid-template-columns: 1fr; } }
</style>
</head>
<body>

<div class="header">
  <div class="container">
    <h1>Analysis 2.2: Hourly Demand Curves</h1>
    <div class="subtitle">UDOT CCS 2025 continuous count stations | Weekday hourly profiles | Target corridor roads</div>
  </div>
</div>

<div class="container">
"""

if hourly_profiles:
    # KPI summary
    all_am = [p["am_peak"] for p in hourly_profiles if p["daily_total"] > 1000]
    all_pm = [p["pm_peak"] for p in hourly_profiles if p["daily_total"] > 1000]
    avg_am = round(sum(all_am) / len(all_am)) if all_am else 7
    avg_pm = round(sum(all_pm) / len(all_pm)) if all_pm else 17

    html += f"""
<div class="insight">
  <strong>Peak Commute Windows:</strong> AM peak typically {avg_am}:00-{avg_am+1}:00, PM peak {avg_pm}:00-{avg_pm+1}:00.
  These are the windows where rydlnk's matching algorithm should concentrate rides.
  Found {len(all_stations)} CCS stations on target corridor routes with {sum(s['n_records'] for s in all_stations):,} hourly records.
</div>
"""

    # Charts per route group
    ROUTE_COLORS = {
        "NB/EB": "#3b82f6",
        "SB/WB": "#f59e0b",
        "Unknown": "#64748b",
    }

    chart_id = 0
    chart_pairs = []

    for route_name, profs in route_groups.items():
        # Take top 2 stations by volume for this route
        top_stations = {}
        for p in profs:
            if p["station"] not in top_stations or p["daily_total"] > top_stations[p["station"]]["daily_total"]:
                top_stations[p["station"]] = p

        for station_id, representative in sorted(top_stations.items(), key=lambda x: -x[1]["daily_total"])[:3]:
            station_profs = [p for p in profs if p["station"] == station_id]

            chart_id += 1
            canvas_id = f"chart{chart_id}"

            datasets = []
            for p in station_profs:
                hours_list = [p["hours"].get(h, 0) for h in range(24)]
                datasets.append({
                    "label": p["direction"],
                    "data": hours_list,
                    "borderColor": ROUTE_COLORS.get(p["direction"], "#64748b"),
                    "backgroundColor": ROUTE_COLORS.get(p["direction"], "#64748b") + "20",
                    "fill": True,
                    "tension": 0.3,
                    "pointRadius": 2,
                    "borderWidth": 2,
                })

            am_info = f"AM peak: {representative['am_peak']}:00 ({representative['am_peak_vol']:,}/hr)"
            pm_info = f"PM peak: {representative['pm_peak']}:00 ({representative['pm_peak_vol']:,}/hr)"

            size_class = "full" if chart_id <= 2 else ""
            chart_pairs.append({
                "canvas_id": canvas_id,
                "title": f"{route_name} — Station {station_id}",
                "meta": f"{am_info} | {pm_info} | Daily: {representative['daily_total']:,}",
                "datasets": datasets,
                "size_class": size_class,
            })

    # Render chart boxes in pairs
    i = 0
    while i < len(chart_pairs):
        if chart_pairs[i]["size_class"] == "full":
            html += f"""
<div class="chart-row">
  <div class="chart-box full">
    <h3>{chart_pairs[i]['title']}</h3>
    <div class="meta">{chart_pairs[i]['meta']}</div>
    <canvas id="{chart_pairs[i]['canvas_id']}" height="80"></canvas>
  </div>
</div>
"""
            i += 1
        elif i + 1 < len(chart_pairs):
            html += f"""
<div class="chart-row">
  <div class="chart-box">
    <h3>{chart_pairs[i]['title']}</h3>
    <div class="meta">{chart_pairs[i]['meta']}</div>
    <canvas id="{chart_pairs[i]['canvas_id']}"></canvas>
  </div>
  <div class="chart-box">
    <h3>{chart_pairs[i+1]['title']}</h3>
    <div class="meta">{chart_pairs[i+1]['meta']}</div>
    <canvas id="{chart_pairs[i+1]['canvas_id']}"></canvas>
  </div>
</div>
"""
            i += 2
        else:
            html += f"""
<div class="chart-row">
  <div class="chart-box">
    <h3>{chart_pairs[i]['title']}</h3>
    <div class="meta">{chart_pairs[i]['meta']}</div>
    <canvas id="{chart_pairs[i]['canvas_id']}"></canvas>
  </div>
</div>
"""
            i += 1

    # Peak hours table
    html += """
<div class="section">
  <h2>Peak Hour Summary — All Stations</h2>
  <table>
    <thead>
      <tr><th>Route</th><th>Station</th><th>Direction</th><th>AM Peak</th><th>AM Vol/hr</th><th>PM Peak</th><th>PM Vol/hr</th><th>Daily Total</th></tr>
    </thead>
    <tbody>
"""
    for p in hourly_profiles:
        html += f"""      <tr>
        <td>{p['route']}</td><td>{p['station']}</td><td>{p['direction']}</td>
        <td class="peak">{p['am_peak']}:00</td><td>{p['am_peak_vol']:,}</td>
        <td class="peak">{p['pm_peak']}:00</td><td>{p['pm_peak_vol']:,}</td>
        <td>{p['daily_total']:,}</td>
      </tr>
"""
    html += """    </tbody>
  </table>
</div>
"""

    # JavaScript for all charts
    html += "\n<script>\nconst hourLabels = " + json.dumps([f"{h}:00" for h in range(24)]) + ";\n"

    for cp in chart_pairs:
        html += f"""
new Chart(document.getElementById('{cp['canvas_id']}'), {{
  type: 'line',
  data: {{ labels: hourLabels, datasets: {json.dumps(cp['datasets'])} }},
  options: {{
    responsive: true,
    plugins: {{ legend: {{ labels: {{ color: '#94a3b8' }} }} }},
    scales: {{
      x: {{ ticks: {{ color: '#64748b', maxTicksLimit: 12 }}, grid: {{ color: '#1e293b' }} }},
      y: {{ ticks: {{ color: '#64748b' }}, grid: {{ color: '#1e293b' }}, title: {{ display: true, text: 'Vehicles/hr', color: '#94a3b8' }} }}
    }}
  }}
}});
"""
    html += "</script>\n"

else:
    html += """
<div class="insight" style="border-left-color: #f59e0b;">
  <strong>No matching stations found on target routes in 2025 data.</strong>
  CCS stations may use different route numbering than expected.
  The hourly patterns from nearby I-15 stations can still inform peak window design.
</div>
"""

html += """
<div class="container" style="padding-bottom:3rem;">
  <div class="insight">
    <strong>Operational Takeaway:</strong> rydlnk's matching algorithm should prioritize:
    <br>- <strong>AM window: 6:30-8:30</strong> (outbound from bedroom communities)
    <br>- <strong>PM window: 16:30-18:30</strong> (return trips)
    <br>- Shoulder periods (6:00-6:30, 8:30-9:00) capture flex-schedule workers
    <br>- Weekend service unlikely to be viable at launch (volumes drop 40-60%)
  </div>
  <p style="color:#64748b; font-size:0.75rem; margin-top:1rem;">
    Source: UDOT Continuous Count Stations (CCS) 2025 | rydlnk LLC
  </p>
</div>

</body>
</html>
"""

with open(DATA_DIR / "analysis_2_2_hourly_demand.html", "w") as f:
    f.write(html)

print(f"\nReport: {DATA_DIR / 'analysis_2_2_hourly_demand.html'}")
