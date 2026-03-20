# RydLnk Analytics — Proposed Additions

**Date:** March 2026
**Context:** Supplements ANALYTICS.md with metrics needed for launch validation, corridor comparison, and investor reporting.

---

## 1. New Events to Instrument

### Geographic / Corridor Tracking

These properties should be added to **existing events** — not new events.

| Existing Event | New Properties | Purpose |
|----------------|---------------|---------|
| `search_performed` | `origin_city`, `destination_city`, `corridor` (A/B/other), `distance_miles` | Corridor-level demand tracking |
| `ride_created` | `origin_city`, `destination_city`, `corridor`, `distance_miles`, `estimated_duration_min` | Corridor-level supply |
| `ride_completed` | `corridor`, `actual_duration_min`, `actual_distance_miles`, `detour_miles` | Match quality by corridor |
| `ride_matched` | `corridor`, `pickup_detour_min` | Match efficiency by corridor |
| `payment_charged` | `corridor` | Revenue by corridor |
| `profile_created` | `home_city`, `work_city`, `preferred_language` | User segmentation |

**Implementation:** Derive `corridor` server-side from origin/destination city pairs:
```python
def get_corridor(origin_city: str, dest_city: str) -> str:
    CORRIDOR_A = {
        ("Eagle Mountain", "Lehi"), ("Saratoga Springs", "Lehi"),
        ("Lehi", "Eagle Mountain"), ("Lehi", "Saratoga Springs"),
    }
    CORRIDOR_B = {
        ("West Valley City", "Salt Lake City"), ("Salt Lake City", "West Valley City"),
        ("Kearns", "Salt Lake City"), ("Salt Lake City", "Kearns"),
        ("Taylorsville", "Salt Lake City"), ("Salt Lake City", "Taylorsville"),
    }
    pair = (origin_city, dest_city)
    if pair in CORRIDOR_A: return "corridor_a"
    if pair in CORRIDOR_B: return "corridor_b"
    return "other"
```

### New Events — Match Quality

| Event | Platform | Properties | When to Fire |
|-------|----------|------------|-------------|
| `match_quality_calculated` | Backend | `ride_id`, `corridor`, `pickup_detour_min`, `total_route_deviation_pct`, `rider_wait_min`, `match_score` | After match algorithm runs |
| `rider_wait_time` | Backend | `ride_id`, `user_id`, `wait_minutes`, `corridor` | When driver arrives at pickup |
| `ride_rating_detail` | Mobile | `ride_id`, `overall_rating`, `pickup_on_time` (bool), `route_efficient` (bool), `felt_safe` (bool), `would_ride_again` (bool) | After rating submitted (expand rating sheet) |

### New Events — Retention & Activation

| Event | Platform | Properties | When to Fire |
|-------|----------|------------|-------------|
| `first_ride_completed` | Backend | `user_id`, `days_since_signup`, `corridor`, `role` | First time a user completes a ride (rider or driver) |
| `weekly_active` | Backend | `user_id`, `rides_this_week`, `weeks_since_signup`, `role`, `corridor` | Weekly cron job — fires for each user who had ≥1 ride |
| `user_churned` | Backend | `user_id`, `last_ride_date`, `total_rides`, `role`, `days_inactive` | When user hasn't had a ride in 14+ days |
| `user_reactivated` | Backend | `user_id`, `days_inactive`, `corridor` | When a churned user completes a new ride |
| `referral_sent` | Mobile | `user_id`, `method` (sms/whatsapp/link), `corridor` | User shares referral link |
| `referral_signup` | Backend | `referred_by_user_id`, `new_user_id` | New user signs up via referral code |
| `referral_first_ride` | Backend | `referred_by_user_id`, `new_user_id`, `corridor` | Referred user completes first ride |

### New Events — Driver Health

| Event | Platform | Properties | When to Fire |
|-------|----------|------------|-------------|
| `driver_earnings_weekly` | Backend | `driver_id`, `rides_completed`, `total_earned_cents`, `avg_per_ride_cents`, `corridor` | Weekly cron — per driver summary |
| `driver_availability_posted` | Backend | `driver_id`, `corridor`, `day_of_week`, `time_slot` | Driver marks themselves available |
| `driver_availability_gap` | Backend | `corridor`, `day_of_week`, `time_slot`, `searches_unmatched` | When searches fail due to no available drivers |

### New Events — Language & Bilingual

| Event | Platform | Properties | When to Fire |
|-------|----------|------------|-------------|
| `language_set` | Mobile | `language` (en/es), `changed_from` | User sets or changes app language |
| `bilingual_interaction` | Backend | `ride_id`, `rider_language`, `driver_language`, `same_language` (bool) | When ride is matched — tracks cross-language rides |

### New Events — Cancellation Detail

| Event | Platform | Properties | When to Fire |
|-------|----------|------------|-------------|
| `ride_cancelled` | Mobile | `ride_id`, `role` (rider/driver), `reason` (enum), `hours_before_ride`, `corridor` | User cancels a ride |

Cancellation `reason` enum:
- `schedule_changed` — work schedule changed
- `found_other_ride` — got a ride elsewhere
- `match_too_far` — pickup detour too long
- `price_too_high` — cost concern
- `driver_cancelled` — driver backed out
- `other`

---

## 2. New Dashboard: Corridor Performance

**Dashboard name:** Corridor A vs B Comparison

| Insight | Type | Events Used |
|---------|------|-------------|
| Rides by Corridor (Daily) | Line | `ride_completed` (breakdown: `corridor`) |
| Revenue by Corridor (Daily) | Bar | `payment_charged` (sum: `amount_cents`, breakdown: `corridor`) |
| Match Rate by Corridor | Line | `search_performed` vs `ride_matched` (filtered by `corridor`) |
| Solo vs Shared by Corridor | Stacked Bar | `ride_completed` (breakdown: `rider_count` x `corridor`) |
| Avg Detour by Corridor | Line | `ride_completed` (avg: `detour_miles`, breakdown: `corridor`) |
| Supply/Demand Gap by Corridor | Line | `driver_availability_gap` (breakdown: `corridor`) |

---

## 3. New Dashboard: Retention & Cohorts

**Dashboard name:** Retention & Activation

| Insight | Type | Events Used |
|---------|------|-------------|
| Time to First Ride | Histogram | `first_ride_completed` (distribution: `days_since_signup`) |
| Weekly Retention Curve | Retention | `profile_created` → `weekly_active` (cohort by signup week) |
| Churn Rate (Rolling 14-day) | Line | `user_churned` (daily count) |
| Reactivation Rate | Line | `user_reactivated` / `user_churned` (ratio) |
| Referral Funnel | Funnel | `referral_sent` > `referral_signup` > `referral_first_ride` |
| Referral Conversion Rate | Number | `referral_first_ride` / `referral_sent` |
| Active Users by Tenure | Stacked Area | `weekly_active` (breakdown: `weeks_since_signup` bucketed) |

---

## 4. New Dashboard: Driver Economics

**Dashboard name:** Driver Health & Earnings

| Insight | Type | Events Used |
|---------|------|-------------|
| Avg Weekly Driver Earnings | Line | `driver_earnings_weekly` (avg: `total_earned_cents`) |
| Driver Earnings Distribution | Histogram | `driver_earnings_weekly` (distribution: `total_earned_cents`) |
| Drivers Earning Below $100/wk | Line | `driver_earnings_weekly` (filtered: `total_earned_cents < 10000`) |
| Driver Churn (14-day inactive) | Line | `user_churned` (filtered: `role=driver`) |
| Driver Availability vs Demand | Line | `driver_availability_posted` vs `search_performed` by corridor |
| Driver No-Show Rate | Line | `ride_no_show_reported` / `ride_claimed` |

---

## 5. New Dashboard: Language & Equity

**Dashboard name:** Bilingual Adoption

| Insight | Type | Events Used |
|---------|------|-------------|
| Users by Language | Pie | `language_set` (breakdown: `language`) |
| Signups by Language (Daily) | Stacked Line | `profile_created` (breakdown: `preferred_language`) |
| Ride Completion Rate by Language | Bar | `ride_completed` / `ride_created` (breakdown: `rider_language`) |
| Cross-Language Rides | Line | `bilingual_interaction` (filtered: `same_language=false`) |
| Support Tickets by Language | Bar | `support_ticket_created` (breakdown: user's `preferred_language`) |
| Corridor B Spanish Adoption | Line | `profile_created` (filtered: `corridor=b`, breakdown: `preferred_language`) |

---

## 6. Key Metrics to Watch — Launch Week

### Daily Check (first 30 days)

| Priority | Metric | Target | Alert If |
|----------|--------|--------|----------|
| 1 | Supply/demand ratio | >0.5 | <0.3 (not enough drivers) |
| 2 | Match rate (searches → matches) | >60% | <40% |
| 3 | Ride completion rate | >90% | <80% |
| 4 | Solo rate | <35% | >50% (margin killer) |
| 5 | Daily active riders | Growing week-over-week | Flat or declining 3 days in a row |
| 6 | Payment failure rate | <5% | >10% |
| 7 | Backend error rate | <1% | >5% |

### Weekly Review (first 90 days)

| Metric | What It Tells You |
|--------|-------------------|
| Time to first ride (median) | How fast new users get value |
| Week-1 retention (% with ride in week 2) | Product-market fit signal |
| Revenue per active rider | Unit economics validation |
| Driver earnings per hour | Driver retention predictor |
| Solo vs 2-rider vs 3-rider % | Actual match rates vs 30/60/10 assumption |
| Corridor A vs B comparison | Which market is working |
| Cancellation reasons breakdown | What's blocking rides |
| NPS / rating distribution | Service quality |

### Monthly Investor Report

| Metric | Source | Financial Model Input |
|--------|--------|----------------------|
| Active riders (end of month) | `weekly_active` unique users | Maps to revenue scenarios |
| Monthly gross revenue | `payment_charged` sum | Top line |
| Monthly platform take | Revenue - driver payouts | Actual margin % |
| Monthly OpEx | Stripe + Telnyx + Hetzner invoices | Burn rate |
| Solo/shared split | `ride_completed` by `rider_count` | Validates 30/60/10 assumption |
| Rides per rider per week | `ride_completed` / active riders / weeks | Validates 7/week assumption |
| Match rate trend | Search → match conversion | Product quality |
| Week-4 retention | Cohort analysis | Growth sustainability |
| Corridor breakdown | All metrics by corridor | Market validation |

---

## 7. Implementation Priority

### Phase 1 — Before Launch (must-have)
- [ ] Add `corridor`, `origin_city`, `destination_city` to ride events
- [ ] Add `preferred_language` to `profile_created`
- [ ] Implement `first_ride_completed` event
- [ ] Create Corridor Performance dashboard
- [ ] Set up daily alert for supply/demand ratio

### Phase 2 — First 30 Days
- [ ] Implement `ride_cancelled` with reason enum
- [ ] Add `rider_wait_min` and `pickup_detour_min` to ride events
- [ ] Implement `weekly_active` cron job
- [ ] Create Retention dashboard
- [ ] Implement `referral_sent` / `referral_signup` events

### Phase 3 — First 90 Days
- [ ] Implement `driver_earnings_weekly` cron
- [ ] Create Driver Health dashboard
- [ ] Implement `user_churned` / `user_reactivated` events
- [ ] Create Bilingual Adoption dashboard
- [ ] Expand rating to multi-dimension (`ride_rating_detail`)
- [ ] Implement `language_set` and `bilingual_interaction`
