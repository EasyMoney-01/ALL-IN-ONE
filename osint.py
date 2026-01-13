import aiohttp
import re
from config import Config

class OSINTTools:
    def __init__(self):
        self.timeout = aiohttp.ClientTimeout(total=Config.TIMEOUT)
    
    async def geoip_lookup(self, ip):
        try:
            url = f"http://ip-api.com/json/{ip}"
            
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.get(url) as response:
                    data = await response.json()
            
            result = f"🌍 **IP Geolocation**\n\n"
            result += f"IP Address: `{ip}`\n\n"
            
            if data.get('status') == 'success':
                result += f"**Country:** {data.get('country', 'N/A')} ({data.get('countryCode', 'N/A')})\n"
                result += f"**Region:** {data.get('regionName', 'N/A')}\n"
                result += f"**City:** {data.get('city', 'N/A')}\n"
                result += f"**Zip Code:** {data.get('zip', 'N/A')}\n"
                result += f"**Latitude:** {data.get('lat', 'N/A')}\n"
                result += f"**Longitude:** {data.get('lon', 'N/A')}\n"
                result += f"**Timezone:** {data.get('timezone', 'N/A')}\n"
                result += f"**ISP:** {data.get('isp', 'N/A')}\n"
                result += f"**Organization:** {data.get('org', 'N/A')}\n"
                result += f"**AS:** {data.get('as', 'N/A')}\n"
            else:
                result += "❌ Unable to fetch geolocation data"
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    async def email_lookup(self, email):
        try:
            result = f"📧 **Email Information**\n\n"
            result += f"Email: `{email}`\n\n"
            
            if not self.validate_email(email):
                return "❌ Invalid email format!"
            
            domain = email.split('@')[1]
            
            result += f"**Domain:** {domain}\n"
            
            import dns.resolver
            try:
                mx_records = dns.resolver.resolve(domain, 'MX')
                result += f"\n**MX Records:**\n"
                for rdata in mx_records:
                    result += f"• {rdata.exchange}\n"
                result += "\n✅ Domain has valid MX records"
            except:
                result += "\n❌ No MX records found (Invalid domain)"
            
            disposable_domains = ['tempmail.com', 'guerrillamail.com', '10minutemail.com']
            if domain in disposable_domains:
                result += "\n\n⚠️ **Warning:** Disposable email detected!"
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    async def check_breach(self, email):
        try:
            result = f"🗞️ **Data Breach Check**\n\n"
            result += f"Email: `{email}`\n\n"
            
            result += "⚠️ **Note:** For accurate breach data, use:\n"
            result += "• haveibeenpwned.com\n"
            result += "• dehashed.com\n\n"
            
            result += "🔒 **Security Recommendations:**\n"
            result += "• Change passwords regularly\n"
            result += "• Enable 2FA everywhere\n"
            result += "• Use unique passwords\n"
            result += "• Monitor credit reports\n"
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def validate_email(self, email):
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
