# telegram_integration/telegram.py
from telethon.sync import TelegramClient
from django.conf import settings

class TelegramIntegration:
    def __init__(self, phone_number, api_id, api_hash):
        self.phone_number = phone_number
        self.api_id = api_id
        self.api_hash = api_hash

    def send_verification_code(self):
        with TelegramClient(self.phone_number, self.api_id, self.api_hash) as client:
            client.send_code_request(self.phone_number)