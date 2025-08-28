"""
Simplified Pharmacy Sales Chatbot using LLM Master Prompt approach.

This implementation uses a single master prompt that handles all conversation logic,
data extraction, and flow management through the LLM's intelligence.
"""
import json
from dataclasses import dataclass, asdict
from typing import Optional, List, Dict, Any
from datetime import datetime

from .integration import PharmacyAPI
from .llm import LLMHandler
from .function_calls import mock_send_email, mock_schedule_callback
from .prompt import build_master_prompt


@dataclass
class PharmacyData:
    name: str = ""
    location: str = ""
    rx_volume: int = 0


@dataclass
class ConversationSession:
    customer_type: str = ""
    chat_state: str = ""
    caller_name: str = ""
    phone_number: str = ""
    pharmacy_data: PharmacyData = None
    conversation_history: List[dict] = None
    created_at: Optional[datetime] = None
    last_updated: Optional[datetime] = None
    
    # Additional fields for data collection
    contact_email: str = ""
    specific_needs: str = ""
    pain_points: str = ""
    current_volume: str = ""
    
    def __post_init__(self):
        if self.pharmacy_data is None:
            self.pharmacy_data = PharmacyData()
        if self.conversation_history is None:
            self.conversation_history = []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert session to dictionary for JSON serialization"""
        result = asdict(self)
        if self.created_at:
            result['created_at'] = self.created_at.isoformat()
        if self.last_updated:
            result['last_updated'] = self.last_updated.isoformat()
        return result


class PharmacyBot:
    # Configuration
    DEFAULT_REP_NAME = "Kelly"
    
    def __init__(self):
        self.pharmacy_api = PharmacyAPI()
        self.llm = LLMHandler()
        
        # Session data tracking
        self.session = ConversationSession()
        self.session.created_at = datetime.now()
    
    def start_conversation(self, phone_number: str) -> str:
        """Initialize conversation and provide opening response"""
        self.session.phone_number = phone_number
        
        # Check if returning customer
        pharmacy_data = self.pharmacy_api.get_pharmacy_by_phone(phone_number)
        
        if pharmacy_data:
            self.session.customer_type = "returning"
            self.session.pharmacy_data.name = pharmacy_data.get('name', '')
            self.session.pharmacy_data.location = pharmacy_data.get('city', '')
            self.session.pharmacy_data.rx_volume = pharmacy_data.get('rxVolume', 0)
        else:
            self.session.customer_type = "new_lead"
        
        # Process initial greeting with master prompt
        return self._process_with_master_prompt("")
    
    def process_message(self, user_message: str) -> str:
        """Process user message and return bot response"""
        return self._process_with_master_prompt(user_message)
    
    def _process_with_master_prompt(self, user_message: str) -> str:
        """Core method that handles all conversation logic via LLM"""
        try:
            # Build master prompt with current state
            master_prompt = build_master_prompt(self.DEFAULT_REP_NAME, self.session, user_message)
            
            # Get LLM response
            llm_response = self.llm.generate_response(master_prompt)
            
            # Parse JSON response
            response_data = self._parse_llm_response(llm_response)
            
            # Update session with extracted data
            self._update_session_data(response_data.get("extracted_data", {}))
            
            # Check for follow-up triggers and handle automatically
            followup_trigger = response_data.get("followup_trigger")
            if followup_trigger and followup_trigger in ["email", "callback"]:
                followup_result = self._handle_followup_trigger(followup_trigger)
                if followup_result:
                    # Return the followup result instead of the regular message
                    return followup_result
            
            # Add to conversation history
            if user_message:
                self.session.conversation_history.append({
                    "user": user_message,
                    "bot": response_data.get("message", ""),
                    "timestamp": datetime.now().isoformat(),
                    "followup_trigger": followup_trigger
                })
            
            self.session.last_updated = datetime.now()
            
            return response_data.get("message", "I apologize, there was an issue processing your message.")
            
        except Exception as e:
            print(f"Error in _process_with_master_prompt: {e}")
            return "I apologize, but I'm experiencing some technical difficulties. Could you please repeat that?"

    def _handle_followup_trigger(self, followup_trigger: str) -> Optional[str]:
        """Handle followup triggers automatically"""
        if followup_trigger == "email":
            if self.session.contact_email:
                return self.handle_follow_up("email", self.session.contact_email)
            else:
                return "Perfect! I'll need your email address to send you the information."
        
        elif followup_trigger == "callback":
            if self.session.phone_number:
                return self.handle_follow_up("callback", self.session.phone_number)
            else:
                return "Great! I'll need your phone number to schedule the callback."
        
        return None
    
    def _parse_llm_response(self, llm_response: str) -> Dict[str, Any]:
        """Parse and validate LLM JSON response"""
        try:
            # Clean the response in case there's extra text
            llm_response = llm_response.strip()
            
            # Find JSON content between curly braces
            start_idx = llm_response.find('{')
            end_idx = llm_response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = llm_response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                raise ValueError("No valid JSON found in response")
                
        except (json.JSONDecodeError, ValueError) as e:
            print(f"JSON parsing error: {e}")
            print(f"Raw LLM response: {llm_response}")
            
            # Fallback response
            return {
                "extracted_data": {},
                "conversation_state": "error",
                "next_suggested_action": "continue_conversation",
                "followup_trigger": None,
                "message": "I apologize, could you please repeat that? I want to make sure I understand you correctly."
            }
    
    def _update_session_data(self, extracted_data: Dict[str, Any]):
        """Update session with newly extracted data"""
        if not extracted_data:
            return
        
        # Update caller name
        if extracted_data.get("caller_name"):
            self.session.caller_name = extracted_data["caller_name"]
        
        # Update pharmacy data
        if extracted_data.get("pharmacy_data"):
            pharmacy_info = extracted_data["pharmacy_data"]
            if pharmacy_info.get("name"):
                self.session.pharmacy_data.name = pharmacy_info["name"]
            if pharmacy_info.get("location"):
                self.session.pharmacy_data.location = pharmacy_info["location"]
        
        # Update other fields
        if extracted_data.get("current_volume"):
            self.session.current_volume = extracted_data["current_volume"]
        
        if extracted_data.get("specific_needs"):
            self.session.specific_needs = extracted_data["specific_needs"]
        
        if extracted_data.get("pain_points"):
            self.session.pain_points = extracted_data["pain_points"]
        
        if extracted_data.get("contact_email"):
            self.session.contact_email = extracted_data["contact_email"]
    
    def get_session_summary(self) -> Dict[str, Any]:
        """Get current session data for debugging/logging"""
        return self.session.to_dict()
    
    def handle_follow_up(self, action_type: str, contact_info: str = "") -> str:
        """Handle follow-up actions (email, callback, etc.)"""
        if action_type == "email":
            # Create proper email content for mock function
            subject = f"Pharmesol Solutions for {self.session.pharmacy_data.name or 'Your Pharmacy'}"
            body = f"Hello {self.session.caller_name or 'there'},\\n\\nThank you for your interest in Pharmesol's pharmacy automation solutions.\\n\\nBased on our conversation, I'll follow up with specific information about how we can help reduce your call volume and improve efficiency.\\n\\nBest regards,\\nKelly"
            # Return the mock function result directly to maintain LLM sync
            return mock_send_email(contact_info, subject, body)
        elif action_type == "callback":
            # Return the mock function result directly to maintain LLM sync
            return mock_schedule_callback(contact_info, "within 24 hours")
        else:
            return "Thank you for your interest! We'll be in touch soon with more information about how Pharmesol can help your pharmacy."