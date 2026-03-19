"""Firebase Cloud Messaging (FCM) push service."""
import json
import logging
from typing import List

from config import FIREBASE_ENABLED, FIREBASE_CREDENTIALS_PATH, FIREBASE_CREDENTIALS_JSON

logger = logging.getLogger(__name__)

_firebase_app_initialized = False

try:
    import firebase_admin
    from firebase_admin import credentials, messaging
except Exception:  # pragma: no cover
    firebase_admin = None
    credentials = None
    messaging = None


def init_push_service() -> None:
    """Initialize Firebase Admin SDK once."""
    global _firebase_app_initialized

    if _firebase_app_initialized:
        return

    if not FIREBASE_ENABLED:
        logger.info("Push service is disabled (FIREBASE_ENABLED=false)")
        return

    if firebase_admin is None:
        logger.warning("firebase-admin is not installed; push notifications disabled")
        return

    try:
        if FIREBASE_CREDENTIALS_JSON:
            cred_info = json.loads(FIREBASE_CREDENTIALS_JSON)
            cred = credentials.Certificate(cred_info)
        elif FIREBASE_CREDENTIALS_PATH:
            cred = credentials.Certificate(FIREBASE_CREDENTIALS_PATH)
        else:
            logger.warning(
                "Firebase credentials are missing. Set FIREBASE_CREDENTIALS_JSON "
                "or FIREBASE_CREDENTIALS_PATH."
            )
            return

        firebase_admin.initialize_app(cred)
        _firebase_app_initialized = True
        logger.info("Firebase push service initialized")
    except Exception as e:
        logger.error(f"Failed to initialize Firebase push service: {e}")


def send_push_to_tokens(tokens: List[str], title: str, body: str, data: dict | None = None) -> dict:
    """Send push notification to multiple FCM tokens."""
    if not tokens:
        return {"success": 0, "failure": 0}

    if not _firebase_app_initialized or messaging is None:
        logger.warning("Push service is not initialized; skipping push send")
        return {"success": 0, "failure": len(tokens)}

    try:
        message = messaging.MulticastMessage(
            notification=messaging.Notification(title=title, body=body),
            data={k: str(v) for k, v in (data or {}).items()},
            tokens=tokens,
        )
        response = messaging.send_each_for_multicast(message)
        return {
            "success": response.success_count,
            "failure": response.failure_count,
        }
    except Exception as e:
        logger.error(f"Failed to send push notification: {e}")
        return {"success": 0, "failure": len(tokens)}
