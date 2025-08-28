import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    PHARMACY_API_URL = os.getenv("PHARMACY_API_URL", "https://67e14fb758cc6bf785254550.mockapi.io/pharmacies")
    
    # LLM Configuration
    MODEL_NAME = "gpt-3.5-turbo"
    MAX_TOKENS = 500
    TEMPERATURE = 0.7
    
    # Useful additions
    GOODBYE_WORDS = ['exit', 'goodbye', 'bye', 'quit', 'salir', 'thanks', 'thank you', 'gracias']
