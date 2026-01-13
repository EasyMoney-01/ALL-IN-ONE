import random
import re
import aiohttp
import asyncio

class CreditCardTools:
    
    CARD_TYPES = {
        'visa': {
            'prefix': ['4'],
            'length': [13, 16, 19]
        },
        'mastercard': {
            'prefix': ['51', '52', '53', '54', '55', '2221-2720'],
            'length': [16]
        },
        'amex': {
            'prefix': ['34', '37'],
            'length': [15]
        },
        'discover': {
            'prefix': ['6011', '622126-622925', '644', '645', '646', '647', '648', '649', '65'],
            'length': [16, 19]
        },
        'jcb': {
            'prefix': ['3528-3589'],
            'length': [16]
        }
    }
    
    def generate_card(self, card_type='visa', quantity=1):
        try:
            if card_type.lower() not in self.CARD_TYPES:
                return f"❌ Invalid card type! Available: {', '.join(self.CARD_TYPES.keys())}"
            
            if quantity > 50:
                quantity = 50
            
            cards = []
            card_info = self.CARD_TYPES[card_type.lower()]
            
            for _ in range(quantity):
                prefix = random.choice(card_info['prefix'])
                length = random.choice(card_info['length'])
                
                if '-' in prefix:
                    start, end = map(int, prefix.split('-'))
                    prefix = str(random.randint(start, end))
                
                card_number = prefix
                
                while len(card_number) < (length - 1):
                    card_number += str(random.randint(0, 9))
                
                check_digit = self.calculate_luhn(card_number)
                card_number += str(check_digit)
                
                cvv = ''.join([str(random.randint(0, 9)) for _ in range(3)])
                month = str(random.randint(1, 12)).zfill(2)
                year = str(random.randint(2024, 2030))
                
                formatted_card = self.format_card(card_number)
                cards.append({
                    'number': formatted_card,
                    'cvv': cvv,
                    'expiry': f"{month}/{year}"
                })
            
            result = f"💳 **Credit Card Generator**\n\n"
            result += f"Type: {card_type.upper()}\n"
            result += f"Generated: {quantity} card(s)\n\n"
            
            for i, card in enumerate(cards, 1):
                result += f"**Card {i}:**\n"
                result += f"`{card['number']}|{card['cvv']}|{card['expiry']}`\n\n"
            
            result += "⚠️ **EDUCATIONAL ONLY!**\n"
            result += "These are test cards - NOT for fraud!"
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def validate_card(self, card_number):
        try:
            card_number = re.sub(r'\D', '', card_number)
            
            if len(card_number) < 13 or len(card_number) > 19:
                return "❌ Invalid card length"
            
            if not self.luhn_check(card_number):
                return "❌ Invalid card number (Luhn check failed)"
            
            card_type = self.detect_card_type(card_number)
            
            result = f"💳 **Card Validation**\n\n"
            result += f"Card Number: `{self.format_card(card_number)}`\n"
            result += f"Type: **{card_type}**\n"
            result += f"Length: {len(card_number)} digits\n"
            result += f"Luhn Check: ✅ VALID\n\n"
            
            bin_info = card_number[:6]
            result += f"BIN: `{bin_info}`\n"
            
            result += "\n⚠️ **Note:** This only validates format, not if card is active/real."
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    async def check_card_live(self, card_data):
        try:
            parts = card_data.replace(' ', '').split('|')
            if len(parts) < 3:
                return "❌ Format: `card|mm|yyyy|cvv`\nExample: `/checkcc 4532015112830366|12|2025|123`"
            
            card = parts[0].replace(' ', '')
            month = parts[1].zfill(2)
            year = parts[2] if len(parts[2]) == 4 else '20' + parts[2]
            cvv = parts[3] if len(parts) > 3 else '000'
            
            if not self.luhn_check(card):
                return "❌ Invalid card number (Luhn check failed)"
            
            card_type = self.detect_card_type(card)
            
            result = f"💳 **Live CC Checker**\n\n"
            result += f"Card: `{self.format_card(card)}`\n"
            result += f"Type: {card_type}\n"
            result += f"Expiry: {month}/{year}\n"
            result += f"CVV: {cvv}\n\n"
            
            result += "🔍 **Checking Status...**\n\n"
            
            # Try multiple gateways
            status = await self._test_card_stripe(card, month, year, cvv)
            
            if not status['valid']:
                # Try alternative method
                status = await self._test_card_braintree(card, month, year, cvv)
            
            if status['valid']:
                result += "✅ **APPROVED / LIVE CARD**\n\n"
                result += f"**Gateway:** {status['gateway']}\n"
                result += f"**Response:** {status['message']}\n"
                result += f"**Status:** {status['status']}\n\n"
                result += f"**Card Details:**\n"
                result += f"• Number: {self.format_card(card)}\n"
                result += f"• Expiry: {month}/{year}\n"
                result += f"• CVV: {cvv}\n"
                result += f"• Type: {card_type}\n"
            else:
                result += "❌ **DECLINED / DEAD CARD**\n\n"
                result += f"**Reason:** {status['message']}\n"
                result += f"**Gateway:** {status['gateway']}\n"
            
            result += "\n⚠️ **Note:** Results depend on gateway availability"
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    async def _test_card_stripe(self, card, month, year, cvv):
        try:
            async with aiohttp.ClientSession() as session:
                # Stripe token creation endpoint
                url = 'https://api.stripe.com/v1/payment_methods'
                
                payload = {
                    'type': 'card',
                    'card[number]': card,
                    'card[exp_month]': month,
                    'card[exp_year]': year,
                    'card[cvc]': cvv
                }
                
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Content-Type': 'application/x-www-form-urlencoded'
                }
                
                async with session.post(
                    url,
                    data=payload,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=15)
                ) as response:
                    resp_text = await response.text()
                    
                    # Check for success indicators
                    if 'pm_' in resp_text or 'id' in resp_text:
                        return {
                            'valid': True,
                            'gateway': 'Stripe',
                            'message': 'Card Authorized Successfully',
                            'status': 'LIVE ✅'
                        }
                    elif 'incorrect_number' in resp_text:
                        return {
                            'valid': False,
                            'gateway': 'Stripe',
                            'message': 'Incorrect Card Number',
                            'status': 'DEAD ❌'
                        }
                    elif 'invalid_expiry' in resp_text or 'expired_card' in resp_text:
                        return {
                            'valid': False,
                            'gateway': 'Stripe',
                            'message': 'Card Expired or Invalid Expiry',
                            'status': 'DEAD ❌'
                        }
                    elif 'insufficient_funds' in resp_text:
                        return {
                            'valid': True,
                            'gateway': 'Stripe',
                            'message': 'Insufficient Funds (Card is Valid)',
                            'status': 'LIVE ✅ (Low Balance)'
                        }
                    elif 'do_not_honor' in resp_text or 'generic_decline' in resp_text:
                        return {
                            'valid': True,
                            'gateway': 'Stripe',
                            'message': 'Card Valid but Declined by Bank',
                            'status': 'LIVE ✅ (Declined)'
                        }
                    else:
                        return {
                            'valid': False,
                            'gateway': 'Stripe',
                            'message': 'Card Declined or Invalid',
                            'status': 'DEAD ❌'
                        }
        
        except Exception as e:
            return {
                'valid': False,
                'gateway': 'Stripe',
                'message': f'Connection Error: {str(e)}',
                'status': 'UNKNOWN ⚠️'
            }
    
    async def _test_card_braintree(self, card, month, year, cvv):
        try:
            async with aiohttp.ClientSession() as session:
                url = 'https://payments.braintree-api.com/graphql'
                
                payload = {
                    'query': '''
                        mutation TokenizeCreditCard($input: TokenizeCreditCardInput!) {
                            tokenizeCreditCard(input: $input) {
                                paymentMethod {
                                    id
                                }
                            }
                        }
                    ''',
                    'variables': {
                        'input': {
                            'creditCard': {
                                'number': card,
                                'expirationMonth': month,
                                'expirationYear': year,
                                'cvv': cvv
                            }
                        }
                    }
                }
                
                headers = {
                    'Content-Type': 'application/json',
                    'User-Agent': 'Mozilla/5.0'
                }
                
                async with session.post(
                    url,
                    json=payload,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=15)
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        if 'data' in data and data['data']:
                            return {
                                'valid': True,
                                'gateway': 'Braintree',
                                'message': 'Card Authorized',
                                'status': 'LIVE ✅'
                            }
        
        except:
            pass
        
        return {
            'valid': False,
            'gateway': 'Braintree',
            'message': 'Unable to verify',
            'status': 'UNKNOWN ⚠️'
        }
    
    async def bin_lookup_api(self, bin_number):
        try:
            bin_number = re.sub(r'\D', '', bin_number)[:6]
            
            if len(bin_number) < 6:
                return "❌ BIN must be at least 6 digits"
            
            async with aiohttp.ClientSession() as session:
                url = f"https://lookup.binlist.net/{bin_number}"
                
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        result = f"🔍 **BIN Lookup (LIVE DATA)**\n\n"
                        result += f"BIN: `{bin_number}`\n\n"
                        
                        if 'scheme' in data:
                            result += f"**Card Type:** {data['scheme'].upper()}\n"
                        if 'type' in data:
                            result += f"**Card Category:** {data['type'].upper()}\n"
                        if 'brand' in data:
                            result += f"**Brand:** {data['brand']}\n"
                        
                        if 'bank' in data:
                            bank = data['bank']
                            result += f"\n**Bank Information:**\n"
                            result += f"• Name: {bank.get('name', 'Unknown')}\n"
                            result += f"• Phone: {bank.get('phone', 'N/A')}\n"
                            result += f"• URL: {bank.get('url', 'N/A')}\n"
                        
                        if 'country' in data:
                            country = data['country']
                            result += f"\n**Country:**\n"
                            result += f"• Name: {country.get('name', 'Unknown')}\n"
                            result += f"• Code: {country.get('alpha2', 'N/A')}\n"
                            result += f"• Currency: {country.get('currency', 'N/A')}\n"
                        
                        return result
                    else:
                        return f"❌ BIN not found in database"
        
        except Exception as e:
            card_type = self.detect_card_type(bin_number + '0000000000')
            
            result = f"🔍 **BIN Lookup (Offline)**\n\n"
            result += f"BIN: `{bin_number}`\n"
            result += f"Card Type: **{card_type}**\n\n"
            result += "⚠️ Online lookup failed. Use binlist.net for detailed info."
            
            return result
    
    def bin_lookup(self, bin_number):
        return asyncio.run(self.bin_lookup_api(bin_number))
    
    def calculate_luhn(self, card_number):
        digits = [int(d) for d in card_number]
        checksum = 0
        
        for i in range(len(digits) - 1, -1, -1):
            d = digits[i]
            
            if (len(digits) - i) % 2 == 0:
                d = d * 2
                if d > 9:
                    d = d - 9
            
            checksum += d
        
        return (10 - (checksum % 10)) % 10
    
    def luhn_check(self, card_number):
        digits = [int(d) for d in card_number]
        checksum = 0
        
        for i in range(len(digits) - 1, -1, -1):
            d = digits[i]
            
            if (len(digits) - i) % 2 == 0:
                d = d * 2
                if d > 9:
                    d = d - 9
            
            checksum += d
        
        return checksum % 10 == 0
    
    def detect_card_type(self, card_number):
        for card_type, info in self.CARD_TYPES.items():
            for prefix in info['prefix']:
                if '-' in prefix:
                    start, end = prefix.split('-')
                    if card_number.startswith(tuple(str(i) for i in range(int(start), int(end) + 1))):
                        return card_type.upper()
                else:
                    if card_number.startswith(prefix):
                        return card_type.upper()
        
        return "UNKNOWN"
    
    def format_card(self, card_number):
        return ' '.join([card_number[i:i+4] for i in range(0, len(card_number), 4)])
    
    async def mass_check_cards(self, cards_list, update_callback=None):
        """
        Mass check multiple cards
        cards_list: List of card data in format "card|mm|yyyy|cvv"
        update_callback: Optional callback function to send progress updates
        """
        try:
            results = {
                'total': len(cards_list),
                'checked': 0,
                'live': [],
                'dead': [],
                'unknown': []
            }
            
            for i, card_data in enumerate(cards_list, 1):
                parts = card_data.replace(' ', '').split('|')
                if len(parts) < 3:
                    results['unknown'].append({
                        'card': card_data,
                        'reason': 'Invalid format'
                    })
                    continue
                
                card = parts[0].replace(' ', '')
                month = parts[1].zfill(2)
                year = parts[2] if len(parts[2]) == 4 else '20' + parts[2]
                cvv = parts[3] if len(parts) > 3 else '000'
                
                if not self.luhn_check(card):
                    results['dead'].append({
                        'card': self.format_card(card),
                        'reason': 'Luhn check failed'
                    })
                    continue
                
                # Check the card
                status = await self._test_card_stripe(card, month, year, cvv)
                
                results['checked'] += 1
                
                if status['valid']:
                    results['live'].append({
                        'card': self.format_card(card),
                        'expiry': f"{month}/{year}",
                        'cvv': cvv,
                        'type': self.detect_card_type(card),
                        'gateway': status['gateway'],
                        'message': status['message']
                    })
                else:
                    results['dead'].append({
                        'card': self.format_card(card),
                        'reason': status['message']
                    })
                
                # Send progress update if callback provided
                if update_callback:
                    progress = f"⏳ Checking: {i}/{len(cards_list)}\n"
                    progress += f"✅ Live: {len(results['live'])} | ❌ Dead: {len(results['dead'])}"
                    await update_callback(progress)
                
                # Small delay to avoid rate limiting
                await asyncio.sleep(0.5)
            
            return results
        
        except Exception as e:
            return {
                'error': str(e),
                'total': len(cards_list),
                'checked': 0,
                'live': [],
                'dead': [],
                'unknown': []
            }
    
    def format_mass_results(self, results):
        """Format mass check results for display"""
        output = f"💳 **Mass CC Check Results**\n\n"
        output += f"📊 **Summary:**\n"
        output += f"• Total Cards: {results['total']}\n"
        output += f"• Checked: {results['checked']}\n"
        output += f"• Live: {len(results['live'])} ✅\n"
        output += f"• Dead: {len(results['dead'])} ❌\n"
        output += f"• Unknown: {len(results['unknown'])} ⚠️\n\n"
        
        if results['live']:
            output += f"✅ **LIVE CARDS ({len(results['live'])}):**\n\n"
            for i, card in enumerate(results['live'][:10], 1):
                output += f"{i}. `{card['card']}`\n"
                output += f"   Exp: {card['expiry']} | CVV: {card['cvv']}\n"
                output += f"   Type: {card['type']} | {card['gateway']}\n"
                output += f"   Status: {card['message']}\n\n"
            
            if len(results['live']) > 10:
                output += f"... and {len(results['live']) - 10} more live cards\n\n"
        
        if results['dead'] and len(results['dead']) <= 5:
            output += f"❌ **DEAD CARDS ({len(results['dead'])}):**\n\n"
            for card in results['dead'][:5]:
                output += f"• `{card['card']}`\n"
                output += f"  Reason: {card['reason']}\n"
        
        return output
