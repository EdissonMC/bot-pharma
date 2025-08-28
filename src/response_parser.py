"""
LLM Response Parser for the Pharmacy Chatbot system.
Handles parsing and validation of JSON responses from the LLM.
"""
import json
from typing import Dict, Any
from .error_handler import handle_json_parsing_errors
from .constants import ConversationStates, Actions
from config.config import Config

class LLMResponseParser:
    """Handles parsing and validation of LLM JSON responses"""
    
    @staticmethod
    @handle_json_parsing_errors
    def parse_llm_response(llm_response: str) -> Dict[str, Any]:
        """
        Parse and validate LLM JSON response.
        
        Args:
            llm_response: Raw response string from LLM
            
        Returns:
            Dict containing parsed response data
            
        Raises:
            ValueError: If no valid JSON found in response
            json.JSONDecodeError: If JSON is malformed
        """
        # Clean the response in case there's extra text
        llm_response = llm_response.strip()
        
        # Find JSON content between curly braces
        start_idx = llm_response.find('{')
        end_idx = llm_response.rfind('}') + 1
        
        if start_idx == -1 or end_idx == -1:
            raise ValueError("No valid JSON found in response")
        
        json_str = llm_response[start_idx:end_idx]
        parsed_response = json.loads(json_str)
        
        # Validate required fields
        LLMResponseParser._validate_response_structure(parsed_response)
        
        return parsed_response
    
    @staticmethod
    def _validate_response_structure(response: Dict[str, Any]) -> None:
        """
        Validate that response contains required fields.
        
        Args:
            response: Parsed JSON response
            
        Raises:
            ValueError: If required fields are missing
        """
        required_fields = [
            "extracted_data",
            "conversation_state", 
            "next_suggested_action",
            "followup_trigger",
            "message"
        ]
        
        for field in required_fields:
            if field not in response:
                raise ValueError(f"Missing required field: {field}")
        
        # Validate enum values
        valid_states = [
            ConversationStates.GREETING,
            ConversationStates.COLLECTING_INFO,
            ConversationStates.QUALIFYING,
            ConversationStates.DISCUSSING_SOLUTIONS,
            ConversationStates.CLOSING,
            ConversationStates.ERROR
        ]
        
        if response["conversation_state"] not in valid_states:
            print(f"Warning: Invalid conversation_state: {response['conversation_state']}")
        
        valid_actions = [
            Actions.CONTINUE_CONVERSATION,
            Actions.SCHEDULE_DEMO,
            Actions.SEND_INFORMATION,
            Actions.TRANSFER_TO_SPECIALIST
        ]
        
        if response["next_suggested_action"] not in valid_actions:
            print(f"Warning: Invalid next_suggested_action: {response['next_suggested_action']}")
    
    @staticmethod
    def create_error_response(error_message: str = None) -> Dict[str, Any]:
        """
        Create a standard error response structure.
        
        Args:
            error_message: Custom error message, uses default if None
            
        Returns:
            Dict with standard error response structure
        """
        return {
            "extracted_data": {},
            "conversation_state": ConversationStates.ERROR,
            "next_suggested_action": Actions.CONTINUE_CONVERSATION,
            "followup_trigger": None,
            "message": error_message or Config.JSON_ERROR_MESSAGE
        }
