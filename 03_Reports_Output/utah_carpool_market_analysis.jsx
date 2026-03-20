import { useState } from "react";

const CORRIDORS = [
  {
    id: 1,
    name: "Utah County → Salt Lake County (I-15 North)",
    pain: 95,
    volume: "~120,000+",
    dailyVolume: 120000,
    peakDelay: "25-40 min added",
    segments: ["Tech workers (Lehi/AF → SLC)", "College students (Provo/Orem → SLC)", "Service workers"],
    cities: "Provo, Orem, Lehi, AF → SLC, Murray, Sandy",
    why: "THE #1 corridor. Point of the Mountain bottleneck. Pioneer Crossing at 157% capacity. UDOT spending $1.4B+ on fixes. $945M light rail proposed Lehi↔Draper. Massive unmet demand.",
    timing: "AM: 6:30-8:30 northbound | PM: 4:00-6:30 southbound",
    opportunity: "HIGHEST",
    color: "#ef4444"
  },
  {
    id: 2,
    name: "Eagle Mountain / Saratoga Springs → I-15 Corridor",
    pain: 90,
    volume: "~35,000-45,000",
    dailyVolume: 40000,
    peakDelay: "20-35 min added",
    segments: ["Young families", "Remote workers (partial commute)", "Construction/trades"],
    cities: "Eagle Mountain, Saratoga Springs → Lehi, AF, SLC",
    why: "No direct freeway access. 12-15% annual population growth. 60,000+ new residents in 3 years. Roads at/above capacity. Mountain View Corridor won't be done until 2028.",
    timing: "AM: 6:00-8:00 eastbound | PM: 4:30-6:30 westbound",
    opportunity: "VERY HIGH",
    color: "#f97316"
  },
  {
    id: 3,
    name: "Provo ↔ Orem (Local)",
    pain: 55,
    volume: "~50,000-60,000",
    dailyVolume: 55000,
    peakDelay: "10-15 min added",
    segments: ["BYU students → UVU & vice versa", "Retail/service workers", "Parents (school runs)"],
    cities: "Provo, Orem, Vineyard, Lindon",
    why: "High volume but short distance. UVX bus exists but limited. BYU parking is painful. UVU has free lots but they fill up. Student segment = price-sensitive, schedule-predictable.",
    timing: "AM: 7:30-9:00 | PM: 2:00-5:00 (class schedules)",
    opportunity: "HIGH (students)",
    color: "#eab308"
  },
  {
    id: 4,
    name: "South Utah County → North Utah County / SLC",
    pain: 70,
    volume: "~25,000-35,000",
    dailyVolume: 30000,
    peakDelay: "15-25 min added",
    segments: ["Blue collar workers", "Young professionals", "Students"],
    cities: "Spanish Fork, Springville, Payson → Provo, Orem, Lehi, SLC",
    why: "Growing bedroom communities. New I-15 interchange at 1600 South/2700 North. Affordable housing pushes families south while jobs stay north.",
    timing: "AM: 6:00-8:00 northbound | PM: 4:00-6:00 southbound",
    opportunity: "MODERATE-HIGH",
    color: "#22c55e"
  },
  {
    id: 5,
    name: "Davis County ↔ Salt Lake County",
    pain: 60,
    volume: "~80,000-90,000",
    dailyVolume: 85000,
    peakDelay: "15-25 min added",
    segments: ["Office workers", "Hill AFB employees", "Retail/healthcare"],
    cities: "Layton, Clearfield, Bountiful → SLC, Murray",
    why: "Mature corridor. FrontRunner serves it well (4M+ riders/yr). Less unmet demand than Utah County but still high volume. New 1800 N / I-15 interchange ($385M) signals growth.",
    timing: "AM: 6:30-8:30 southbound | PM: 4:00-6:00 northbound",
    opportunity: "MODERATE",
    color: "#3b82f6"
  },
  {
    id: 6,
    name: "Weber County → Salt Lake County",
    pain: 50,
    volume: "~30,000-40,000",
    dailyVolume: 35000,
    peakDelay: "20-30 min added",
    segments: ["Office workers", "Weber State students", "Manufacturing"],
    cities: "Ogden, Roy → SLC, Clearfield",
    why: "Long commute (35+ mi). FrontRunner covers some demand. Distance makes carpooling very attractive — gas savings add up fast at this range.",
    timing: "AM: 5:30-7:30 southbound | PM: 4:00-6:00 northbound",
    opportunity: "MODERATE",
    color: "#8b5cf6"
  }
];

const SEGMENTS = [
  {
    name: "Tech Workers (Silicon Slopes)",
    size: "~80,000-100,000",
    where: "Live: Lehi, AF, PG, Eagle Mtn, Saratoga | Work: Lehi, Draper, SLC",
    schedule: "Predictable 8-5 or 9-6, many hybrid (Tu/W/Th)",
    willingness: "HIGH — tech-savvy, app-native, value time",
    pricePoint: "$5-12/ride, premium for guaranteed schedule",
    hook: "Time savings + productivity during commute + parking avoidance",
    icon: "💻"
  },
  {
    name: "College Students (BYU / UVU / U of U)",
    size: "~70,000+ enrolled, ~40,000 commuters",
    where: "Scattered across Utah County + SLC metro",
    schedule: "Class schedules (MWF / TTh blocks), predictable but varied",
    willingness: "VERY HIGH — price-sensitive, hate parking, social",
    pricePoint: "$2-5/ride (must beat UTA pass value)",
    hook: "Cheaper than parking + gas, social/networking, schedule-matched",
    icon: "🎓"
  },
  {
    name: "Young Families / Parents",
    size: "Large (Utah's median age is 31.1)",
    where: "Eagle Mtn, Saratoga, Herriman, South Jordan, Spanish Fork",
    schedule: "Rigid — school drop-off constrains departure, pickup constrains return",
    willingness: "MODERATE — logistics complexity is the barrier",
    pricePoint: "$4-8/ride",
    hook: "Save on second car, gas savings (avg $200-400/mo in UT), reliability",
    icon: "👨‍👩‍👧"
  },
  {
    name: "Service / Retail / Healthcare Workers",
    size: "~150,000+ in Wasatch Front",
    where: "Live: affordable areas | Work: commercial centers, hospitals",
    schedule: "Shift-based (6am, 2pm, 10pm starts), less predictable",
    willingness: "HIGH but schedule matching is harder",
    pricePoint: "$2-4/ride (most price-sensitive segment)",
    hook: "Reliable transportation for those without cars or with unreliable vehicles",
    icon: "🏥"
  }
];

const DATA_SOURCES = [
  {
    name: "LODES 2023 (Census)",
    what: "City-to-city worker flows, complete matrix",
    lag: "2 yr lag",
    cost: "Free",
    status: "✅ Script ready",
    priority: "Run first",
    url: "https://lehd.ces.census.gov/data/lodes/"
  },
  {
    name: "WFRC StreetLight Map",
    what: "Relative trip volumes between zones, near real-time",
    lag: "~Monthly",
    cost: "Free (view only)",
    status: "✅ Available now",
    priority: "Validate corridors",
    url: "https://maps.wfrc.org/"
  },
  {
    name: "UDOT Traffic Counts",
    what: "Daily vehicle volumes on every state road",
    lag: "Current",
    cost: "Free",
    status: "✅ Available now",
    priority: "Validate volume",
    url: "https://udot.utah.gov/connect/business/traffic-data/"
  },
  {
    name: "UTA Ridership by Stop",
    what: "Transit boarding/alighting data (FrontRunner, TRAX, bus)",
    lag: "Quarterly",
    cost: "Free",
    status: "✅ Available now",
    priority: "Find underserved routes",
    url: "https://opendata.gis.utah.gov/"
  },
  {
    name: "BLS QCEW",
    what: "County employment counts by industry, through Q2 2025",
    lag: "6 mo",
    cost: "Free",
    status: "✅ Available now",
    priority: "Scale LODES forward",
    url: "https://www.bls.gov/cew/"
  },
  {
    name: "ACS 2024 1-Year",
    what: "Commute mode, travel time, WFH rates for cities 65k+",
    lag: "1 yr",
    cost: "Free",
    status: "✅ Released Sep 2025",
    priority: "Mode split data",
    url: "https://data.census.gov/"
  },
  {
    name: "WFRC Data Request",
    what: "Custom O-D queries, model outputs, StreetLight data",
    lag: "Current",
    cost: "Free (ask nicely)",
    status: "📧 Email analytics@wfrc.org",
    priority: "Best current data",
    url: "mailto:analytics@wfrc.org"
  },
  {
    name: "2023 Utah Moves Survey",
    what: "Trip diaries from 25,000+ Utahns — origin, dest, mode, time, purpose",
    lag: "2023",
    cost: "Free (explorer) / Request raw",
    status: "✅ Shiny app live",
    priority: "Trip purpose + mode",
    url: "https://wfrc.shinyapps.io/2023-utah-household-travel-survey/"
  }
];

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState("corridors");
  const [expandedCorridor, setExpandedCorridor] = useState(null);

  const tabs = [
    { id: "corridors", label: "Top Corridors", icon: "🛣️" },
    { id: "segments", label: "Rider Segments", icon: "👥" },
    { id: "data", label: "Data Sources", icon: "📊" },
    { id: "action", label: "Action Plan", icon: "🎯" }
  ];

  return (
    <div style={{
      fontFamily: "'Söhne', 'Helvetica Neue', sans-serif",
      background: "#0a0a0a",
      color: "#e5e5e5",
      minHeight: "100vh",
      padding: "24px"
    }}>
      {/* Header */}
      <div style={{ marginBottom: 32 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 8 }}>
          <span style={{ fontSize: 28 }}>🚗</span>
          <h1 style={{
            fontSize: 28,
            fontWeight: 700,
            color: "#fafafa",
            margin: 0,
            letterSpacing: "-0.02em"
          }}>
            Utah Carpool Market Analysis
          </h1>
        </div>
        <p style={{ color: "#737373", fontSize: 14, margin: 0 }}>
          Strategic corridor & segment analysis for a scheduled rideshare service
        </p>
      </div>

      {/* Tabs */}
      <div style={{
        display: "flex",
        gap: 4,
        marginBottom: 28,
        borderBottom: "1px solid #262626",
        paddingBottom: 0
      }}>
        {tabs.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            style={{
              padding: "10px 18px",
              background: activeTab === tab.id ? "#1a1a1a" : "transparent",
              color: activeTab === tab.id ? "#fafafa" : "#737373",
              border: "none",
              borderBottom: activeTab === tab.id ? "2px solid #ef4444" : "2px solid transparent",
              cursor: "pointer",
              fontSize: 14,
              fontWeight: activeTab === tab.id ? 600 : 400,
              transition: "all 0.2s",
              borderRadius: "6px 6px 0 0"
            }}
          >
            {tab.icon} {tab.label}
          </button>
        ))}
      </div>

      {/* CORRIDORS TAB */}
      {activeTab === "corridors" && (
        <div>
          <div style={{
            background: "#1a1a0a",
            border: "1px solid #422006",
            borderRadius: 8,
            padding: 16,
            marginBottom: 24,
            fontSize: 13,
            color: "#fbbf24"
          }}>
            <strong>KEY INSIGHT:</strong> You don't need "all" commuting numbers. You need the 5-6 corridors where pain is highest, volume is biggest, and transit alternatives are weakest. That's where your first 1,000 users live.
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            {CORRIDORS.map(c => (
              <div
                key={c.id}
                onClick={() => setExpandedCorridor(expandedCorridor === c.id ? null : c.id)}
                style={{
                  background: "#141414",
                  border: `1px solid ${expandedCorridor === c.id ? c.color + "66" : "#262626"}`,
                  borderRadius: 10,
                  padding: 18,
                  cursor: "pointer",
                  transition: "all 0.2s"
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
                  <div style={{ flex: 1 }}>
                    <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 6 }}>
                      <span style={{
                        background: c.color,
                        color: "#fff",
                        fontSize: 11,
                        fontWeight: 700,
                        padding: "2px 8px",
                        borderRadius: 4
                      }}>{c.opportunity}</span>
                      <span style={{ fontSize: 15, fontWeight: 600, color: "#fafafa" }}>{c.name}</span>
                    </div>
                    <div style={{ display: "flex", gap: 20, fontSize: 13, color: "#a3a3a3" }}>
                      <span>📊 {c.volume} daily commuters</span>
                      <span>⏱️ {c.peakDelay}</span>
                    </div>
                  </div>
                  <div style={{ textAlign: "right" }}>
                    <div style={{ fontSize: 11, color: "#737373", marginBottom: 4 }}>PAIN INDEX</div>
                    <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                      <div style={{
                        width: 80,
                        height: 8,
                        background: "#262626",
                        borderRadius: 4,
                        overflow: "hidden"
                      }}>
                        <div style={{
                          width: `${c.pain}%`,
                          height: "100%",
                          background: c.color,
                          borderRadius: 4,
                          transition: "width 0.5s"
                        }} />
                      </div>
                      <span style={{ fontSize: 14, fontWeight: 700, color: c.color }}>{c.pain}</span>
                    </div>
                  </div>
                </div>

                {expandedCorridor === c.id && (
                  <div style={{
                    marginTop: 16,
                    paddingTop: 16,
                    borderTop: "1px solid #262626",
                    display: "grid",
                    gridTemplateColumns: "1fr 1fr",
                    gap: 16,
                    fontSize: 13
                  }}>
                    <div>
                      <div style={{ color: "#737373", marginBottom: 4, fontWeight: 600, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.05em" }}>Why This Corridor</div>
                      <div style={{ color: "#d4d4d4", lineHeight: 1.5 }}>{c.why}</div>
                    </div>
                    <div>
                      <div style={{ color: "#737373", marginBottom: 4, fontWeight: 600, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.05em" }}>Peak Times</div>
                      <div style={{ color: "#d4d4d4", marginBottom: 12 }}>{c.timing}</div>
                      <div style={{ color: "#737373", marginBottom: 4, fontWeight: 600, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.05em" }}>Key Cities</div>
                      <div style={{ color: "#d4d4d4", marginBottom: 12 }}>{c.cities}</div>
                      <div style={{ color: "#737373", marginBottom: 4, fontWeight: 600, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.05em" }}>Target Segments</div>
                      <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                        {c.segments.map((s, i) => (
                          <span key={i} style={{
                            background: "#262626",
                            padding: "3px 8px",
                            borderRadius: 4,
                            fontSize: 12,
                            color: "#d4d4d4"
                          }}>{s}</span>
                        ))}
                      </div>
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* SEGMENTS TAB */}
      {activeTab === "segments" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          {SEGMENTS.map((s, i) => (
            <div key={i} style={{
              background: "#141414",
              border: "1px solid #262626",
              borderRadius: 10,
              padding: 20
            }}>
              <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 14 }}>
                <span style={{ fontSize: 24 }}>{s.icon}</span>
                <h3 style={{ margin: 0, fontSize: 17, fontWeight: 600, color: "#fafafa" }}>{s.name}</h3>
              </div>
              <div style={{
                display: "grid",
                gridTemplateColumns: "1fr 1fr",
                gap: 14,
                fontSize: 13
              }}>
                <div>
                  <div style={{ color: "#737373", fontSize: 11, fontWeight: 600, marginBottom: 3, textTransform: "uppercase", letterSpacing: "0.05em" }}>Market Size</div>
                  <div style={{ color: "#d4d4d4" }}>{s.size}</div>
                </div>
                <div>
                  <div style={{ color: "#737373", fontSize: 11, fontWeight: 600, marginBottom: 3, textTransform: "uppercase", letterSpacing: "0.05em" }}>Where They Are</div>
                  <div style={{ color: "#d4d4d4" }}>{s.where}</div>
                </div>
                <div>
                  <div style={{ color: "#737373", fontSize: 11, fontWeight: 600, marginBottom: 3, textTransform: "uppercase", letterSpacing: "0.05em" }}>Schedule Pattern</div>
                  <div style={{ color: "#d4d4d4" }}>{s.schedule}</div>
                </div>
                <div>
                  <div style={{ color: "#737373", fontSize: 11, fontWeight: 600, marginBottom: 3, textTransform: "uppercase", letterSpacing: "0.05em" }}>Price Sensitivity</div>
                  <div style={{ color: "#d4d4d4" }}>{s.pricePoint}</div>
                </div>
                <div style={{ gridColumn: "1 / -1" }}>
                  <div style={{ color: "#737373", fontSize: 11, fontWeight: 600, marginBottom: 3, textTransform: "uppercase", letterSpacing: "0.05em" }}>Willingness to Carpool</div>
                  <div style={{ color: "#d4d4d4" }}>{s.willingness}</div>
                </div>
                <div style={{
                  gridColumn: "1 / -1",
                  background: "#1a1a1a",
                  padding: 12,
                  borderRadius: 6,
                  border: "1px solid #333"
                }}>
                  <span style={{ color: "#fbbf24", fontWeight: 600, fontSize: 12 }}>🎣 HOOK: </span>
                  <span style={{ color: "#e5e5e5" }}>{s.hook}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* DATA SOURCES TAB */}
      {activeTab === "data" && (
        <div>
          <div style={{
            background: "#0a1a0a",
            border: "1px solid #14532d",
            borderRadius: 8,
            padding: 16,
            marginBottom: 20,
            fontSize: 13,
            color: "#4ade80"
          }}>
            <strong>BOTTOM LINE:</strong> For your business case, you need "good enough" numbers, not perfect numbers. Run the LODES script for baseline, check WFRC maps for validation, email WFRC for current data. That's 90% of what you need for investor conversations and marketing decisions.
          </div>

          <div style={{
            display: "grid",
            gap: 10
          }}>
            {DATA_SOURCES.map((d, i) => (
              <div key={i} style={{
                background: "#141414",
                border: "1px solid #262626",
                borderRadius: 8,
                padding: 14,
                display: "grid",
                gridTemplateColumns: "180px 1fr 80px 60px 140px",
                gap: 12,
                alignItems: "center",
                fontSize: 13
              }}>
                <div style={{ fontWeight: 600, color: "#fafafa" }}>{d.name}</div>
                <div style={{ color: "#a3a3a3" }}>{d.what}</div>
                <div style={{ color: "#737373", fontSize: 12 }}>{d.lag}</div>
                <div style={{
                  color: d.cost === "Free" ? "#4ade80" : d.cost.includes("ask") ? "#fbbf24" : "#ef4444",
                  fontSize: 12,
                  fontWeight: 600
                }}>{d.cost}</div>
                <div style={{ fontSize: 12, color: "#a3a3a3" }}>{d.status}</div>
              </div>
            ))}
          </div>

          <div style={{
            marginTop: 20,
            background: "#141414",
            border: "1px solid #262626",
            borderRadius: 8,
            padding: 16,
            fontSize: 13
          }}>
            <div style={{ fontWeight: 600, color: "#fafafa", marginBottom: 8 }}>What You DON'T Need Right Now:</div>
            <div style={{ color: "#a3a3a3", lineHeight: 1.7 }}>
              StreetLight subscription ($20-50K/yr) — overkill for your stage. Replica enterprise license — same. Perfect 2025 city-to-city numbers — the corridors haven't fundamentally changed, they've only gotten MORE congested. CTPP data — stale (2016). Every single city pair in Utah — you're launching in 2-3 corridors, not 50.
            </div>
          </div>
        </div>
      )}

      {/* ACTION PLAN TAB */}
      {activeTab === "action" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div style={{
            background: "#141414",
            border: "1px solid #262626",
            borderRadius: 10,
            padding: 20
          }}>
            <h3 style={{ margin: "0 0 16px 0", fontSize: 17, color: "#fafafa" }}>🎯 Recommended Launch Strategy</h3>

            {[
              {
                phase: "Phase 1: Validate (Weeks 1-2)",
                color: "#ef4444",
                items: [
                  "Run the LODES Python script → get your baseline city-to-city numbers",
                  "Email analytics@wfrc.org requesting 2024 StreetLight O-D data for Utah County ↔ Salt Lake County",
                  "Pull UDOT AADT counts for I-15 between Lehi and Draper (validate 120K+ daily)",
                  "Check 2023 Utah Moves survey explorer for trip timing and mode data",
                  "Build a 1-page market size estimate: Total addressable market × willingness × price point"
                ]
              },
              {
                phase: "Phase 2: Pick Your Beachhead (Week 3)",
                color: "#f97316",
                items: [
                  "RECOMMENDED: Eagle Mountain / Saratoga Springs → Lehi tech corridor",
                  "WHY: Highest pain (no freeway), captive audience, tech-savvy users, predictable schedules",
                  "ALTERNATIVE: BYU/UVU student commuters (high willingness but low price tolerance)",
                  "Define 3-5 specific pickup zones and 2-3 destination clusters",
                  "Set launch pricing: undercut Uber by 40%+ on the scheduled route"
                ]
              },
              {
                phase: "Phase 3: Prove It (Weeks 4-8)",
                color: "#eab308",
                items: [
                  "Run a WhatsApp/GroupMe pilot with 50 drivers and 200 riders on your beachhead corridor",
                  "Track: match rate, on-time %, rider retention, driver earnings, NPS",
                  "Collect real schedule data from users — this becomes YOUR proprietary dataset",
                  "Iterate on matching algorithm and pricing before building the full app"
                ]
              },
              {
                phase: "Phase 4: Scale with Data (Months 3-6)",
                color: "#22c55e",
                items: [
                  "Expand to corridors #1 and #3 (I-15 mainline + Provo↔Orem students)",
                  "Use your pilot data + LODES baseline to project demand per corridor",
                  "Partner with BYU/UVU parking services (they WANT fewer cars on campus)",
                  "Approach WFRC/UTA about TDM (Transportation Demand Management) partnership — they fund alternatives to SOV"
                ]
              }
            ].map((phase, i) => (
              <div key={i} style={{ marginBottom: 16 }}>
                <div style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 10,
                  marginBottom: 10
                }}>
                  <div style={{
                    width: 28,
                    height: 28,
                    borderRadius: "50%",
                    background: phase.color,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    fontSize: 13,
                    fontWeight: 700,
                    color: "#fff",
                    flexShrink: 0
                  }}>{i + 1}</div>
                  <div style={{ fontSize: 15, fontWeight: 600, color: "#fafafa" }}>{phase.phase}</div>
                </div>
                <div style={{ marginLeft: 38, display: "flex", flexDirection: "column", gap: 6 }}>
                  {phase.items.map((item, j) => (
                    <div key={j} style={{
                      fontSize: 13,
                      color: item.startsWith("WHY:") || item.startsWith("RECOMMENDED:") || item.startsWith("ALTERNATIVE:")
                        ? "#fbbf24" : "#a3a3a3",
                      fontWeight: item.startsWith("WHY:") || item.startsWith("RECOMMENDED:") ? 600 : 400,
                      lineHeight: 1.5,
                      paddingLeft: 12,
                      borderLeft: `2px solid ${phase.color}22`
                    }}>
                      {item}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>

          <div style={{
            background: "#1a0a0a",
            border: "1px solid #7f1d1d",
            borderRadius: 8,
            padding: 16,
            fontSize: 13,
            color: "#fca5a5"
          }}>
            <strong>⚠️ UNCOMFORTABLE QUESTIONS TO CONSIDER:</strong>
            <div style={{ marginTop: 8, lineHeight: 1.8, color: "#d4d4d4" }}>
              <div>• <strong>Regulatory:</strong> Utah's TNP (Transportation Network Provider) laws apply. Are you a TNC? A vanpool? A carpool matching service? The legal structure matters for insurance and liability.</div>
              <div>• <strong>Supply-side chicken-and-egg:</strong> Riders won't join without drivers. Drivers won't join without riders. How do you bootstrap the first 50 matches?</div>
              <div>• <strong>Why not Waze Carpool / Scoop?</strong> Both tried this nationally and struggled. What's your Utah-specific wedge? (Community/LDS networks? University partnerships? Employer programs?)</div>
              <div>• <strong>Insurance gap:</strong> Personal auto insurance typically excludes commercial ride-sharing. Who covers the driver if there's an accident with a paying passenger?</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
