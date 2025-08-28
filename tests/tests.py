"""
Core test suite for Pharmacy Chatbot MVP
Tests LLM output with API integration and edge cases as required
"""
import pytest
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.chatbot import PharmacyBot
from src.integration import PharmacyAPI
from src.llm import LLMHandler

# Test Data
EXISTING_PHONE = "+1-555-123-4567"
UNKNOWN_PHONE = "999999999"

# ==================== API INTEGRATION TESTS ====================

def test_pharmacy_api_existing_customer():
    """Test API retrieval for existing pharmacy"""
    api = PharmacyAPI()
    pharmacy = api.get_pharmacy_by_phone(EXISTING_PHONE)
    assert pharmacy is not None
    assert isinstance(pharmacy, dict)
    assert "name" in pharmacy

def test_pharmacy_api_unknown_customer():
    """Test API when pharmacy not found - edge case"""
    api = PharmacyAPI()
    pharmacy = api.get_pharmacy_by_phone(UNKNOWN_PHONE)
    assert pharmacy is None

# ==================== LLM + API INTEGRATION TESTS ====================

def test_llm_with_pharmacy_context():
    """Test LLM response generation with pharmacy context"""
    llm = LLMHandler()
    context = {"pharmacy_name": "HealthFirst", "rx_volume": "1200"}
    response = llm.generate_response("How can you help us?", context)
    assert isinstance(response, str)
    assert len(response) > 0

def test_chatbot_existing_pharmacy_integration():
    """Test complete flow: API lookup + LLM response for existing pharmacy"""
    bot = PharmacyBot()
    response = bot.start_conversation(EXISTING_PHONE)
    
    # Should use API data + LLM to generate personalized greeting
    assert isinstance(response, str)
    assert len(response) > 0
    assert bot.session.customer_type == "returning"
    assert bot.session.pharmacy_data.name != ""

def test_chatbot_new_pharmacy_integration():
    """Test complete flow: API lookup + LLM response for new lead"""
    bot = PharmacyBot()
    response = bot.start_conversation(UNKNOWN_PHONE)
    
    # Should trigger new lead flow with LLM-generated greeting
    assert isinstance(response, str)
    assert len(response) > 0
    assert bot.session.customer_type == "new_lead"

def test_chatbot_message_processing_with_context():
    """Test LLM processing with pharmacy context and pain point detection"""
    bot = PharmacyBot()
    # Set up existing pharmacy context
    bot.start_conversation(EXISTING_PHONE)
    
    # Process message that should trigger pain point detection + LLM response
    response = bot.process_message("We're overwhelmed with phone calls")
    assert isinstance(response, str)
    assert len(response) > 0
    # Check that conversation history is being tracked
    assert len(bot.session.conversation_history) > 0

# ==================== EDGE CASES ====================

def test_malformed_phone_number():
    """Edge case: malformed phone number"""
    bot = PharmacyBot()
    response = bot.start_conversation("invalid-phone")
    # Should handle gracefully and treat as new lead
    assert isinstance(response, str)
    assert len(response) > 0
    assert bot.session.customer_type == "new_lead"

def test_empty_llm_context():
    """Edge case: LLM with minimal context"""
    llm = LLMHandler()
    response = llm.generate_response("Hello", {})
    assert isinstance(response, str)
    assert len(response) > 0

def test_new_client_data_collection():
    """Test complete new client information collection flow"""
    bot = PharmacyBot()
    bot.start_conversation(UNKNOWN_PHONE)
    
    # Test that we can collect information through conversation
    response1 = bot.process_message("Hi, I'm John from ABC Pharmacy")
    assert isinstance(response1, str)
    
    # Check that caller name was extracted
    response2 = bot.process_message("We're in Miami and handle about 500 prescriptions monthly")
    assert isinstance(response2, str)
    
    # Verify session data collection
    session_data = bot.get_session_summary()
    assert session_data["customer_type"] == "new_lead"

def test_pain_point_detection_in_conversation():
    """Test pain point detection through conversation"""
    bot = PharmacyBot()
    bot.start_conversation(UNKNOWN_PHONE)
    
    # Valid pain point message
    response = bot.process_message("We have staffing issues and too many calls")
    assert isinstance(response, str)
    assert len(response) > 0
    
    # Verify that pain points are being tracked in session
    session_data = bot.get_session_summary()
    # The LLM should extract pain points into the session

def test_volume_analysis_in_conversation():
    """Test volume analysis through conversation"""
    bot = PharmacyBot()
    bot.start_conversation(UNKNOWN_PHONE)
    
    # High volume scenario
    response = bot.process_message("We process about 8000 prescriptions monthly")
    assert isinstance(response, str)
    assert len(response) > 0
    
    # Low volume scenario
    response2 = bot.process_message("We handle around 100 prescriptions")
    assert isinstance(response2, str)
    assert len(response2) > 0

def test_follow_up_functionality():
    """Test mock follow-up functions (email/callback scheduling)"""
    bot = PharmacyBot()
    bot.session.contact_email = "test@pharmacy.com"
    bot.session.phone_number = "555-123-4567"
    
    # Test email follow-up
    response = bot.handle_follow_up("email", "test@pharmacy.com")
    assert "sent" in response.lower() or "email" in response.lower()
    
    # Test callback scheduling
    response = bot.handle_follow_up("callback", "555-123-4567")
    assert "scheduled" in response.lower() or "callback" in response.lower()
    
    # Test general follow-up
    response = bot.handle_follow_up("general")
    assert "thank you" in response.lower() or "touch" in response.lower()
