"""
Session Data Manager for the Pharmacy Chatbot system.
Handles updating and managing conversation session data.
"""
from typing import Dict, Any
from datetime import datetime
from .constants import CustomerTypes

class SessionDataManager:
    """Manages session data updates and validation"""
    
    @staticmethod
    def update_session_data(session, extracted_data: Dict[str, Any]) -> None:
        """
        Update session with newly extracted data.
        
        Args:
            session: ConversationSession object to update
            extracted_data: Dictionary containing extracted data from LLM
        """
        if not extracted_data:
            return
        
        # Update caller name
        if extracted_data.get("caller_name"):
            session.caller_name = extracted_data["caller_name"]
        
        # Update pharmacy data
        SessionDataManager._update_pharmacy_data(session, extracted_data.get("pharmacy_data", {}))
        
        # Update conversation fields
        SessionDataManager._update_conversation_fields(session, extracted_data)
        
        # Update timestamp
        session.last_updated = datetime.now()
    
    @staticmethod
    def _update_pharmacy_data(session, pharmacy_data: Dict[str, Any]) -> None:
        """
        Update pharmacy-specific data in session.
        
        Args:
            session: ConversationSession object
            pharmacy_data: Dictionary containing pharmacy information
        """
        if not pharmacy_data:
            return
            
        if pharmacy_data.get("name"):
            session.pharmacy_data.name = pharmacy_data["name"]
            
        if pharmacy_data.get("location"):
            session.pharmacy_data.location = pharmacy_data["location"]
    
    @staticmethod
    def _update_conversation_fields(session, extracted_data: Dict[str, Any]) -> None:
        """
        Update conversation-specific fields in session.
        
        Args:
            session: ConversationSession object
            extracted_data: Dictionary containing extracted conversation data
        """
        # Map of extracted data fields to session attributes
        field_mapping = {
            "current_volume": "current_volume",
            "specific_needs": "specific_needs", 
            "pain_points": "pain_points",
            "contact_email": "contact_email"
        }
        
        for data_field, session_field in field_mapping.items():
            if extracted_data.get(data_field):
                setattr(session, session_field, extracted_data[data_field])
    
    @staticmethod
    def add_to_conversation_history(session, user_message: str, bot_message: str, followup_trigger: str = None) -> None:
        """
        Add exchange to conversation history.
        
        Args:
            session: ConversationSession object
            user_message: User's message
            bot_message: Bot's response
            followup_trigger: Any followup trigger that was activated
        """
        if not user_message:
            return
            
        exchange = {
            "user": user_message,
            "bot": bot_message,
            "timestamp": datetime.now().isoformat(),
            "followup_trigger": followup_trigger
        }
        
        session.conversation_history.append(exchange)
    
    @staticmethod
    def initialize_session_for_customer(session, phone_number: str, pharmacy_data: Dict[str, Any] = None) -> None:
        """
        Initialize session based on customer type (new/returning).
        
        Args:
            session: ConversationSession object to initialize
            phone_number: Customer's phone number
            pharmacy_data: Existing pharmacy data if returning customer
        """
        session.phone_number = phone_number
        session.created_at = datetime.now()
        
        if pharmacy_data:
            # Returning customer
            session.customer_type = CustomerTypes.RETURNING
            session.pharmacy_data.name = pharmacy_data.get('name', '')
            session.pharmacy_data.location = pharmacy_data.get('city', '')
            session.pharmacy_data.rx_volume = pharmacy_data.get('rxVolume', 0)
        else:
            # New lead
            session.customer_type = CustomerTypes.NEW_LEAD
    
    @staticmethod
    def get_session_summary(session) -> Dict[str, Any]:
        """
        Get comprehensive session summary for debugging/logging.
        
        Args:
            session: ConversationSession object
            
        Returns:
            Dictionary containing session summary
        """
        summary = session.to_dict()
        
        # Add computed fields
        summary['total_exchanges'] = len(session.conversation_history)
        summary['has_email'] = bool(session.contact_email)
        summary['has_pain_points'] = bool(session.pain_points)
        summary['session_duration'] = None
        
        if session.created_at and session.last_updated:
            duration = session.last_updated - session.created_at
            summary['session_duration'] = str(duration)
        
        return summary
