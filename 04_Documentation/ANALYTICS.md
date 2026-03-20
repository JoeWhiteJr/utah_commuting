# RydLnk Analytics

**Last Updated:** March 2026

PostHog analytics across backend API, mobile app, and marketing website.

---

## PostHog Insights Index

Complete table of all 52 insights across 8 dashboards and the events each uses.

### Waitlist & Marketing ([1190630](https://us.posthog.com/project/303725/dashboard/1190630))

| Insight | Type | Events Used |
|---------|------|-------------|
| Pageviews Over Time | Line | `$pageview` |
| Pageviews by Page | Bar | `$pageview` (breakdown: `$current_url`) |
| Waitlist Signups | Line | `waitlist_signup` |
| Signups by Interest Type | Pie | `waitlist_signup` (breakdown: `interest_type`) |
| Signups by Page Source | Bar | `waitlist_signup` (breakdown: `page`) |
| Waitlist Conversion Funnel | Funnel | `$pageview` > `cta_clicked` > `waitlist_signup` |

### User Signup Funnel ([1190631](https://us.posthog.com/project/303725/dashboard/1190631))

| Insight | Type | Events Used |
|---------|------|-------------|
| User Signup Funnel | Funnel | `onboarding_completed` > `otp_requested` > `otp_verified` > `profile_created` > `payment_setup_completed` |
| Daily App Signups | Line | `profile_created` |
| User Role Distribution | Pie | `profile_created` (breakdown: `role`) |
| Onboarding Skip Rate | Pie | `onboarding_completed` (breakdown: `skipped`) |

### Backend Errors & Health ([1266158](https://us.posthog.com/project/303725/dashboard/1266158))

| Insight | Type | Events Used |
|---------|------|-------------|
| Error Rate (24h) | Line | `backend_error` |
| Errors by Service | Pie | `backend_error` (breakdown: `service`) |
| Errors by Service & Operation | Table | `backend_error` (breakdown: `operation`) |
| OSRM Failure Rate | Line | `osrm_request` (failed vs total) |
| Redis Failures | Line | `backend_error` (filtered: `service=redis`) |
| WebSocket Disconnections | Line | `ws_disconnected` (breakdown: `type`) |
| Auth Failures | Line | `auth_failed` (breakdown: `reason`) |
| App Errors (Mobile) | Line | `app_error` |

### Payments & Billing ([1266159](https://us.posthog.com/project/303725/dashboard/1266159))

| Insight | Type | Events Used |
|---------|------|-------------|
| Payment Success vs Failure | Line | `payment_charged`, `payment_failed` |
| Failed Payment Reasons | Pie | `payment_failed` (breakdown: `error`) |
| Revenue (Daily) | Bar | `payment_charged` (sum: `amount_cents`) |
| Driver Payouts (Daily) | Bar | `driver_payout` (sum: `amount_cents`) |
| Webhook Volume | Line | `webhook_received` (breakdown: `provider`) |
| Weekly Billing Funnel | Funnel | `weekly_billing_preview_loaded` > `weekly_billing_confirmed` > `weekly_billing_completed` |
| Cancellation Refunds (Daily) | Bar | `cancellation_refund_issued` (sum: `amount_cents`) |

### Ride Operations ([1266161](https://us.posthog.com/project/303725/dashboard/1266161))

| Insight | Type | Events Used |
|---------|------|-------------|
| Rides Matched (Daily) | Line | `ride_matched` |
| Avg Riders per Match | Line | `ride_matched` (avg: `rider_count`) |
| OTP Requests (Daily) | Line | `otp_requested` |
| OTP Success Rate | Line | `otp_requested`, `otp_verified` |
| Search Success Rate | Line | `search_performed`, `ride_no_match` |
| Supply vs Demand | Line | `search_performed`, `ride_claimed` |

### Growth & Activation ([1319987](https://us.posthog.com/project/303725/dashboard/1319987))

| Insight | Type | Events Used |
|---------|------|-------------|
| DAU / WAU | Line | `app_opened` (unique users) |
| New Users Daily | Line | `signup_completed` |
| Signup Funnel | Funnel | `otp_requested` > `otp_verified` > `profile_created` > `payment_setup_completed` |
| First Ride Funnel | Funnel | `route_created` > `ride_created` > `ride_joined` |
| Driver Conversion Funnel | Funnel | `profile_created` > `driver_onboarding_step` (requirements > vehicle > payment) |

### Ride Quality & Experience ([1319988](https://us.posthog.com/project/303725/dashboard/1319988))

| Insight | Type | Events Used |
|---------|------|-------------|
| No-Shows (Daily) | Line | `ride_no_show_reported` |
| Support Tickets (Daily) | Line | `support_ticket_created` (breakdown: `subject`) |
| Rating Distribution | Bar | `rating_submitted` (breakdown: `rating`) |
| Notification Delivery | Line | `notification_sent` (filtered: `success=true` vs `success=false`) |
| Ride Lifecycle Funnel | Funnel | `ride_created` > `ride_claimed` > `ride_started` > `ride_completed` |
| Support Ticket Lifecycle | Funnel | `support_ticket_created` > `support_first_response` > `support_ticket_resolved` |
| Avg First Response Time | Bar | `support_first_response` (avg: `response_time_hours`) |
| Avg Resolution Time | Bar | `support_ticket_resolved` (avg: `resolution_time_hours`) |
| Support Message Volume | Line | `support_message_sent`, `support_reply_sent` |
| Tickets Resolved by Subject | Bar | `support_ticket_resolved` (breakdown: `subject`) |

### Feature Adoption ([1319989](https://us.posthog.com/project/303725/dashboard/1319989))

| Insight | Type | Events Used |
|---------|------|-------------|
| AI Assistant Sessions | Line | `assistant_opened` |
| Messages Per Assistant Session | Bar | `assistant_closed` (avg: `message_count`) |
| Live Tracking Usage | Line | `live_tracking_viewed`, `find_my_driver_activated` |
| Voice Messages | Line | `voice_message_sent`, `voice_message_played` |
| Tab Navigation | Bar | `tab_viewed` (breakdown: `tab`) |
| Notification Open Rate | Line | `notification_sent`, `notification_opened` |

---

## Setup

### Environment Variables

**Backend (rydlnk-api/.env):**
```
POSTHOG_API_KEY=<your_project_api_key>
POSTHOG_HOST=https://us.i.posthog.com
```

**Mobile (rydlnk-app/.env):**
```
EXPO_PUBLIC_POSTHOG_KEY=<your_project_api_key>
EXPO_PUBLIC_POSTHOG_HOST=https://us.i.posthog.com
```

**Web (rydlnk-web/.env.local):**
```
NEXT_PUBLIC_POSTHOG_KEY=<your_project_api_key>
NEXT_PUBLIC_POSTHOG_HOST=https://us.i.posthog.com
```

---

## Complete Event Catalog

### Auth & Growth

| Event | Platform | Properties | Source File |
|-------|----------|------------|-------------|
| `app_opened` | Mobile | — | `app/_layout.tsx` |
| `onboarding_completed` | Mobile | `skipped` | `app/onboarding.tsx` |
| `otp_requested` | Mobile | — | `app/(auth)/login.tsx` |
| `otp_verified` | Mobile | — | `app/(auth)/verify.tsx` |
| `signup_completed` | Backend | `user_id` | `api/routes/auth.py` |
| `auth_failed` | Backend | `phone_last4`, `reason` | `api/routes/auth.py` |
| `profile_created` | Mobile | `role`, `is_driver` | `app/(auth)/profile-setup.tsx` |
| `payment_setup_completed` | Mobile | `type` (rider/driver) | `app/(auth)/*-payment-setup.tsx` |
| `user_became_driver` | Backend | `user_id` | `api/routes/users.py` |
| `user_deleted` | Backend | `user_id` | `api/routes/users.py` |
| `driver_onboarding_step` | Mobile | `step` | `app/(auth)/driver-*.tsx` |

### Routes & Schedules

| Event | Platform | Properties | Source File |
|-------|----------|------------|-------------|
| `route_created` | Mobile | `walk_flexibility`, `has_saved_locations` | `components/RouteCreateSheet.tsx` |
| `route_edited` | Mobile | `route_id` | `components/RouteEditSheet.tsx`, `app/(tabs)/routes/[id].tsx` |
| `route_deleted` | Mobile | `route_id` | `components/RouteEditSheet.tsx`, `app/(tabs)/routes/index.tsx`, `app/(tabs)/routes/[id].tsx` |

### Ride Matching & Search

| Event | Platform | Properties | Source File |
|-------|----------|------------|-------------|
| `search_performed` | Backend | `user_id`, `schedule_id`, `match_count`, `target_date` | `api/routes/rides.py` |
| `ride_no_match` | Backend | `user_id`, `schedule_id`, `target_date` | `api/routes/rides.py` |
| `ride_created` | Backend | `user_id`, `ride_id`, `ride_date`, `matched` | `api/routes/rides.py` |
| `ride_created` | Mobile | `count`, `route_id` | `components/AddRideSheet.tsx` |
| `ride_joined` | Backend | `user_id`, `ride_id`, `current_riders` | `api/routes/rides.py` |
| `ride_joined` | Mobile | `ride_id`, `role` | `lib/analytics.ts` (defined, wired when join UI exists) |
| `ride_left` | Backend | `user_id`, `ride_id` | `api/routes/rides.py` |
| `ride_left` | Mobile | `ride_id` | `components/RideDetailSheet.tsx` |
| `ride_matched` | Backend | `date`, `rider_count` | `services/batch_matching.py` |

### Driver Actions

| Event | Platform | Properties | Source File |
|-------|----------|------------|-------------|
| `ride_claimed` | Backend | `driver_id`, `ride_id`, `rider_count` | `api/routes/driver.py` |
| `ride_claimed` | Mobile | `ride_id` | `app/(tabs)/index.tsx` |
| `ride_unclaimed` | Backend | `driver_id`, `ride_id` | `api/routes/driver.py` |
| `ride_unclaimed` | Mobile | `ride_id` | `app/(tabs)/index.tsx` |
| `ride_started` | Backend | `driver_id`, `ride_id`, `rider_count` | `api/routes/driver.py` |
| `ride_started` | Mobile | `ride_id` | `app/(tabs)/index.tsx` |
| `ride_completed` | Backend | `driver_id`, `ride_id`, `rider_count` | `api/routes/driver.py` |
| `ride_completed` | Mobile | `ride_id` | `app/(tabs)/index.tsx` |
| `ride_no_show_reported` | Backend | `driver_id`, `rider_id`, `ride_id`, `refund_cents` | `api/routes/driver.py` |

### Revenue & Billing

| Event | Platform | Properties | Source File |
|-------|----------|------------|-------------|
| `payment_charged` | Backend | `user_id`, `amount_cents`, `type` | `services/stripe_service.py` |
| `payment_failed` | Backend | `user_id`, `amount_cents`, `error` | `services/stripe_service.py` |
| `weekly_billing_confirmed` | Backend | `user_id`, `week_start`, `num_rides`, `amount_cents`, `credits_applied_cents` | `services/billing_service.py` |
| `weekly_billing_completed` | Backend | `user_id`, `billing_id`, `final_charge_cents` | `services/billing_service.py` |
| `cancellation_refund_issued` | Backend | `user_id`, `ride_id`, `amount_cents`, `reason` | `services/billing_service.py` |
| `weekly_billing_preview_loaded` | Mobile | `ride_count`, `total_cents` | `hooks/useHomeScreen.ts` |

### Messaging

| Event | Platform | Properties | Source File |
|-------|----------|------------|-------------|
| `message_sent` | Mobile | `type` (text/voice), `conversation_id` | `components/ChatSheet.tsx` |
| `voice_message_sent` | Mobile | `conversation_id`, `duration_seconds` | `lib/analytics.ts` (defined) |
| `voice_message_played` | Mobile | `conversation_id` | `lib/analytics.ts` (defined) |

### Ratings

| Event | Platform | Properties | Source File |
|-------|----------|------------|-------------|
| `rating_submitted` | Mobile | `ride_id`, `participant_count` | `components/RatingSheet.tsx` |
| `rating_skipped` | Mobile | `ride_id` | `components/RatingSheet.tsx` |

### Notifications

| Event | Platform | Properties | Source File |
|-------|----------|------------|-------------|
| `notification_sent` | Backend | `user_id`, `notification_type`, `success`, `devices_sent` | `services/push_notification.py` |
| `notification_opened` | Mobile | `type` | `app/_layout.tsx` |

### Support

| Event | Platform | Properties | Source File |
|-------|----------|------------|-------------|
| `support_ticket_created` | Backend | `user_id`, `subject`, `source` | `api/routes/support.py` |
| `support_message_sent` | Backend | `ticket_id`, `ticket_number` | `api/routes/support.py` |
| `support_reply_sent` | Backend | `ticket_id`, `ticket_number` | `api/routes/admin/tickets.py` |
| `support_first_response` | Backend | `ticket_id`, `ticket_number`, `response_time_hours` | `api/routes/admin/tickets.py` |
| `support_status_changed` | Backend | `ticket_id`, `ticket_number`, `from_status`, `to_status` | `api/routes/admin/tickets.py` |
| `support_ticket_resolved` | Backend | `ticket_id`, `ticket_number`, `resolution_time_hours`, `subject` | `api/routes/admin/tickets.py` |

### Feature Adoption

| Event | Platform | Properties | Source File |
|-------|----------|------------|-------------|
| `tab_viewed` | Mobile | `tab` | `app/(tabs)/_layout.tsx` |
| `assistant_opened` | Mobile | — | `components/AssistantSheet.tsx` |
| `assistant_closed` | Mobile | `message_count` | `components/AssistantSheet.tsx` |
| `assistant_message_sent` | Mobile | `type` (text/voice) | `components/AssistantSheet.tsx` |
| `live_tracking_viewed` | Mobile | `ride_id` | `components/LiveTrackingMap.tsx` |
| `find_my_driver_activated` | Mobile | `ride_id` | `components/LiveTrackingMap.tsx` |
| `calculator_used` | Web | `calculator_type`, `distance_miles`, etc. | `rydlnk-web/lib/analytics.tsx` |

### Infrastructure & Health

| Event | Platform | Properties | Source File |
|-------|----------|------------|-------------|
| `backend_error` | Backend | `service`, `operation`, `error_type`, `status_code` | Various (exception handlers) |
| `osrm_request` | Backend | `operation`, `success`, `duration_ms` | `services/osrm.py` |
| `ws_disconnected` | Backend | `user_id`, `type`, `ride_id`, `error` | `api/websocket.py`, `api/websocket_location.py` |
| `ws_disconnected` | Mobile | `type` (messaging/driver_tracking/rider_tracking) | `ChatSheet.tsx`, `useDriverTracking.ts`, `useRiderTracking.ts` |
| `app_error` | Mobile | `error`, `component_stack` | `components/ErrorBoundary.tsx` |
| `webhook_received` | Backend | `provider`, `event_type`, `success` | `api/routes/webhooks.py` |

### Web Marketing

| Event | Platform | Properties | Source File |
|-------|----------|------------|-------------|
| `$pageview` | Web | `$current_url` | Auto-captured |
| `waitlist_signup` | Web | `interest_type`, `zip_code`, `promo_code`, `page` | `components/SignupForm.tsx` |
| `cta_clicked` | Web | `button_text`, `location`, `page` | `components/SignupCTA.tsx` |
| `faq_expanded` | Web | `question`, `category` | `components/FAQItem.tsx` |
| `contact_form_submitted` | Web | `page` | `app/contact/page.tsx` |
| `app_download_clicked` | Web | `platform`, `page` | `lib/analytics.tsx` (defined, wire when links added) |

---

## User Properties

Set on login via `analytics.identify()`:

| Property | Type | Description |
|----------|------|-------------|
| `role` | string | rider / driver / both |
| `driver_verified` | boolean | Driver verification status |
| `has_payment_method` | boolean | Has active payment method |
| `created_at` | string | ISO timestamp |

---

## Key Funnels

### Signup Funnel
`otp_requested` → `otp_verified` → `profile_created` → `payment_setup_completed`

### First Ride Funnel
`route_created` → `ride_created` → `ride_joined`

### Driver Onboarding Funnel
`profile_created` (is_driver) → `driver_onboarding_step` (requirements) → (vehicle) → (payment) → approved

### Weekly Billing Funnel
`weekly_billing_preview_loaded` → `weekly_billing_confirmed` → `weekly_billing_completed`

### Ride Lifecycle
`ride_created` → `ride_claimed` → `ride_started` → `ride_completed`

### Support Ticket Lifecycle
`support_ticket_created` → `support_first_response` → `support_ticket_resolved`

---

## PostHog Dashboards

PostHog project: https://us.posthog.com/project/303725/

| Dashboard | URL | Key Insights |
|-----------|-----|-------------|
| Waitlist & Marketing | [1190630](https://us.posthog.com/project/303725/dashboard/1190630) | Pageviews, signups, CTA clicks, conversion funnel |
| User Signup Funnel | [1190631](https://us.posthog.com/project/303725/dashboard/1190631) | Signup funnel, daily signups, role distribution |
| Backend Errors & Health | [1266158](https://us.posthog.com/project/303725/dashboard/1266158) | Error rate, errors by service, OSRM/Redis health, WS disconnections, auth failures, app errors |
| Payments & Billing | [1266159](https://us.posthog.com/project/303725/dashboard/1266159) | Payment success/failure, revenue, driver payouts, weekly billing funnel, cancellation refunds |
| Ride Operations | [1266161](https://us.posthog.com/project/303725/dashboard/1266161) | Rides matched, search success rate, supply vs demand, ride lifecycle funnel |
| Growth & Activation | [1319987](https://us.posthog.com/project/303725/dashboard/1319987) | DAU/WAU, new users, signup funnel, first ride funnel, driver conversion |
| Ride Quality & Experience | [1319988](https://us.posthog.com/project/303725/dashboard/1319988) | No-shows, support tickets, rating distribution, notification delivery, ride lifecycle funnel, support lifecycle funnel, response/resolution times, support volume |
| Feature Adoption | [1319989](https://us.posthog.com/project/303725/dashboard/1319989) | Assistant sessions, live tracking usage, voice messages, tab navigation, notification open rate |

---

## Implementation Guide

### Backend Pattern
```python
from app.services.analytics import capture as analytics_capture

# After the action succeeds:
analytics_capture("event_name", str(user.id), {
    "property": value,
})
```
The analytics service is fire-and-forget — never throws or blocks.

### Mobile Pattern
```typescript
import { analytics } from '@/lib/analytics';

// Define in lib/analytics.ts:
eventName: (param: string) => {
  posthogClient?.capture("event_name", { param });
},

// Wire in component:
analytics.eventName(value);
```

### Web Pattern
```typescript
import { analytics } from "@/lib/analytics";

// Define in lib/analytics.tsx:
eventName: (param: string) => {
  if (posthogInitialized) posthog.capture("event_name", { param });
},

// Wire in component:
analytics.eventName(value);
```
