# CouponCare

CouponCare manages discount coupons, expiry states, reminders, usage history and favourites through a Flask REST API shared by a desktop web client and native Java Android app.

## Setup

```powershell
cd CouponCare
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Set optional environment variables:
- `COUPONCARE_DB`: absolute SQLite database path
- `COUPONCARE_SECRET_KEY`: Flask secret (never commit a real secret)
- `COUPONCARE_DEBUG`: `1` for development

## Run backend and desktop

```powershell
cd backend
python app.py
```

Open `desktop/index.html` in a browser. The desktop config uses `http://127.0.0.1:5000/api`. Android emulator uses `http://10.0.2.2:5000/api`.

## API

- `POST /api/register` `{name,email,password}`
- `POST /api/login` `{email,password}`
- `POST /api/logout`
- `GET /api/dashboard`
- `GET /api/coupons` optional `search`, `brand`, `category`, `sort`
- `POST /api/coupons`
- `GET/PUT/DELETE /api/coupons/<id>`
- `POST /api/coupons/<id>/used` `{used}`
- `POST /api/coupons/<id>/favourite` `{favourite}`
- `GET /api/usage-history`
- `GET /api/calendar`
- `GET/PUT /api/notification-settings`
- `POST /api/reminders/check`
- `GET /api/health`

Protected endpoints require `Authorization: Bearer <token>`.

## Android

The Java project is in `android/`. Open it in Android Studio, install Android SDK 35 and Gradle 8.9+, then:

```powershell
cd android
gradlew.bat assembleDebug
```

The project has no checked-in Gradle wrapper JAR. Android Studio can generate one. A signed release APK requires a keystore and `signingConfigs` in `app/build.gradle`; this environment did not have Gradle or Android SDK tooling, so no APK is claimed as tested.

## Database

`database/couponcare.db` is created automatically by `backend/app.py`. Schema includes users, categories, coupons, usage_history, notification_settings and reminders. Category seed values are Fashion, Electronics, Food, Beauty, Travel, Grocery, Entertainment and Others.

## Validation status

The backend can be tested with `python app.py`, `curl http://127.0.0.1:5000/api/health`, and registration/login API calls. Android build/test requires Android Studio/SDK and a device or emulator. Desktop browser testing requires the Flask server and browser.
