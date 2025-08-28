#!/usr/bin/env python3
"""
Interactive Demo: LLM vs LLM Conversation Simulation
Simulates a realistic phone call between Pharmesol sales bot and a virtual pharmacy client
"""

#from src.chatbot import PharmacyBot
from src.chatbot import PharmacyBot
from src.llm import LLMHandler
import time

class VirtualClient:
    """Simulates a pharmacy client calling Pharmesol"""
    
    def __init__(self, persona):
        self.llm = LLMHandler()
        self.persona = persona
        self.conversation_history = []
    
    def generate_response(self, bot_message):
        """Generate client response based on persona and bot message"""
        
        # Build conversation context
        history_str = ""
        if self.conversation_history:
            history_str = "\\n".join([
                f"Bot: {msg['bot']}\\nYou: {msg['client']}" 
                for msg in self.conversation_history[-3:]
            ])
        
        prompt = f"""
        {self.persona}
        
        CONVERSATION HISTORY:
        {history_str}
        
        PHARMESOL BOT JUST SAID: "{bot_message}"
        
        CONVERSATION PROGRESSION LOGIC:
        - EARLY STAGE: Share your pain points, ask clarifying questions, show interest
        - MIDDLE STAGE: Provide specific details about your pharmacy (volume, location, challenges)
        - LATE STAGE: Once you've shared key info, move toward next steps (demo, email, callback)
        
        INFORMATION YOU SHOULD SHARE PROGRESSIVELY:
        1. Your role and pharmacy name
        2. Current challenges/pain points
        3. Pharmacy volume and location details
        4. Specific questions about solutions
        5. Interest in next steps (demo/information)
        
        REALISTIC CONVERSATION FLOW:
        - If you haven't shared basic info yet → Introduce yourself and main problem
        - If bot asks specific questions → Answer directly and add relevant context
        - If you've shared 3-4 key details → Start showing readiness for next steps
        - If bot offers demo/email and you have enough info → Accept or ask for email first
        - Be natural: real people ask questions before committing to demos
        
        REALISTIC BEHAVIORS:
        - Ask about costs, timeline, implementation when interested
        - Request email information before agreeing to demos (common business practice)
        - Show slight hesitation before big commitments (realistic for business decisions)
        - Thank the bot when they provide helpful information
        - Clarify details that matter to your specific situation
        
        RESPOND AS THE PHARMACY PERSON (1-2 sentences max, be natural and business-like):
        """
        
        response = self.llm.generate_response(prompt)
        
        # Clean response and add to history
        client_response = response.strip().strip('"')
        self.conversation_history.append({
            "bot": bot_message,
            "client": client_response
        })
        
        return client_response

def should_end_conversation(client_message, bot_message, turn_count):
    """Determine if conversation should end - improved logic"""
    
    # Strong ending signals from CLIENT (definitive closures)
    client_end_phrases = [
        "goodbye", "bye", "talk to you later", "have a great day",
        "that's all i needed", "i'll be in touch", "sounds perfect, goodbye",
        "thank you, that's all", "bye for now", "i'll wait for that email",
        "perfect, send me that information", "excellent, i'll expect your email",
        "great, i'll look forward to the demo", "that covers everything",
        "i think that's all the information i need"
    ]
    
    # Client explicitly requests next steps (natural conversation progression)
    client_next_step_requests = [
        "can you send me", "could you email me", "can you email me", "i'd like to receive",
        "can we schedule", "let's set up", "i'm ready for", "could you send me",
        "send me the information", "email me the details", "i'd like a demo",
        "can we arrange a demonstration", "let's schedule that demo",
        "send me more details", "email me more details", "more information"
    ]
    
    # Strong ending signals from client
    for phrase in client_end_phrases:
        if phrase in client_message.lower():
            return True
    
    # Client requests next steps
    for phrase in client_next_step_requests:
        if phrase in client_message.lower():
            return True
    
    # End if bot provides follow-up confirmation AND client acknowledges positively
    bot_followup_confirmations = [
        "perfect! email sent", "excellent! callback scheduled", 
        "i've sent you detailed information", "you should receive it within",
        "our specialist will reach out within", "i'll email you the details",
        "i can send you information", "let me email you"
    ]
    
    client_positive_acknowledgments = [
        "perfect, thank you", "excellent", "great", "sounds good", 
        "that works", "i appreciate that", "looking forward to it"
    ]
    
    # End only if bot confirms action AND client acknowledges positively
    bot_confirmed_followup = any(phrase in bot_message.lower() for phrase in bot_followup_confirmations)
    client_acknowledged_positively = any(phrase in client_message.lower() for phrase in client_positive_acknowledgments)
    
    if bot_confirmed_followup and client_acknowledged_positively:
        return True
    
    # End after very extended conversation (increased threshold)
    if turn_count >= 18:
        return True
        
    return False

def run_conversation_demo(scenario_name, phone_number, client_persona):
    """Run a single conversation demo"""
    print(f"\\n{'='*60}")
    print(f"🎭 {scenario_name}")
    print(f"{'='*60}")
    
    # Initialize bot and virtual client
    bot = PharmacyBot()
    client = VirtualClient(client_persona)
    
    print(f"📞 Incoming call from: {phone_number}")
    
    # Bot starts the conversation
    bot_response = bot.start_conversation(phone_number)
    print(f"🤖 Pharmesol Bot: {bot_response}")
    
    turn_count = 0
    max_turns = 30  # Increased for longer, more natural conversations
    
    while turn_count < max_turns:
        # Client responds
        client_response = client.generate_response(bot_response)
        print(f"👤 Client: {client_response}")
        
        # Check if conversation should end after client response
        if should_end_conversation(client_response, bot_response, turn_count):
            print("\\n🔚 Conversation naturally concluded")
            break
        
        # Bot responds
        bot_response = bot.process_message(client_response)
        print(f"🤖 Pharmesol Bot: {bot_response}")
        
        turn_count += 1
        
        # Check if conversation should end after bot response (with correct message order)
        if should_end_conversation(client_response, bot_response, turn_count):
            print("\\n🔚 Conversation naturally concluded")
            break
        
        # Small delay for readability
        time.sleep(1)
    
    if turn_count >= max_turns:
        print("\\n⏰ Conversation reached maximum length")
    
    # Show session summary
    session_data = bot.get_session_summary()
    print(f"\\n📊 Session Summary:")
    print(f"   Caller: {session_data.get('caller_name', 'Not provided')}")
    print(f"   Pharmacy: {session_data.get('pharmacy_data', {}).get('name', 'Not provided')}")
    print(f"   Location: {session_data.get('pharmacy_data', {}).get('location', 'Not provided')}")
    print(f"   Volume: {session_data.get('current_volume', 'Not provided')}")
    print(f"   Pain Points: {session_data.get('pain_points', 'Not provided')}")
    print(f"   Email: {session_data.get('contact_email', 'Not provided')}")

def main():
    """Run multiple conversation scenarios"""
    print("🎭 PHARMESOL AI CHATBOT - REALISTIC CONVERSATION SIMULATION")
    print("=" * 80)
    print("Simulating real pharmacy client calls using LLM vs LLM interaction")
    
    # Scenario 1: Established Pharmacy with Call Volume Issues
    scenario1_persona = """
    You are Mike Johnson, operations manager at HealthFirst Pharmacy in New York.
    Your pharmacy processes 3,200 prescriptions per month and is growing rapidly.
    
    CURRENT SITUATION:
    - Your staff handles 80-120 daily calls about prescription status, refill requests
    - Patients constantly interrupt workflow asking "Is my prescription ready?"
    - You're losing efficiency and staff morale is declining
    - Considering AI solutions but need to justify ROI to ownership
    
    PERSONALITY: Professional but stressed, detail-oriented, asks practical questions.
    
    CONVERSATION STRATEGY:
    1. OPENING: Mention you're Mike from HealthFirst, explain call volume crisis
    2. MIDDLE: Share specific numbers (3,200 monthly Rx, 80-120 daily calls)
    3. MIDDLE: Ask about costs, implementation time, staff training needs
    4. LATE: Once you understand the solution, ask for detailed information via email
    5. CLOSING: Request email with pricing, case studies, implementation timeline
    
    KEY INFORMATION TO SHARE:
    - Your name: Mike Johnson, Operations Manager
    - Pharmacy: HealthFirst Pharmacy, New York
    - Volume: 3,200 prescriptions/month, 80-120 daily status calls
    - Pain: Staff overwhelmed, workflow interruptions, morale issues
    - Email: mike.johnson@healthfirstny.com (provide when ready)
    
    REALISTIC BEHAVIOR: Ask detailed questions before committing. Request email info rather than immediate demo.
    """
    
    run_conversation_demo(
        "SCENARIO 1: Established Pharmacy - Call Volume Crisis",
        "+1-555-123-4567",  # This should be recognized as HealthFirst
        scenario1_persona
    )
    
    time.sleep(3)
    
    # Scenario 2: High-Volume Pharmacy Seeking Growth Solutions
    scenario2_persona = """
    You are Dr. Sarah Martinez, owner/pharmacist at Central Valley Pharmacy in Fresno, California.
    Your pharmacy is very successful, processing 8,500 prescriptions monthly.
    
    CURRENT SITUATION:
    - Business growing 20% annually but payment collection struggling
    - Staff spends 3+ hours daily chasing late payments via phone calls
    - Patients forget to pick up ready prescriptions, affecting cash flow
    - Ready to invest in technology for better ROI
    
    PERSONALITY: Business-minded, decisive, data-driven, wants quick results.
    
    CONVERSATION STRATEGY:
    1. OPENING: Introduce as Dr. Martinez from Central Valley Pharmacy, mention growth challenges
    2. EARLY: Share impressive volume (8,500/month) but payment collection issues
    3. MIDDLE: Ask about specific ROI data, implementation timeframe
    4. MIDDLE: Show interest in automation for payment reminders and pickup notifications  
    5. LATE: Request demo when satisfied with solution fit
    6. CLOSING: Provide email and ask to schedule demo within next week
    
    KEY INFORMATION TO SHARE:
    - Your name: Dr. Sarah Martinez, Owner/Pharmacist
    - Pharmacy: Central Valley Pharmacy, Fresno, California
    - Volume: 8,500 prescriptions/month (high volume)
    - Pain: Payment collection issues, staff time on collection calls, pickup delays
    - Email: sarah.martinez@centralvalleyrx.com (provide when ready for demo)
    
    REALISTIC BEHAVIOR: Ask for ROI data and results. Want demo after understanding benefits.
    """
    
    run_conversation_demo(
        "SCENARIO 2: High-Volume Pharmacy - Growth Solutions",
        "+1-555-999-1234",  # New pharmacy number
        scenario2_persona
    )
    
    # time.sleep(3)
    
    # # Scenario 3: Small Pharmacy with Budget Concerns
    # scenario3_persona = """
    # You are Robert Chen, owner of Main Street Pharmacy in Springfield, Missouri.
    # Your pharmacy is small but serves the community well, processing 1,200 prescriptions monthly.
    
    # CURRENT SITUATION:
    # - Only 2 full-time staff including yourself
    # - Getting constant interruptions from simple questions
    # - Tight budget but interested in efficiency improvements
    # - Need to discuss any investment with your business partner (wife)
    
    # PERSONALITY: Cautious, budget-conscious, community-focused, needs to justify investments.
    # GOAL: Understand if solutions work for small pharmacies and get information to review.
    # """
    
    # run_conversation_demo(
    #     "SCENARIO 3: Small Independent Pharmacy - Budget Conscious",
    #     "+1-555-888-5555",  # New pharmacy number
    #     scenario3_persona
    # )
    
    print("\\n" + "="*80)
    print("🎉 ALL CONVERSATION SIMULATIONS COMPLETED!")
    print("="*80)
    print("\\n📈 Simulation Benefits:")
    print("✅ Realistic conversation flows tested")
    print("✅ Natural information extraction validated")
    print("✅ Pain point discovery demonstrated")
    print("✅ Different personality types handled")
    print("✅ Various pharmacy sizes accommodated")
    print("✅ Follow-up scenarios triggered")

if __name__ == "__main__":
    main()
