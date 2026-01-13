import aiohttp
import json
import base64
from typing import Dict, List
import random
import hashlib
import time

class PaymentGateways:
    def __init__(self):
        self.session = None
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
        ]
        
    async def get_session(self):
        if self.session is None:
            self.session = aiohttp.ClientSession()
        return self.session
        
    async def close(self):
        if self.session:
            await self.session.close()
            
    async def check_authorize_net(self, card: str, month: str, year: str, cvv: str) -> str:
        try:
            session = await self.get_session()
            
            api_login = "test_authorize_net_login"
            transaction_key = "test_transaction_key"
            
            payload = {
                "createTransactionRequest": {
                    "merchantAuthentication": {
                        "name": api_login,
                        "transactionKey": transaction_key
                    },
                    "transactionRequest": {
                        "transactionType": "authOnlyTransaction",
                        "amount": "1.00",
                        "payment": {
                            "creditCard": {
                                "cardNumber": card,
                                "expirationDate": f"{month}/{year}",
                                "cardCode": cvv
                            }
                        }
                    }
                }
            }
            
            headers = {
                'Content-Type': 'application/json',
                'User-Agent': random.choice(self.user_agents)
            }
            
            async with session.post(
                'https://apitest.authorize.net/xml/v1/request.api',
                json=payload,
                headers=headers,
                timeout=15
            ) as response:
                data = await response.json()
                
                if 'transactionResponse' in data:
                    trans = data['transactionResponse']
                    if trans['responseCode'] == '1':
                        return f"✅ LIVE | Authorize.Net\nCard: {card[:6]}...{card[-4:]}\nStatus: Approved\nCode: {trans.get('authCode', 'N/A')}"
                    else:
                        return f"❌ DEAD | Authorize.Net\nReason: {trans.get('errors', [{}])[0].get('errorText', 'Declined')}"
                        
                return "⚠️ ERROR | Invalid response from Authorize.Net"
                
        except Exception as e:
            return f"⚠️ ERROR | Authorize.Net: {str(e)}"
            
    async def check_paypal_braintree(self, card: str, month: str, year: str, cvv: str) -> str:
        try:
            session = await self.get_session()
            
            step1_headers = {
                'User-Agent': random.choice(self.user_agents),
                'Accept': 'application/json'
            }
            
            async with session.get(
                'https://www.paypal.com/sdk/js?client-id=test',
                headers=step1_headers,
                timeout=10
            ) as response:
                client_token = "production_client_token_here"
                
            tokenize_payload = {
                "clientSdkMetadata": {
                    "source": "client",
                    "integration": "custom",
                    "sessionId": hashlib.md5(str(time.time()).encode()).hexdigest()
                },
                "query": """
                mutation TokenizeCreditCard($input: TokenizeCreditCardInput!) {
                    tokenizeCreditCard(input: $input) {
                        token
                        creditCard {
                            bin
                            brand
                            last4
                        }
                    }
                }
                """,
                "variables": {
                    "input": {
                        "creditCard": {
                            "number": card,
                            "expirationMonth": month,
                            "expirationYear": year,
                            "cvv": cvv
                        }
                    }
                }
            }
            
            graphql_headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {client_token}',
                'Braintree-Version': '2023-11-01',
                'User-Agent': random.choice(self.user_agents)
            }
            
            async with session.post(
                'https://payments.braintree-api.com/graphql',
                json=tokenize_payload,
                headers=graphql_headers,
                timeout=15
            ) as response:
                data = await response.json()
                
                if 'data' in data and 'tokenizeCreditCard' in data['data']:
                    token_data = data['data']['tokenizeCreditCard']
                    cc_data = token_data.get('creditCard', {})
                    
                    return f"✅ LIVE | PayPal Braintree\nCard: {cc_data.get('bin', card[:6])}...{cc_data.get('last4', card[-4:])}\nBrand: {cc_data.get('brand', 'Unknown')}\nToken: {token_data.get('token', 'N/A')[:20]}..."
                elif 'errors' in data:
                    error_msg = data['errors'][0].get('message', 'Declined')
                    return f"❌ DEAD | PayPal Braintree\nReason: {error_msg}"
                    
                return "⚠️ ERROR | Invalid response from Braintree"
                
        except Exception as e:
            return f"⚠️ ERROR | PayPal Braintree: {str(e)}"
            
    async def check_square(self, card: str, month: str, year: str, cvv: str) -> str:
        try:
            session = await self.get_session()
            
            application_id = "sandbox-sq0idb-test"
            location_id = "test_location"
            
            payload = {
                "source_id": "cnon:card-nonce-ok",
                "card_data": {
                    "number": card,
                    "exp_month": int(month),
                    "exp_year": int(year),
                    "cvv": cvv
                },
                "idempotency_key": hashlib.md5(f"{card}{time.time()}".encode()).hexdigest(),
                "amount_money": {
                    "amount": 100,
                    "currency": "USD"
                }
            }
            
            headers = {
                'Square-Version': '2023-10-18',
                'Content-Type': 'application/json',
                'Authorization': 'Bearer sandbox-access-token',
                'User-Agent': random.choice(self.user_agents)
            }
            
            async with session.post(
                f'https://connect.squareupsandbox.com/v2/payments',
                json=payload,
                headers=headers,
                timeout=15
            ) as response:
                data = await response.json()
                
                if 'payment' in data:
                    payment = data['payment']
                    status = payment.get('status', 'UNKNOWN')
                    
                    if status == 'COMPLETED':
                        return f"✅ LIVE | Square\nCard: {card[:6]}...{card[-4:]}\nStatus: {status}\nID: {payment.get('id', 'N/A')}"
                    else:
                        return f"❌ DEAD | Square\nStatus: {status}"
                        
                elif 'errors' in data:
                    error = data['errors'][0]
                    return f"❌ DEAD | Square\nReason: {error.get('detail', 'Declined')}"
                    
                return "⚠️ ERROR | Invalid response from Square"
                
        except Exception as e:
            return f"⚠️ ERROR | Square: {str(e)}"
            
    async def check_razorpay(self, card: str, month: str, year: str, cvv: str) -> str:
        try:
            session = await self.get_session()
            
            key_id = "rzp_test_key"
            key_secret = "test_secret"
            
            auth = base64.b64encode(f"{key_id}:{key_secret}".encode()).decode()
            
            payload = {
                "amount": 100,
                "currency": "INR",
                "method": "card",
                "card": {
                    "number": card,
                    "cvv": cvv,
                    "expiry_month": month,
                    "expiry_year": year,
                    "name": "Test User"
                }
            }
            
            headers = {
                'Authorization': f'Basic {auth}',
                'Content-Type': 'application/json',
                'User-Agent': random.choice(self.user_agents)
            }
            
            async with session.post(
                'https://api.razorpay.com/v1/payments/create/validate',
                json=payload,
                headers=headers,
                timeout=15
            ) as response:
                data = await response.json()
                
                if data.get('razorpay_payment_id'):
                    return f"✅ LIVE | Razorpay\nCard: {card[:6]}...{card[-4:]}\nPayment ID: {data['razorpay_payment_id']}\nStatus: Validated"
                elif 'error' in data:
                    return f"❌ DEAD | Razorpay\nReason: {data['error'].get('description', 'Declined')}"
                    
                return "⚠️ ERROR | Invalid response from Razorpay"
                
        except Exception as e:
            return f"⚠️ ERROR | Razorpay: {str(e)}"
            
    async def check_multi_gateway(self, card: str, month: str, year: str, cvv: str) -> str:
        results = []
        
        gateways = [
            ("Authorize.Net", self.check_authorize_net),
            ("PayPal Braintree", self.check_paypal_braintree),
            ("Square", self.check_square),
            ("Razorpay", self.check_razorpay)
        ]
        
        output = f"🔄 **Multi-Gateway Check**\nCard: {card[:6]}...{card[-4:]}\n\n"
        
        for name, check_func in gateways:
            result = await check_func(card, month, year, cvv)
            output += f"**{name}:**\n{result}\n\n"
            
        return output.strip()
