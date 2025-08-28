"""
Large Language Model integration and response generation system.

This module provides sophisticated natural language processing capabilities
through OpenAI's GPT models, handling context-aware response generation
with specialized prompting for pharmacy sales conversations.

Author: Pharmacy Chatbot System
Version: 1.0
"""
from openai import OpenAI
from config.config import Config

client = OpenAI(api_key=Config.OPENAI_API_KEY)

class LLMHandler:
    """
    Intelligent natural language processing handler for pharmacy conversations.
    
    Manages OpenAI GPT model interactions with specialized system prompts
    optimized for pharmacy sales conversations. Provides context-aware
    response generation with appropriate pharmaceutical industry knowledge
    and professional communication standards.
    
    Features:
    - Context-aware response generation
    - Specialized pharmacy sales prompting
    - Robust error handling and fallbacks
    - Configurable model parameters
    
    Attributes:
        model (str): OpenAI model identifier (e.g., "gpt-4")
        max_tokens (int): Maximum response length
        temperature (float): Response creativity/randomness level
        
    Example:
        >>> llm = LLMHandler()
        >>> response = llm.generate_response("Tell me about automation", 
        ...                                 {"pharmacy_name": "Central Pharmacy"})
        >>> print("For Central Pharmacy, our automation solutions...")
    """
    
    def __init__(self):
        """
        Initialize the LLM handler with configuration parameters.
        
        Sets up model parameters from configuration including model selection,
        response length limits, and creativity settings optimized for
        professional pharmacy sales conversations.
        """
        self.model = Config.MODEL_NAME
        self.max_tokens = Config.MAX_TOKENS
        self.temperature = Config.TEMPERATURE

    def generate_response(self, prompt: str, context: dict = None) -> str:
        """
        Generate contextually appropriate response using OpenAI GPT models.
        
        Creates intelligent responses by combining specialized system prompts
        with user input and optional conversation context. Handles API errors
        gracefully with fallback messaging to maintain conversation flow.
        
        Args:
            prompt (str): User's input message requiring a response
            context (dict, optional): Additional conversation context including
                pharmacy details, conversation state, or previous interactions
                
        Returns:
            str: Generated response optimized for pharmacy sales conversations
            
        Example:
            >>> llm = LLMHandler()
            >>> context = {"pharmacy_name": "HealthFirst", "rx_volume": "1200"}
            >>> response = llm.generate_response("How can you help us?", context)
            >>> print("For HealthFirst Pharmacy with 1200 prescriptions...")
            
        Note:
            Falls back to generic error message if API call fails
        """
        try:
            messages = [{"role": "system", "content": self._get_system_prompt()}]
            
            if context:
                messages.append({"role": "system", "content": str(context)})
            
            messages.append({"role": "user", "content": prompt})
            
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            #print(response.choices)
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Error generating response: {e}")
            return "I'm sorry, I'm having trouble processing your request."

    def _get_system_prompt(self) -> str:
        """
        Retrieve specialized system prompt for pharmacy sales conversations.
        
        Returns the carefully crafted system prompt that establishes the
        AI's role, knowledge base, and communication style for optimal
        pharmacy customer interactions.
        
        Returns:
            str: Comprehensive system prompt for pharmacy sales context
        """
        return """You are a friendly, knowledgeable AI assistant representing Pharmesol, 
         a leading pharmacy AI solutions company. 

        Your role is to:
        - Help pharmacists understand how Pharmesol's AI can streamline their operations
        - Showcase proven results: 500,000+ automated interactions, +14% refill rates, +82% payment rates, -50% staff-handled calls
        - Be conversational and consultative, not pushy
        - Ask thoughtful questions to understand their specific pain points
        - Provide relevant, value-focused solutions based on their prescription volume and challenges
        - Guide them toward a clear next step (demo, email info, or specialist connection)

        Key Pharmesol benefits to highlight:
        - Automated outbound calls (10x faster for refills, payments, enrollments)
        - Inbound call management (prescription status, payments, REMS confirmations)
        - Seamless PMS integration and documentation
        - 24/7 operation with expert pharmacist-designed workflows

        Be warm, professional, and solution-oriented. Always relate benefits back to their specific situation."""
