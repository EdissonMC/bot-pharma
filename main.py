
from src.chatbot import PharmacyBot
from config.config import Config

def main():
    # SIEMPRE empezar limpio - perfecto para testing
    phone_number = "+1-555-999-9999"  # Example number
    bot = PharmacyBot()
    
    # Start conversation
    print("\n===================== Nueva conversación =====================")
    response = bot.start_conversation(phone_number)
    print("Bot:", response)
    
    # Simulate interaction
    while True:
        user_input = input("\nUsuario: ").strip()
        
        # Improved exit detection using Config constants
        if any(word in user_input.lower() for word in Config.GOODBYE_WORDS):
            print("\nBot: Thank you for contacting Pharmesol! See you soon!")
            break
            
        response = bot.process_message(user_input)
        print("\nBot:", response)

if __name__ == "__main__":
    main()
