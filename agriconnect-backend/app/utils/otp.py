import random
import string
import asyncio

def generate_otp() -> str:
    return ''.join(random.choices(string.digits, k=6))

async def send_otp_sms(mobile: str, otp: str):
    # In a real production app, integrate MSG91 or Twilio API (HTTP POST) here.
    # For now, we simulate network delay and print to console
    await asyncio.sleep(1)
    print(f"=====================================")
    print(f"📱 SMS OTP for {mobile}: {otp}")
    print(f"=====================================")
