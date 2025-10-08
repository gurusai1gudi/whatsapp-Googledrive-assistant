from twilio.rest import Client
import os
from dotenv import load_dotenv
import requests

load_dotenv()

ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
FROM_NUMBER = "whatsapp:+14155238886"

TEST_MODE = False   #  True to print messages instead of sending

if not TEST_MODE:
    client = Client(ACCOUNT_SID, AUTH_TOKEN)

print("Twilio SID:", ACCOUNT_SID)
print("Twilio Token:", AUTH_TOKEN[:4] + "****")
print("From Number:", FROM_NUMBER)

def send_whatsapp_text(to_number, text):
    # Ensure proper E.164 format with whatsapp: prefix
    to_number = to_number.replace(" ", "")
    if not to_number.startswith("whatsapp:"):
        to_number = f"whatsapp:{to_number}"
    if not to_number.startswith("whatsapp:+"):
        to_number = f"whatsapp:+91{to_number.split(':')[-1]}"

    if TEST_MODE:
        print(f"[TEST_MODE] WhatsApp message to {to_number}: {text}")
        return "TEST_MSG_ID"

    message = client.messages.create(
        from_=FROM_NUMBER,
        body=text,
        to=to_number
    )
    return message.sid


def download_media(media_url):
    response = requests.get(media_url)
    response.raise_for_status()
    return response.content, response.headers.get("Content-Type")
