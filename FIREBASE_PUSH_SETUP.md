# Firebase Push Notifications Setup

## 1) Firebase Console

- Create/choose a Firebase project.
- Add Android app with package name: `com.example.jamiki_fund`.
- Download `google-services.json`.
- Place it at: `jamiki_fund/android/app/google-services.json`.

### Detailed Firebase Console steps

1. Open [Firebase Console](https://console.firebase.google.com/) and create/select project.
2. Click **Add app** -> **Android**.
3. Android package name: `com.example.jamiki_fund`.
4. App nickname: any (for example `JamikiFund Android`).
5. Click **Register app**.
6. Download `google-services.json`.
7. Put file into `jamiki_fund/android/app/google-services.json`.
8. In Firebase Console open **Build -> Cloud Messaging**.
9. Make sure Cloud Messaging API is enabled for your project.

## 2) Flutter side

Already integrated in code:
- `firebase_core`
- `firebase_messaging`
- auto token registration to backend after login

Run:

```bash
cd jamiki_fund
flutter pub get
```

## 3) Backend side (FCM send)

Set env vars:

```env
FIREBASE_ENABLED=true
FIREBASE_CREDENTIALS_PATH=/app/firebase-service-account.json
# or (recommended for Railway): full JSON string from service account
# FIREBASE_CREDENTIALS_JSON={"type":"service_account",...}
```

Install new dependency:

```bash
pip install -r backend/requirements.txt
```

## 4) New backend endpoints

- `POST /api/v1/notifications/device-token` — register device token
- `DELETE /api/v1/notifications/device-token` — remove device token
- `POST /api/v1/notifications/test` — send test push to current user

All endpoints require `token` query parameter (session token).

## 4.1) Auto push events (already implemented)

- New comment on user's project -> push to project creator
- New donation on user's project -> push to project creator
- Project approved by admin -> push to project creator

## 5) Test

1. Login from app (token auto registers on backend).
2. Call test endpoint:

```bash
curl -X POST "https://<your-backend>/api/v1/notifications/test?token=<session_token>"
```

3. Notification should appear on device.
