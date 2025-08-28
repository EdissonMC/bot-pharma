"""
Constants for the Pharmacy Chatbot system.
Centralizes all magic strings and configuration values.
"""

class ConversationStates:
    """Available conversation states"""
    GREETING = "greeting"
    COLLECTING_INFO = "collecting_info"
    QUALIFYING = "qualifying"
    DISCUSSING_SOLUTIONS = "discussing_solutions"
    CLOSING = "closing"
    ERROR = "error"

class FollowupTriggers:
    """Available followup trigger types"""
    EMAIL = "email"
    CALLBACK = "callback"

class Actions:
    """Available next suggested actions"""
    CONTINUE_CONVERSATION = "continue_conversation"
    SCHEDULE_DEMO = "schedule_demo"
    SEND_INFORMATION = "send_information"
    TRANSFER_TO_SPECIALIST = "transfer_to_specialist"

class CustomerTypes:
    """Customer classification types"""
    NEW_LEAD = "new_lead"
    RETURNING = "returning"

class GoodbyeWords:
    """Words that trigger conversation termination"""
    WORDS = ['exit', 'goodbye', 'bye', 'quit', 'salir', 'thanks', 'thank you', 'gracias']

class BotDefaults:
    """Default bot configuration values"""
    REP_NAME = "Kelly"
    FALLBACK_MESSAGE = "I apologize, there was an issue. Could you repeat that?"
    JSON_ERROR_MESSAGE = "I apologize, could you please repeat that? I want to make sure I understand you correctly."
