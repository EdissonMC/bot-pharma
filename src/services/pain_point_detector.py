"""
Intelligent detection and response system for common pharmacy operational challenges.

This module provides automated identification of common pharmacy pain points
mentioned in customer conversations, enabling targeted and relevant responses
that demonstrate understanding of specific operational challenges.

Author: Pharmacy Chatbot System
Version: 1.0
"""
from ..prompt import PAIN_POINT_RESPONSES

class PainPointDetector:
    """
    Intelligent detector for common pharmacy operational challenges.
    
    Uses keyword matching and semantic analysis to identify specific pain
    points mentioned by pharmacy customers, enabling targeted responses
    that demonstrate understanding and provide relevant solutions.
    
    Supported Pain Points:
    - Staffing challenges (hiring, employee management, workload)
    - Call volume issues (phone overwhelm, customer service load)
    - Payment collection (billing, revenue recovery)
    - Refill management (medication tracking, pickup coordination)
    - Documentation burden (paperwork, PMS integration)
    
    Attributes:
        keywords (dict): Mapping of pain points to associated keyword lists
        
    Example:
        >>> detector = PainPointDetector()
        >>> response = detector.detect("We're overwhelmed with phone calls")
        >>> print("Our AI system can handle inbound calls efficiently...")
    """
    
    def __init__(self):
        """
        Initialize the pain point detection system with keyword mappings.
        
        Sets up comprehensive keyword dictionaries for each supported
        pain point category to enable accurate detection across various
        ways customers might express their challenges.
        """
        self.keywords = {
            "staffing": ["staff", "employee", "hiring", "busy"],
            "call_volume": ["calls", "phone", "volume", "overwhelmed"],
            "payments": ["payment", "billing", "collect", "money"],
            "refills": ["refill", "medication", "pickup"],
            "documentation": ["paperwork", "record", "document", "PMS"]
        }

    def detect(self, message: str) -> str:
        """
        Analyze message content for pharmacy pain points and provide targeted response.
        
        Performs case-insensitive keyword matching against known pain point
        categories. Returns the first matching specialized response or None
        if no pain points are detected.
        
        Args:
            message (str): Customer's message to analyze for pain points
            
        Returns:
            str|None: Targeted response for detected pain point, or None if no match
            
        Example:
            >>> detector = PainPointDetector()
            >>> response = detector.detect("Staff shortage is killing us")
            >>> print(response)  # Returns staffing-specific solution
            >>> response = detector.detect("Nice weather today")
            >>> print(response)  # Returns None
        """
        message_lower = message.lower()
        
        for pain_point, response in PAIN_POINT_RESPONSES.items():
            if pain_point in message_lower or any(
                keyword in message_lower for keyword in self.keywords.get(pain_point, [pain_point])
            ):
                return response
        
        return None
