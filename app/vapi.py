"""
Vapi integration for making phone calls.
"""
import logging
import time
import requests
from typing import Optional, Dict
from app.config import settings

logger = logging.getLogger(__name__)


class VapiClient:
    """Client for interacting with Vapi API."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Vapi client.
        
        Args:
            api_key: Vapi API key (defaults to settings.vapi_api_key)
        """
        self.api_key = api_key or settings.vapi_api_key
        self.base_url = "https://api.vapi.ai"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def make_call(
        self,
        phone_number: str,
        message: str,
        retry_attempts: Optional[int] = None
    ) -> Dict[str, any]:
        """
        Make a phone call using Vapi.
        
        Args:
            phone_number: Phone number in E.164 format
            message: Message to speak during the call
            retry_attempts: Number of retry attempts (defaults to settings.vapi_retry_attempts)
            
        Returns:
            Dictionary with 'success' (bool) and 'call_id' or 'error' keys
        """
        retry_attempts = retry_attempts or settings.vapi_retry_attempts
        
        for attempt in range(retry_attempts):
            try:
                result = self._initiate_call(phone_number, message)
                if result.get("success"):
                    logger.info(f"Call initiated successfully: {result.get('call_id')}")
                    return result
                else:
                    error = result.get("error", "Unknown error")
                    logger.warning(f"Call initiation failed (attempt {attempt + 1}/{retry_attempts}): {error}")
                    
                    # Exponential backoff
                    if attempt < retry_attempts - 1:
                        wait_time = 2 ** attempt
                        time.sleep(wait_time)
            except Exception as e:
                logger.error(f"Exception during call initiation (attempt {attempt + 1}/{retry_attempts}): {str(e)}")
                if attempt < retry_attempts - 1:
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)
        
        # All retries failed
        error_msg = f"Failed to initiate call after {retry_attempts} attempts"
        logger.error(error_msg)
        return {"success": False, "error": error_msg}
    
    def _initiate_call(self, phone_number: str, message: str) -> Dict[str, any]:
        """
        Make API call to Vapi to initiate a phone call.
        
        Vapi API structure may vary. This implementation supports common patterns:
        - Using assistantId with a serverUrl webhook
        - Direct message parameter
        - Customer phone number in customer.number or to field
        
        Args:
            phone_number: Phone number in E.164 format
            message: Message to speak
            
        Returns:
            Dictionary with call result
        """
        if not self.api_key:
            return {"success": False, "error": "Vapi API key not configured"}
        
        # Vapi API endpoint for creating a call
        # Common endpoints: /call, /calls, /phone/call
        url = f"{self.base_url}/call"
        
        # Build payload - try common Vapi API patterns
        payload = {
            "customer": {
                "number": phone_number
            }
        }
        
        # Add phone number ID if configured
        if settings.vapi_phone_number_id:
            payload["phoneNumberId"] = settings.vapi_phone_number_id
        
        # Add message - Vapi may accept this directly or via assistant/serverUrl
        # Try direct message first, then assistant/serverUrl pattern
        payload["message"] = message
        
        # Alternative: If Vapi requires assistantId, you may need to create an assistant
        # or use a serverUrl webhook that speaks the message
        # For now, we'll try the direct message approach
        
        try:
            response = requests.post(url, json=payload, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            # Try common response field names for call ID
            call_id = (
                data.get("id") or 
                data.get("callId") or 
                data.get("call_id") or
                data.get("data", {}).get("id")
            )
            
            # If call was initiated successfully (even without explicit call_id)
            if response.status_code in [200, 201]:
                return {
                    "success": True,
                    "call_id": call_id,
                    "data": data
                }
            else:
                return {"success": False, "error": f"Unexpected status code: {response.status_code}"}
                
        except requests.exceptions.RequestException as e:
            error_msg = f"Vapi API error: {str(e)}"
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_data = e.response.json()
                    error_msg = error_data.get("message") or error_data.get("error") or error_msg
                    logger.error(f"Vapi API error response: {error_data}")
                except:
                    error_msg = f"HTTP {e.response.status_code}: {error_msg}"
            
            return {"success": False, "error": error_msg}
    
    def check_call_status(self, call_id: str) -> Dict[str, any]:
        """
        Check the status of a call.
        
        Args:
            call_id: Vapi call ID
            
        Returns:
            Dictionary with call status
        """
        if not self.api_key:
            return {"success": False, "error": "Vapi API key not configured"}
        
        url = f"{self.base_url}/call/{call_id}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            return {
                "success": True,
                "status": data.get("status"),
                "data": data
            }
        except requests.exceptions.RequestException as e:
            error_msg = f"Vapi API error: {str(e)}"
            return {"success": False, "error": error_msg}


# Global Vapi client instance
vapi_client = VapiClient()
