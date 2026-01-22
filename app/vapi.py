"""
Vapi integration for making phone calls using the vapi-python library.
"""
import logging
import time
from typing import Optional, Dict
from app.config import settings

try:
    from vapi import Vapi
    VAPI_AVAILABLE = True
    # #region agent log
    with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"A","location":"vapi.py:11","message":"Vapi library import success","data":{{"available":true}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
    # #endregion
except ImportError as e:
    VAPI_AVAILABLE = False
    logging.warning("vapi-python library not installed. Install with: pip install vapi-python")
    # #region agent log
    with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"A","location":"vapi.py:14","message":"Vapi library import failed","data":{{"available":false,"error":str(e)}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
    # #endregion

logger = logging.getLogger(__name__)


class VapiClient:
    """Client for interacting with Vapi API using the vapi-python library."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Vapi client.
        
        Args:
            api_key: Vapi API key (defaults to settings.vapi_api_key)
        """
        if not VAPI_AVAILABLE:
            raise ImportError("vapi-python library is not installed. Install with: pip install vapi-python")
        
        self.api_key = api_key or settings.vapi_api_key
        # #region agent log
        with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"B","location":"vapi.py:32","message":"VapiClient init start","data":{{"has_api_key":bool(self.api_key),"api_key_length":len(self.api_key) if self.api_key else 0}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
        # #endregion
        if not self.api_key:
            logger.warning("Vapi API key not configured")
        
        # Initialize Vapi client
        try:
            self.vapi = Vapi(api_key=self.api_key)
            # #region agent log
            with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"B","location":"vapi.py:38","message":"Vapi client initialized","data":{{"vapi_type":type(self.vapi).__name__,"has_call_attr":hasattr(self.vapi,"call"),"has_calls_attr":hasattr(self.vapi,"calls")}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
            # #endregion
        except Exception as e:
            logger.error(f"Failed to initialize Vapi client: {str(e)}")
            # #region agent log
            with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"B","location":"vapi.py:40","message":"Vapi client init failed","data":{{"error":str(e),"error_type":type(e).__name__}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
            # #endregion
            raise
    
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
        # #region agent log
        with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"C","location":"vapi.py:60","message":"make_call entry","data":{{"phone_number":phone_number,"message_length":len(message),"retry_attempts":retry_attempts}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
        # #endregion
        
        for attempt in range(retry_attempts):
            try:
                result = self._initiate_call(phone_number, message)
                # #region agent log
                with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"C","location":"vapi.py:65","message":"_initiate_call returned","data":{{"success":result.get("success"),"has_call_id":bool(result.get("call_id")),"error":result.get("error")}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
                # #endregion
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
                logger.error(f"Exception during call initiation (attempt {attempt + 1}/{retry_attempts}): {str(e)}", exc_info=True)
                if attempt < retry_attempts - 1:
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)
        
        # All retries failed
        error_msg = f"Failed to initiate call after {retry_attempts} attempts"
        logger.error(error_msg)
        return {"success": False, "error": error_msg}
    
    def _initiate_call(self, phone_number: str, message: str) -> Dict[str, any]:
        """
        Make API call to Vapi to initiate a phone call using the vapi-python library.
        
        Args:
            phone_number: Phone number in E.164 format
            message: Message to speak
            
        Returns:
            Dictionary with call result
        """
        if not self.api_key:
            return {"success": False, "error": "Vapi API key not configured"}
        
        try:
            # Build call parameters
            call_params = {
                "customer": {
                    "number": phone_number
                }
            }
            
            # Add phone number ID if configured
            if settings.vapi_phone_number_id:
                call_params["phoneNumberId"] = settings.vapi_phone_number_id
            
            # Vapi requires either assistantId or serverUrl
            # If assistant_id is configured, use it
            if settings.vapi_assistant_id:
                call_params["assistantId"] = settings.vapi_assistant_id
            else:
                # If no assistant, we need to use serverUrl with a webhook
                # For now, try to create a call with message in the payload
                # Note: This may not work - Vapi typically requires assistantId or serverUrl
                # The message will need to be handled by the assistant or webhook
                logger.warning("No assistant_id configured. Call may fail. Vapi requires either assistantId or serverUrl.")
                # Try to include message - this may not be supported directly
                call_params["message"] = message
            
            # #region agent log
            with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"C,D","location":"vapi.py:103","message":"_initiate_call start","data":{{"call_params":call_params,"has_assistant_id":bool(settings.vapi_assistant_id)}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
            # #endregion
            
            # Create the call using the library
            # Try different API patterns based on library structure
            call = None
            method_used = None
            if hasattr(self.vapi, 'call') and hasattr(self.vapi.call, 'create'):
                call = self.vapi.call.create(**call_params)
                method_used = "vapi.call.create"
            elif hasattr(self.vapi, 'calls') and hasattr(self.vapi.calls, 'create'):
                call = self.vapi.calls.create(**call_params)
                method_used = "vapi.calls.create"
            elif hasattr(self.vapi, 'create_call'):
                call = self.vapi.create_call(**call_params)
                method_used = "vapi.create_call"
            else:
                # Fallback: try direct attribute access
                # #region agent log
                with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"F","location":"vapi.py:137","message":"No call method found","data":{{"vapi_attrs":dir(self.vapi)}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
                # #endregion
                raise AttributeError("Could not find call creation method in Vapi client")
            
            # #region agent log
            with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"C,D,F","location":"vapi.py:139","message":"Call created","data":{{"method_used":method_used,"call_type":type(call).__name__,"call_repr":str(call)[:200]}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
            # #endregion
            
            # Extract call ID from response
            call_id = None
            call_data = None
            
            if hasattr(call, 'id'):
                call_id = call.id
            elif hasattr(call, 'data'):
                call_data = call.data if isinstance(call.data, dict) else call.data
                call_id = call_data.get('id') if isinstance(call_data, dict) else None
            elif isinstance(call, dict):
                call_data = call
                call_id = call.get('id') or call.get('callId')
            else:
                # Try to get call as dict/object
                try:
                    call_data = dict(call) if hasattr(call, '__dict__') else call
                    if isinstance(call_data, dict):
                        call_id = call_data.get('id') or call_data.get('callId')
                except:
                    call_data = str(call)
            
            result = {
                "success": True,
                "call_id": call_id,
                "data": call_data or call
            }
            # #region agent log
            with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"C,D","location":"vapi.py:164","message":"_initiate_call success","data":{{"call_id":call_id,"has_data":bool(call_data)}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
            # #endregion
            return result
            
        except Exception as e:
            error_msg = f"Vapi API error: {str(e)}"
            logger.error(f"Failed to create call: {error_msg}", exc_info=True)
            # #region agent log
            with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"C","location":"vapi.py:167","message":"_initiate_call exception","data":{{"error":str(e),"error_type":type(e).__name__}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
            # #endregion
            
            # Try to extract more detailed error information
            if hasattr(e, 'response'):
                try:
                    if hasattr(e.response, 'json'):
                        error_data = e.response.json()
                        error_msg = error_data.get("message") or error_data.get("error") or error_msg
                except:
                    pass
            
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
        
        try:
            # Try different API patterns for getting call status
            call = None
            if hasattr(self.vapi, 'call') and hasattr(self.vapi.call, 'get'):
                call = self.vapi.call.get(call_id)
            elif hasattr(self.vapi, 'calls') and hasattr(self.vapi.calls, 'get'):
                call = self.vapi.calls.get(call_id)
            elif hasattr(self.vapi, 'get_call'):
                call = self.vapi.get_call(call_id)
            else:
                raise AttributeError("Could not find call retrieval method in Vapi client")
            
            status = None
            call_data = None
            
            if hasattr(call, 'status'):
                status = call.status
            elif hasattr(call, 'data'):
                call_data = call.data if isinstance(call.data, dict) else call.data
                status = call_data.get('status') if isinstance(call_data, dict) else None
            elif isinstance(call, dict):
                call_data = call
                status = call.get('status')
            else:
                try:
                    call_data = dict(call) if hasattr(call, '__dict__') else call
                    if isinstance(call_data, dict):
                        status = call_data.get('status')
                except:
                    call_data = str(call)
            
            return {
                "success": True,
                "status": status,
                "data": call_data or call
            }
        except Exception as e:
            error_msg = f"Vapi API error: {str(e)}"
            logger.error(f"Failed to get call status: {error_msg}")
            return {"success": False, "error": error_msg}


# Global Vapi client instance (will be None if library not available)
vapi_client = None
if VAPI_AVAILABLE:
    try:
        vapi_client = VapiClient()
        # #region agent log
        with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"B","location":"vapi.py:240","message":"Global vapi_client initialized","data":{{"success":True}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
        # #endregion
    except Exception as e:
        logger.error(f"Failed to initialize global Vapi client: {str(e)}")
        vapi_client = None
        # #region agent log
        with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"B","location":"vapi.py:243","message":"Global vapi_client init failed","data":{{"error":str(e)}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
        # #endregion
else:
    # #region agent log
    with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"A","location":"vapi.py:245","message":"Global vapi_client not initialized - library unavailable","data":{{"VAPI_AVAILABLE":False}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
    # #endregion