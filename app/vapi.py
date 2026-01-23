"""
Vapi integration for making outbound reminder calls using the Vapi REST API.
"""
import logging
from typing import Optional, Dict, Any

import requests

from app.config import settings

logger = logging.getLogger(__name__)


# Note: Using REST API directly as vapi_python package doesn't support outbound calls
def trigger_outbound_call(
    phone_number: str, message: str, reminder_id: int
) -> Dict[str, Any]:
    """
    Triggers an outbound call using Vapi's REST API.

    Uses a transient assistant so each call can have a unique reminder message.
    """
    if not settings.vapi_api_key:
        err = "Vapi API key not configured. Check VAPI_API_KEY."
        logger.error(err)
        return {"success": False, "error": err}

    try:
        url = "https://api.vapi.ai/calls"
        headers = {
            "Authorization": f"Bearer {settings.vapi_api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "phoneNumberId": settings.vapi_phone_number_id,
            "customer": {"number": phone_number},
            "assistant": {
                "firstMessage": message,
                "model": {
                    "provider": "openai",
                    "model": "gpt-4o",
                    "messages": [
                        {
                            "role": "system",
                            "content": "Speak this reminder clearly."
                        }
                    ],
                },
            },
            "metadata": {"reminder_id": str(reminder_id)},
        }
        response = requests.post(url, headers=headers, json=data)
        if response.status_code == 201:
            call_data = response.json()
            call_id = call_data.get("id")
            logger.info(
                "Vapi call created for reminder %s: %s", reminder_id, call_id
            )
            return {"success": True, "call_id": call_id, "call": call_data}
        else:
            error_msg = f"Failed to create call: {response.status_code} - {response.text}"
            logger.error(error_msg)
            return {"success": False, "error": error_msg}
    except Exception as e:
        logger.error(
            "Error triggering Vapi call for reminder %s: %s",
            reminder_id,
            e,
            exc_info=True,
        )
        return {"success": False, "error": str(e)}