# RydLnk Financial Model

## Pricing Structure

### Driver Pay Formula
```
driver_pay = $2.00 + ($0.70 × miles) + ($0.18 × minutes) + ($1.00 × extra_pickups)
```

### Rider Price Formula
- Driver gets 75% of net (after Stripe fees)
- Platform gets 25% of net
- Stripe fees: 2.9% + $0.05 (amortized from weekly billing)
- Solo riders get a **15% discount** (SOLO_DISCOUNT_FACTOR = 0.85 in code)

```
rider_price = (driver_pay / 0.75 + $0.05) / (1 - 0.029)
solo_rider_price = rider_price × 0.85
```

The solo discount is absorbed by the platform — driver pay is unaffected.

---

## Assumptions

| Parameter | Value | Notes |
|-----------|-------|-------|
| Average ride distance | 12 miles | Utah Valley commute average |
| Average ride duration | 20 minutes | Based on OSRM data |
| Rides per rider per week | 7 | ~5 weekday commutes + occasional extras |
| Solo ride rate | 30% | Riders who don't get matched |
| 2-rider match rate | 60% | Two riders share |
| 3-rider match rate | 10% | Three riders share |
| Average extra pickups (2 riders) | 1 | One extra stop |
| Average extra pickups (3 riders) | 2 | Two extra stops |

### Per-Ride Economics (12 mi, 20 min)

| Scenario | Driver Pay | Rider Price (each) | Total Revenue | Stripe Fees | Platform Take |
|----------|------------|-------------------|---------------|-------------|---------------|
| Solo (1 rider, 15% off) | $14.00 | $16.39 | $16.39 | $0.53 | $1.86 (11.3%) |
| 2 riders | $15.00 | $10.32 | $20.65 | $0.65 | $5.00 (24.2%) |
| 3 riders | $16.00 | $7.34 | $22.02 | $0.69 | $5.33 (24.2%) |

**Blended averages (30% solo / 60% 2-rider / 10% 3-rider):**
- Average rider price: **$11.85/trip**
- Average platform take: **$2.24/rider-trip** (18.9% margin)

**Rider Savings vs Solo:**
- 2 riders: $6.07 each (37% off solo price)
- 3 riders: $9.05 each (55% off solo price)

---

## Scenario Analysis

### Per-Week Breakdown by Active Riders

| Active Riders | Rider-Trips/Week | Weekly Revenue | Driver Payouts | Stripe Fees | Platform Take |
|---------------|-----------------|----------------|----------------|-------------|---------------|
| 15 | 105 | $1,244 | $1,013 | $40 | $191 |
| 20 | 140 | $1,659 | $1,351 | $54 | $254 |
| 50 | 350 | $4,148 | $3,377 | $134 | $637 |
| 100 | 700 | $8,295 | $6,754 | $269 | $1,272 |
| 200 | 1,400 | $16,590 | $13,508 | $538 | $2,544 |
| 500 | 3,500 | $41,475 | $33,770 | $1,344 | $6,361 |
| 1,000 | 7,000 | $82,950 | $67,540 | $2,688 | $12,722 |

### Monthly Revenue & Profit (4.3 weeks/month)

| Active Riders | Monthly Revenue | Platform Take | - OpEx | **Net Profit** |
|---------------|-----------------|---------------|--------|----------------|
| 15 | $5,349 | $821 | $200 | **$621** |
| 20 | $7,134 | $1,092 | $200 | **$892** |
| 50 | $17,836 | $2,739 | $300 | **$2,439** |
| 100 | $35,669 | $5,470 | $400 | **$5,070** |
| 200 | $71,337 | $10,939 | $1,000 | **$9,939** |
| 500 | $178,343 | $27,352 | $2,500 | **$24,852** |
| 1,000 | $356,685 | $54,705 | $5,000 | **$49,705** |

---

## Operating Costs (Monthly Estimates)

| Cost Category | Startup Phase | Growth Phase | Scale Phase |
|---------------|---------------|--------------|-------------|
| **Active riders** | 15-100 | 100-500 | 500+ |
| Server infrastructure | $100 | $300 | $1,000 |
| Telnyx (SMS/OTP) | $20 | $100 | $400 |
| Customer support | $0 (founder) | $2,000 | $6,000 |
| Insurance/legal | $0 | $500 | $2,000 |
| Marketing | $200 | $1,500 | $4,000 |
| **Total OpEx** | **$320** | **$4,400** | **$13,400** |

Free/negligible: Hetzner VPS (~$40-80), Mapbox (free tier), PostHog (free tier), Sentry (free tier), OSRM (self-hosted on same VPS).

---

## Net Profit Analysis

| Active Riders | Monthly Revenue | Platform Take | Monthly OpEx | Net Profit | Net Margin |
|---------------|-----------------|---------------|--------------|------------|------------|
| 15 | $5,349 | $821 | $320 | $501 | 9.4% |
| 20 | $7,134 | $1,092 | $320 | $772 | 10.8% |
| 50 | $17,836 | $2,739 | $320 | $2,419 | 13.6% |
| 100 | $35,669 | $5,470 | $4,400 | $1,070 | 3.0% |
| 200 | $71,337 | $10,939 | $4,400 | $6,539 | 9.2% |
| 500 | $178,343 | $27,352 | $13,400 | $13,952 | 7.8% |
| 1,000 | $356,685 | $54,705 | $13,400 | $41,305 | 11.6% |

Note: The jump in OpEx at 100 riders reflects hiring customer support and insurance costs. Pre-support (founder handles everything), margins are strong. The dip at 100 is the awkward middle — enough users to need support staff, not enough to fully amortize the cost.

---

## Breakeven Analysis

- **Breakeven point:** ~15 active riders (covers $320/mo startup OpEx)
- **Comfortable profitability:** 50+ active riders ($2,400+/mo profit with founder-only support)
- **Post-hire breakeven:** ~85 active riders (covers $4,400/mo growth OpEx)

---

## Tax Considerations (Utah)

| Tax Type | Rate | Notes |
|----------|------|-------|
| Utah state income tax | 4.65% | Flat rate on net profit |
| Federal income tax | 10-37% | Graduated, ~22% effective for small business |
| Self-employment tax | 15.3% | Social Security + Medicare |
| Sales tax | 0% | Rideshare exempt in Utah |

### After-Tax Profit (Assuming 35% effective rate)

| Active Riders | Pre-Tax Profit | After-Tax Profit |
|---------------|----------------|------------------|
| 15 | $501 | $326 |
| 20 | $772 | $502 |
| 50 | $2,419 | $1,572 |
| 100 | $1,070 | $696 |
| 200 | $6,539 | $4,250 |
| 500 | $13,952 | $9,069 |
| 1,000 | $41,305 | $26,848 |

---

## Network Effects on Matching

As user density increases, the solo rate drops (more matches found), improving margins:

| Density | Solo % | 2-rider % | 3-rider % | Avg Platform Take/Trip | Margin |
|---------|--------|-----------|-----------|------------------------|--------|
| Low (launch) | 30% | 60% | 10% | $2.24 | 18.9% |
| Medium (100+ riders) | 15% | 65% | 20% | $2.43 | 20.5% |
| High (500+ riders) | 5% | 55% | 40% | $2.28 | 19.2% |

At high density, almost no one rides solo, so the solo discount becomes irrelevant. More 3-rider rides slightly reduce per-rider platform take (since $5.33 split 3 ways = $1.78 vs $2.50 for 2-rider), but total platform revenue per ride increases.

---

## Recommendation

### Short-term (0-6 months)
- **Keep current pricing** — margins work at startup scale with founder-only support
- Focus on geographic density in 2-3 corridors to push solo rate below 30%

### Medium-term (6-12 months)
- Consider **time-limited promotions** for new users (first 2 weeks free, etc.)
- Corporate accounts can bring cohorts of users, dramatically improving matching density

### Long-term (12+ months)
- Once hitting 200+ active riders with good matching rates (>70% shared rides)
- The 15% solo discount barely matters since few people ride solo
- Can market: "Always save compared to Uber/Lyft"
