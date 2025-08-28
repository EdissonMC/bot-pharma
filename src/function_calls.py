def mock_send_email(to_email: str, subject: str, body: str) -> str:
    """Mock function to simulate sending an email."""
    print(f"\nEmail would be sent to: {to_email}")
    print(f"Subject: {subject}")
    print(f"Body: {body}")
    return f"Perfect! Email sent to {to_email} with information about our pharmacy solutions."

def mock_schedule_callback(phone: str, datetime: str) -> str:
    """Mock function to simulate scheduling a callback."""
    print(f"\nCallback would be scheduled for: {phone}")
    print(f"DateTime: {datetime}")
    return f"Excellent! Callback scheduled to {phone} {datetime}. Our specialist will contact you soon."
