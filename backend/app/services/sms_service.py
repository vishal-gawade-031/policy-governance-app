import os
import logging
from typing import Dict, Any
import httpx
from sqlalchemy.orm import Session
from backend.app.models.models import LoanNotification

logger = logging.getLogger(__name__)


SMS_TEMPLATES = {
    "APPLICATION_SUBMITTED": {
        "en": "Crop Loan Application {app_id} submitted for INR {amount}. Track status in the Farmer Loan Portal.",
        "kn": "ಬೆಳೆ ಸಾಲದ ಅರ್ಜಿ {app_id} (INR {amount}) ಸಲ್ಲಿಸಲಾಗಿದೆ. ರೈತ ಸಾಲ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಸ್ಥಿತಿಯನ್ನು ಪರಿಶೀಲಿಸಿ.",
    },
    "DOCUMENTS_MISSING": {
        "en": "Action Required: Application {app_id} needs missing or unclear documents ({details}). Please upload via portal.",
        "kn": "ಗಮನಿಸಿ: ಅರ್ಜಿ {app_id} ಗೆ ದಾಖಲೆಗಳು ಅಪೂರ್ಣವಾಗಿವೆ ({details}). ದಯವಿಟ್ಟು ಪೋರ್ಟಲ್ ಮೂಲಕ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
    },
    "UNDER_VERIFICATION": {
        "en": "Update: Crop Loan Application {app_id} is now Under Verification by cooperative society staff.",
        "kn": "ಮಾಹಿತಿ: ನಿಮ್ಮ ಬೆಳೆ ಸಾಲದ ಅರ್ಜಿ {app_id} ಸಹಕಾರಿ ಸಂಘದ ಸಿಬ್ಬಂದಿಯಿಂದ ಪರಿಶೀಲನೆಯಲ್ಲಿದೆ.",
    },
    "LOAN_APPROVED": {
        "en": "Good News: Crop Loan {app_id} has been APPROVED for INR {amount} at {rate}% p.a. Download your Sanction Letter.",
        "kn": "ಶುಭ ಸುದ್ದಿ: ಬೆಳೆ ಸಾಲ {app_id} (INR {amount}, ಬಡ್ಡಿ {rate}%) ಮಂಜೂರಾಗಿದೆ. ಮಂಜೂರಾತಿ ಪತ್ರವನ್ನು ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ.",
    },
    "LOAN_REJECTED": {
        "en": "Update: Crop Loan Application {app_id} was not approved. Reason: {details}. Contact society office for details.",
        "kn": "ಮಾಹಿತಿ: ಬೆಳೆ ಸಾಲದ ಅರ್ಜಿ {app_id} ತಿರಸ್ಕರಿಸಲ್ಪಟ್ಟಿದೆ. ಕಾರಣ: {details}. ಹೆಚ್ಚಿನ ಮಾಹಿತಿಗಾಗಿ ಸಂಘವನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    },
    "LOAN_DISBURSED": {
        "en": "Simulated Demo Credit: INR {amount} credited to demo account {account} for Loan {app_id} (Ref: {txn_id}).",
        "kn": "ಡೆಮೊ ಬ್ಯಾಂಕ್ ಜಮೆ: ಸಾಲ {app_id} ಗಾಗಿ INR {amount} ನಿಮ್ಮ ಡೆಮೊ ಖಾತೆ {account} ಗೆ ಜಮೆಯಾಗಿದೆ (Ref: {txn_id}).",
    },
}


class SMSNotificationService:
    """
    Bilingual (English + Kannada) SMS notification service.
    Uses external SMS gateway ONLY when explicitly configured with valid credentials;
    defaults to simulated SMS logging for development and academic evaluation.
    """

    @staticmethod
    def send_event_notification(
        db: Session,
        application,
        event_type: str,
        context: Dict[str, Any] | None = None,
        language: str = "en",
    ) -> LoanNotification:
        ctx = {
            "app_id": application.application_id,
            "amount": f"{float((context or {}).get('amount', application.requested_amount or 0)):,.2f}",
            "rate": (context or {}).get("rate", "12.0"),
            "details": (context or {}).get("details", "Refer to staff remarks"),
            "account": (context or {}).get("account", "XXXXXX0000"),
            "txn_id": (context or {}).get("txn_id", "SIM-TXN"),
        }

        tpl = SMS_TEMPLATES.get(event_type, SMS_TEMPLATES["UNDER_VERIFICATION"])
        msg_en = tpl["en"].format(**ctx)
        msg_kn = tpl["kn"].format(**ctx)

        gateway_enabled = os.getenv("SMS_GATEWAY_ENABLED", "false").lower() == "true"
        gateway_url = os.getenv("SMS_GATEWAY_URL", "").strip()
        gateway_key = os.getenv("SMS_GATEWAY_API_KEY", "").strip()

        delivery_mode = "SIMULATED_SMS"
        delivery_status = "SENT_SIMULATED"

        if gateway_enabled and gateway_url and gateway_key and application.phone:
            try:
                with httpx.Client(timeout=5.0) as client:
                    res = client.post(
                        gateway_url,
                        headers={"Authorization": f"Bearer {gateway_key}"},
                        json={
                            "to": application.phone,
                            "message": msg_kn if language == "kn" else msg_en,
                        },
                    )
                if 200 <= res.status_code < 300:
                    delivery_mode = "GATEWAY_SMS"
                    delivery_status = "SENT_GATEWAY"
                else:
                    delivery_mode = "GATEWAY_SMS"
                    delivery_status = "FAILED_FALLBACK_SIMULATED"
            except Exception as exc:
                logger.warning("SMS gateway call failed; recorded as simulated fallback: %s", exc)
                delivery_mode = "SIMULATED_SMS"
                delivery_status = "SENT_SIMULATED"

        phone = application.phone or "98XXXX0000"
        digits = "".join(ch for ch in phone if ch.isdigit())
        phone_masked = f"{digits[:2]}XXXX{digits[-4:]}" if len(digits) >= 6 else "98XXXX0000"

        notif = LoanNotification(
            loan_application_id=application.id,
            user_id=application.user_id,
            phone_masked=phone_masked,
            event_type=event_type,
            language=language or "both",
            message_en=msg_en,
            message_kn=msg_kn,
            delivery_mode=delivery_mode,
            delivery_status=delivery_status,
        )
        db.add(notif)
        return notif
