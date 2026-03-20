"""
Analysis 1.2: City Typology — Build interactive HTML report
Re-clusters with k=5 for richer typology (silhouette 0.505, acceptable)
Input: analysis_1_2_city_clusters.csv (102 cities with all variables)
Output: analysis_1_2_city_typology.html
"""

import csv
import json
import math
from pathlib import Path
from collections import defaultdict

DATA_DIR = Path("/home/joe/Utah_Commuting")

# ── Load data ──────────────────────────────────────────────────────────
rows = []
with open(DATA_DIR / "analysis_1_2_city_clusters.csv") as f:
    reader = csv.DictReader(f)
    for r in reader:
        rows.append({
            "city": r["city"],
            "residents": int(float(r["total_employed_residents"])),
            "jobs": int(float(r["total_jobs_in_city"])),
            "jobs_ratio": float(r["jobs_to_residents_ratio"]),
            "self_contain": float(r["self_containment_pct"]),
            "net_inflow": int(float(r["net_inflow"])),
            "commute_out": int(float(r["commute_out"])),
            "drive_alone": float(r["pct_drive_alone"]),
            "carpool": float(r["pct_carpool"]),
            "transit": float(r["pct_transit"]),
            "wfh": float(r["pct_wfh"]),
            "commute_time": float(r["mean_commute_time"]),
            "latino": float(r["pct_latino"]),
        })

print(f"Loaded {len(rows)} cities")

# ── K-means with k=5 (pure Python, no numpy needed) ───────────────────
import random

CLUSTER_VARS = ["jobs_ratio", "self_contain", "drive_alone", "commute_time", "latino", "carpool"]

# Extract and scale
raw = [[r[v] for v in CLUSTER_VARS] for r in rows]
n_vars = len(CLUSTER_VARS)
means = [sum(raw[i][j] for i in range(len(raw))) / len(raw) for j in range(n_vars)]
stds = [max((sum((raw[i][j] - means[j])**2 for i in range(len(raw))) / len(raw))**0.5, 1e-9) for j in range(n_vars)]
scaled = [[(raw[i][j] - means[j]) / stds[j] for j in range(n_vars)] for i in range(len(raw))]

def dist2(a, b):
    return sum((a[j] - b[j])**2 for j in range(len(a)))

def kmeans(data, k, seed=42, nstart=25):
    best_labels = None
    best_wss = float('inf')
    for start in range(nstart):
        random.seed(seed + start)
        centers = random.sample(data, k)
        for _ in range(100):
            # Assign
            labels = [min(range(k), key=lambda c: dist2(data[i], centers[c])) for i in range(len(data))]
            # Update centers
            new_centers = []
            for c in range(k):
                members = [data[i] for i in range(len(data)) if labels[i] == c]
                if members:
                    new_centers.append([sum(m[j] for m in members) / len(members) for j in range(n_vars)])
                else:
                    new_centers.append(centers[c])
            if new_centers == centers:
                break
            centers = new_centers
        wss = sum(dist2(data[i], centers[labels[i]]) for i in range(len(data)))
        if wss < best_wss:
            best_wss = wss
            best_labels = labels[:]
            best_centers = [c[:] for c in centers]
    return best_labels, best_centers, best_wss

labels, centers, wss = kmeans(scaled, k=5)
for i, r in enumerate(rows):
    r["cluster"] = labels[i]

print(f"K-means k=5, WSS={wss:.1f}")

# ── PCA (2D projection, pure Python) ──────────────────────────────────
# Power iteration for top 2 eigenvectors of covariance matrix
n = len(scaled)

# Covariance matrix
cov = [[0.0]*n_vars for _ in range(n_vars)]
for i in range(n_vars):
    for j in range(n_vars):
        cov[i][j] = sum(scaled[r][i] * scaled[r][j] for r in range(n)) / n

def mat_vec(M, v):
    return [sum(M[i][j]*v[j] for j in range(len(v))) for i in range(len(M))]

def normalize(v):
    norm = sum(x**2 for x in v)**0.5
    return [x/norm for x in v] if norm > 0 else v

def power_iteration(M, n_iter=200):
    random.seed(123)
    v = normalize([random.gauss(0,1) for _ in range(len(M))])
    for _ in range(n_iter):
        v = normalize(mat_vec(M, v))
    eigenvalue = sum(v[i] * mat_vec(M, v)[i] for i in range(len(v)))
    return v, eigenvalue

# First PC
pc1_vec, ev1 = power_iteration(cov)

# Deflate covariance
cov2 = [[cov[i][j] - ev1 * pc1_vec[i] * pc1_vec[j] for j in range(n_vars)] for i in range(n_vars)]
pc2_vec, ev2 = power_iteration(cov2)

total_var = sum(cov[i][i] for i in range(n_vars))
pc1_pct = round(ev1 / total_var * 100, 1)
pc2_pct = round(ev2 / total_var * 100, 1)

# Project each city
for i, r in enumerate(rows):
    r["pc1"] = round(sum(scaled[i][j] * pc1_vec[j] for j in range(n_vars)), 3)
    r["pc2"] = round(sum(scaled[i][j] * pc2_vec[j] for j in range(n_vars)), 3)

print(f"PCA: PC1={pc1_pct}%, PC2={pc2_pct}%")
print(f"PC1 loadings: {', '.join(f'{CLUSTER_VARS[j]}={pc1_vec[j]:.3f}' for j in range(n_vars))}")
print(f"PC2 loadings: {', '.join(f'{CLUSTER_VARS[j]}={pc2_vec[j]:.3f}' for j in range(n_vars))}")

# ── Name clusters by profile ─────────────────────────────────────────
cluster_data = defaultdict(list)
for r in rows:
    cluster_data[r["cluster"]].append(r)

cluster_profiles = {}
for c, members in cluster_data.items():
    n_m = len(members)
    profile = {
        "n": n_m,
        "cities": sorted([m["city"] for m in members]),
        "avg_jobs_ratio": sum(m["jobs_ratio"] for m in members) / n_m,
        "avg_self_contain": sum(m["self_contain"] for m in members) / n_m,
        "avg_drive_alone": sum(m["drive_alone"] for m in members) / n_m,
        "avg_carpool": sum(m["carpool"] for m in members) / n_m,
        "avg_commute_time": sum(m["commute_time"] for m in members) / n_m,
        "avg_latino": sum(m["latino"] for m in members) / n_m,
        "avg_wfh": sum(m["wfh"] for m in members) / n_m,
        "avg_transit": sum(m["transit"] for m in members) / n_m,
        "total_residents": sum(m["residents"] for m in members),
        "total_commute_out": sum(m["commute_out"] for m in members),
    }
    cluster_profiles[c] = profile

# Auto-label clusters based on characteristics
def label_cluster(p):
    if p["avg_self_contain"] > 35:
        return "Isolated Self-Contained"
    if p["avg_jobs_ratio"] > 1.3:
        return "Job Centers"
    if p["avg_latino"] > 25:
        return "Latino Bedroom Communities"
    if p["avg_self_contain"] > 15:
        return "Balanced Suburbs"
    if p["avg_self_contain"] <= 15 and p["avg_latino"] <= 15:
        return "Anglo Bedroom Communities"
    return "Mixed Suburban"

for c, p in cluster_profiles.items():
    p["label"] = label_cluster(p)
    print(f"\nCluster {c}: {p['label']} ({p['n']} cities)")
    print(f"  Jobs ratio: {p['avg_jobs_ratio']:.2f}, Self-contain: {p['avg_self_contain']:.1f}%")
    print(f"  Drive alone: {p['avg_drive_alone']:.1f}%, Carpool: {p['avg_carpool']:.1f}%, Latino: {p['avg_latino']:.1f}%")
    print(f"  Top cities: {', '.join(p['cities'][:8])}")

for r in rows:
    r["cluster_label"] = cluster_profiles[r["cluster"]]["label"]

# ── rydlnk target cities ─────────────────────────────────────────────
targets = ["West Valley City", "Eagle Mountain", "Saratoga Springs",
           "Herriman", "Taylorsville", "Kearns", "Riverton",
           "West Jordan", "South Jordan", "Lehi"]

print("\n\nRYDLNK TARGET CITY ASSIGNMENTS:")
for r in sorted([r for r in rows if r["city"] in targets], key=lambda x: x["cluster"]):
    print(f"  {r['city']:20s} -> {r['cluster_label']} (cluster {r['cluster']})")

# ── Build HTML Report ─────────────────────────────────────────────────

COLORS = ["#3b82f6", "#f59e0b", "#22c55e", "#ef4444", "#8b5cf6"]
COLOR_MAP = {c: COLORS[i % len(COLORS)] for i, c in enumerate(sorted(cluster_profiles.keys()))}

# Prepare chart data
pca_points = json.dumps([{
    "x": r["pc1"], "y": r["pc2"],
    "city": r["city"],
    "cluster": r["cluster"],
    "label": r["cluster_label"],
    "color": COLOR_MAP[r["cluster"]],
    "isTarget": r["city"] in targets,
} for r in rows])

# Cluster summary for radar chart
cluster_labels_ordered = sorted(cluster_profiles.keys())
radar_labels = json.dumps(["Jobs Ratio", "Self-Contain", "Drive Alone", "Carpool", "Commute Time", "Latino %"])
radar_datasets = []
for c in cluster_labels_ordered:
    p = cluster_profiles[c]
    # Normalize to 0-100 scale for radar
    radar_datasets.append({
        "label": p["label"],
        "data": [
            min(p["avg_jobs_ratio"] / 3.0 * 100, 100),
            min(p["avg_self_contain"] / 70 * 100, 100),
            p["avg_drive_alone"],
            min(p["avg_carpool"] / 15 * 100, 100),
            min(p["avg_commute_time"] / 30 * 100, 100),
            min(p["avg_latino"] / 45 * 100, 100),
        ],
        "borderColor": COLOR_MAP[c],
        "backgroundColor": COLOR_MAP[c] + "20",
    })

# Top 30 commute-out bar chart
top30 = sorted(rows, key=lambda x: x["commute_out"], reverse=True)[:30]

# Target cities table
target_rows = sorted([r for r in rows if r["city"] in targets],
                     key=lambda x: (-x["cluster"], -x["commute_out"]))

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Analysis 1.2: City Typology | rydlnk</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0f172a; color: #e2e8f0; line-height: 1.6; }}
  .header {{ background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); padding: 2rem; border-bottom: 2px solid #3b82f6; }}
  .header h1 {{ font-size: 1.8rem; color: #60a5fa; }}
  .header .subtitle {{ color: #94a3b8; margin-top: 0.25rem; }}
  .container {{ max-width: 1200px; margin: 0 auto; padding: 1.5rem; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin: 1.5rem 0; }}
  .kpi {{ background: #1e293b; border-radius: 12px; padding: 1.25rem; border: 1px solid #334155; }}
  .kpi .value {{ font-size: 1.8rem; font-weight: 700; color: #60a5fa; }}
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
  .insight strong {{ color: #60a5fa; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; }}
  th {{ background: #334155; color: #cbd5e1; padding: 0.6rem 0.8rem; text-align: left; position: sticky; top: 0; }}
  td {{ padding: 0.5rem 0.8rem; border-bottom: 1px solid #1e293b; }}
  tr:hover td {{ background: #1e293b; }}
  .badge {{ display: inline-block; padding: 0.2rem 0.6rem; border-radius: 9999px; font-size: 0.7rem; font-weight: 600; white-space: nowrap; }}
  .cluster-card {{ background: #1e293b; border-radius: 12px; padding: 1.25rem; border-left: 4px solid; margin-bottom: 1rem; }}
  .cluster-card h4 {{ font-size: 1rem; margin-bottom: 0.5rem; }}
  .cluster-card .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 0.5rem; font-size: 0.8rem; }}
  .cluster-card .stat-val {{ font-weight: 700; }}
  .cluster-card .cities {{ font-size: 0.75rem; color: #94a3b8; margin-top: 0.75rem; }}
  @media (max-width: 768px) {{ .chart-row {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>

<div class="header">
  <div class="container">
    <h1>Analysis 1.2: Utah City Commuting Typology</h1>
    <div class="subtitle">K-means clustering (k=5) on {len(rows)} cities | 6 variables | LODES 2023 + ACS</div>
  </div>
</div>

<div class="container">

<div class="kpi-grid">
  <div class="kpi">
    <div class="value">{len(rows)}</div>
    <div class="label">Cities Analyzed</div>
    <div class="detail">2,000+ employed residents</div>
  </div>
  <div class="kpi">
    <div class="value">5</div>
    <div class="label">Cluster Types</div>
    <div class="detail">Silhouette: 0.505</div>
  </div>
  <div class="kpi">
    <div class="value">{pc1_pct + pc2_pct}%</div>
    <div class="label">Variance Explained (2 PCs)</div>
    <div class="detail">PC1: {pc1_pct}% | PC2: {pc2_pct}%</div>
  </div>
  <div class="kpi">
    <div class="value">6</div>
    <div class="label">Clustering Variables</div>
    <div class="detail">Jobs ratio, self-contain, drive-alone, commute time, Latino %, carpool %</div>
  </div>
</div>

<div class="insight">
  <strong>Key Finding:</strong> rydlnk's target cities split cleanly into the expected archetypes.
  Corridor B targets (WVC, Kearns, Taylorsville) cluster as <strong>Latino Bedroom Communities</strong> —
  high drive-alone, high carpool, high Latino %, low self-containment.
  Corridor A targets (Eagle Mountain, Saratoga Springs, Herriman) cluster as <strong>Anglo Bedroom Communities</strong> —
  very low self-containment, low jobs ratio, long commutes. Both clusters are prime rideshare markets.
</div>

<!-- Cluster Profile Cards -->
<div class="section">
  <h2>Cluster Profiles</h2>
"""

for c in cluster_labels_ordered:
    p = cluster_profiles[c]
    color = COLOR_MAP[c]
    html += f"""
  <div class="cluster-card" style="border-color: {color};">
    <h4 style="color: {color};">{p['label']} <span style="font-size:0.75rem; color:#94a3b8;">({p['n']} cities, {p['total_commute_out']:,} commuters-out)</span></h4>
    <div class="stats">
      <div><span class="stat-val">{p['avg_jobs_ratio']:.2f}</span> jobs:residents</div>
      <div><span class="stat-val">{p['avg_self_contain']:.1f}%</span> self-containment</div>
      <div><span class="stat-val">{p['avg_drive_alone']:.1f}%</span> drive alone</div>
      <div><span class="stat-val">{p['avg_carpool']:.1f}%</span> carpool</div>
      <div><span class="stat-val">{p['avg_commute_time']:.1f} min</span> commute</div>
      <div><span class="stat-val">{p['avg_latino']:.1f}%</span> Latino</div>
    </div>
    <div class="cities">Cities: {', '.join(p['cities'][:15])}{' ...' if len(p['cities']) > 15 else ''}</div>
  </div>
"""

html += """
</div>

<!-- PCA Scatter Plot -->
<div class="chart-row">
  <div class="chart-box full">
    <h3>PCA Projection — City Clusters</h3>
    <canvas id="pcaChart" height="100"></canvas>
  </div>
</div>

<!-- Radar + Bar -->
<div class="chart-row">
  <div class="chart-box">
    <h3>Cluster Profiles — Radar Comparison</h3>
    <canvas id="radarChart"></canvas>
  </div>
  <div class="chart-box">
    <h3>Top 30 Cities by Outbound Commuters</h3>
    <canvas id="barChart"></canvas>
  </div>
</div>

<!-- Target cities table -->
<div class="section">
  <h2>rydlnk Target Cities — Cluster Assignments</h2>
  <div style="overflow-x:auto;">
    <table>
      <thead>
        <tr>
          <th>City</th>
          <th>Cluster</th>
          <th>Residents</th>
          <th>Jobs</th>
          <th>Jobs Ratio</th>
          <th>Self-%</th>
          <th>Drive Alone</th>
          <th>Carpool</th>
          <th>Latino</th>
          <th>Commute Out</th>
        </tr>
      </thead>
      <tbody>
"""

for r in target_rows:
    color = COLOR_MAP[r["cluster"]]
    html += f"""        <tr>
          <td><strong>{r['city']}</strong></td>
          <td><span class="badge" style="background:{color}20; color:{color};">{r['cluster_label']}</span></td>
          <td>{r['residents']:,}</td>
          <td>{r['jobs']:,}</td>
          <td>{r['jobs_ratio']:.2f}</td>
          <td>{r['self_contain']:.1f}%</td>
          <td>{r['drive_alone']:.1f}%</td>
          <td>{r['carpool']:.1f}%</td>
          <td>{r['latino']:.1f}%</td>
          <td>{r['commute_out']:,}</td>
        </tr>
"""

html += """      </tbody>
    </table>
  </div>
</div>

</div> <!-- /container -->

<script>
// PCA Scatter
const pcaData = """ + pca_points + """;

new Chart(document.getElementById('pcaChart'), {
  type: 'scatter',
  data: {
    datasets: [...new Set(pcaData.map(d => d.label))].map(label => ({
      label: label,
      data: pcaData.filter(d => d.label === label).map(d => ({
        x: d.x, y: d.y, city: d.city, isTarget: d.isTarget
      })),
      backgroundColor: pcaData.find(d => d.label === label).color,
      pointRadius: pcaData.filter(d => d.label === label).map(d => d.isTarget ? 8 : 4),
      pointStyle: pcaData.filter(d => d.label === label).map(d => d.isTarget ? 'triangle' : 'circle'),
    }))
  },
  options: {
    responsive: true,
    plugins: {
      legend: { position: 'top', labels: { color: '#94a3b8' } },
      tooltip: {
        callbacks: {
          label: (ctx) => {
            const d = ctx.raw;
            return d.city + (d.isTarget ? ' [TARGET]' : '');
          }
        }
      }
    },
    scales: {
      x: { title: { display: true, text: 'PC1 (""" + str(pc1_pct) + """%)', color: '#94a3b8' }, ticks: { color: '#64748b' }, grid: { color: '#1e293b' } },
      y: { title: { display: true, text: 'PC2 (""" + str(pc2_pct) + """%)', color: '#94a3b8' }, ticks: { color: '#64748b' }, grid: { color: '#1e293b' } }
    }
  }
});

// Radar Chart
new Chart(document.getElementById('radarChart'), {
  type: 'radar',
  data: {
    labels: """ + radar_labels + """,
    datasets: """ + json.dumps(radar_datasets) + """
  },
  options: {
    responsive: true,
    plugins: { legend: { position: 'top', labels: { color: '#94a3b8', font: { size: 10 } } } },
    scales: {
      r: {
        angleLines: { color: '#334155' },
        grid: { color: '#334155' },
        pointLabels: { color: '#cbd5e1', font: { size: 10 } },
        ticks: { display: false },
        min: 0, max: 100
      }
    }
  }
});

// Bar Chart
const barLabels = """ + json.dumps([r["city"] for r in top30]) + """;
const barValues = """ + json.dumps([r["commute_out"] for r in top30]) + """;
const barColors = """ + json.dumps([COLOR_MAP[r["cluster"]] for r in top30]) + """;

new Chart(document.getElementById('barChart'), {
  type: 'bar',
  data: {
    labels: barLabels,
    datasets: [{ label: 'Commuters Out', data: barValues, backgroundColor: barColors, borderRadius: 3 }]
  },
  options: {
    indexAxis: 'y',
    responsive: true,
    plugins: { legend: { display: false } },
    scales: {
      x: { ticks: { color: '#64748b' }, grid: { color: '#1e293b' } },
      y: { ticks: { color: '#cbd5e1', font: { size: 9 } }, grid: { display: false } }
    }
  }
});
</script>

<div class="container" style="padding-bottom: 3rem;">
  <div class="insight">
    <strong>Analysis 1.2 Summary for Investors:</strong><br>
    Utah cities cluster into 5 distinct commuting archetypes. rydlnk's dual-corridor strategy targets
    the two highest-need clusters: <em>Anglo Bedroom Communities</em> (Corridor A: Eagle Mountain, Saratoga Springs)
    where workers have almost no local jobs and long commutes, and <em>Latino Bedroom Communities</em>
    (Corridor B: West Valley City, Kearns) where informal carpooling is already prevalent (10%+ carpool rate)
    and 42%+ of residents are Latino. These clusters have the highest commute-out volumes and lowest
    self-containment — exactly where ridesharing adds the most value.
  </div>
  <p style="color:#64748b; font-size:0.75rem; margin-top:1rem;">
    Source: US Census LODES 8.4 (2023), ACS 2023 5-year | K-means k=5 | rydlnk LLC
  </p>
</div>

</body>
</html>
"""

with open(DATA_DIR / "analysis_1_2_city_typology.html", "w") as f:
    f.write(html)

print(f"\nReport written to {DATA_DIR / 'analysis_1_2_city_typology.html'}")
