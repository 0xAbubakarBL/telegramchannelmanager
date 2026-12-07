# services/nowpayments.py

import requests
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

class NOWPaymentsService:
    def __init__(self):
        self.api_key = settings.NOWPAYMENTS_API_KEY
        self.base_url = settings.NOWPAYMENTS_BASE_URL
        if not self.api_key:
            raise ImproperlyConfigured("Set NOWPAYMENTS_API_KEY before creating a payment.")
        self.headers = {
            'x-api-key': self.api_key,
            'Content-Type': 'application/json'
        }

    def create_payment(self, amount, currency, channel_name, name, success_url, error_url, website_url):
        url = f'{self.base_url}/v1/invoice'
        payload = {
            'price_amount': amount,
            'price_currency': currency,
            'pay_currency': 'btc',  # or any other supported cryptocurrency
            'order_description': "{} - {}".format(channel_name, name),
            'ipn_callback_url': '{}/ipn'.format(website_url),
            'success_url': success_url,
            'cancel_url': error_url,
        }
        response = requests.post(url, json=payload, headers=self.headers)
        
        print(f'Response status code: {response.status_code}')
        print(f'Response content: {response.content.decode("utf-8")}')
        
        if response.status_code == 200:
            try:
                json_response = response.json()
                if not json_response:
                    return {'error': 'Empty JSON response'}
                return json_response
            except requests.exceptions.JSONDecodeError:
                return {'error': 'Invalid JSON response'}
        else:
            return {'error': f'Status code: {response.status_code}, Response: {response.text}'}