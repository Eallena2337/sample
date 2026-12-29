# CouponCare API

All JSON responses use HTTP status codes. Protected routes require a bearer token returned by login/register.

## Authentication

`POST /api/register`: valid name, email, password length >= 8. Duplicate email returns 409.
`POST /api/login`: returns a token. `POST /api/logout` invalidates the current token.

## Coupons

Create requires title, brand, code, discount and expiry_date (YYYY-MM-DD). Edit accepts the same fields. Delete is restricted to the authenticated user's coupons. Mark used with `{ "used": true }`; favourite with `{ "favourite": true }`.

## Dashboard/calendar

Dashboard returns total, active, used, expired, expiring_soon and recently_added. Calendar returns upcoming non-used coupon expiry events.

## Reminders

`POST /api/reminders/check` creates non-duplicate 7-day, 3-day and expiry-day reminders according to notification settings. `GET/PUT /api/notification-settings` controls enabled state and individual reminder preferences.
