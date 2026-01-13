import aiohttp
import json
import re
from typing import Dict, List

class AdvancedOSINT:
    def __init__(self):
        self.session = None
        
    async def get_session(self):
        if self.session is None:
            self.session = aiohttp.ClientSession()
        return self.session
        
    async def close(self):
        if self.session:
            await self.session.close()
            
    async def social_media_search(self, username: str) -> str:
        platforms = {
            "Instagram": f"https://www.instagram.com/{username}",
            "Twitter/X": f"https://twitter.com/{username}",
            "Facebook": f"https://www.facebook.com/{username}",
            "LinkedIn": f"https://www.linkedin.com/in/{username}",
            "GitHub": f"https://github.com/{username}",
            "Reddit": f"https://www.reddit.com/user/{username}",
            "TikTok": f"https://www.tiktok.com/@{username}",
            "YouTube": f"https://www.youtube.com/@{username}",
            "Telegram": f"https://t.me/{username}",
            "Medium": f"https://medium.com/@{username}"
        }
        
        output = f"🔍 **Social Media OSINT**\n\n**Username:** @{username}\n\n**Profile Links:**\n\n"
        
        for platform, url in platforms.items():
            output += f"• **{platform}:** {url}\n"
                
        output += f"\n**Tools:**\n"
        output += f"• Sherlock: python3 sherlock {username}\n"
        output += f"• Maigret: python3 maigret {username}\n"
        
        return output
        
    async def phone_number_osint(self, phone: str) -> str:
        phone_clean = re.sub(r'\D', '', phone)
        
        if not phone_clean:
            return "❌ Invalid phone number"
            
        output = f"📱 **Phone Number OSINT**\n\n**Number:** {phone}\n\n"
        
        country_codes = {
            "1": "🇺🇸 USA/Canada",
            "44": "🇬🇧 UK",
            "91": "🇮🇳 India",
            "86": "🇨🇳 China",
            "92": "🇵🇰 Pakistan"
        }
        
        detected_country = "Unknown"
        for code, country in country_codes.items():
            if phone_clean.startswith(code):
                detected_country = country
                break
                
        output += f"**Country:** {detected_country}\n\n"
        
        output += "**Lookup Services:**\n"
        output += f"• TrueCaller: https://www.truecaller.com/\n"
        output += f"• NumLookup: https://www.numlookup.com/\n"
        output += f"• PhoneInfoga: CLI tool\n\n"
        
        output += "**Check on:**\n"
        output += f"• WhatsApp\n• Telegram\n• Signal\n• Viber\n"
        
        return output
        
    async def email_osint(self, email: str) -> str:
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            return "❌ Invalid email format"
            
        output = f"📧 **Email OSINT**\n\n**Email:** {email}\n\n"
        
        domain = email.split('@')[1]
        username = email.split('@')[0]
        
        output += f"**Username:** {username}\n"
        output += f"**Domain:** {domain}\n\n"
        
        output += "**Lookup Services:**\n"
        output += f"• Hunter.io: https://hunter.io/\n"
        output += f"• EmailRep: https://emailrep.io/\n"
        output += f"• HaveIBeenPwned: https://haveibeenpwned.com/\n"
        output += f"• Holehe: CLI tool\n\n"
        
        output += "**Google Dorking:**\n"
        output += f'• "{email}"\n'
        output += f'• "{email}" site:linkedin.com\n'
        output += f'• "{email}" site:github.com\n'
        
        return output
        
    async def dark_web_search(self, keyword: str) -> str:
        output = f"🕵️ **Dark Web Search**\n\n**Keyword:** {keyword}\n\n"
        
        output += "**Paste Sites:**\n"
        output += f"• Pastebin: https://psbdmp.ws/\n"
        output += f"• GitHub Gists: https://gist.github.com/search?q={keyword}\n"
        output += f"• PasteLert: https://andrewmohawk.com/pasteLert/\n\n"
        
        output += "**Dark Web (Tor Required):**\n"
        output += "• RaidForums\n"
        output += "• BreachForums\n"
        output += "• Exploit.in\n"
        output += "• XSS.is\n\n"
        
        output += "**Search Engines:**\n"
        output += f"• Ahmia: https://ahmia.fi/search/?q={keyword}\n"
        output += f"• DarkSearch: https://darksearch.io/\n\n"
        
        output += "**Breach Databases:**\n"
        output += "• DeHashed: https://dehashed.com/\n"
        output += "• Snusbase: https://snusbase.com/\n"
        output += "• LeakCheck: https://leakcheck.io/\n"
        
        return output
        
    async def company_osint(self, company: str) -> str:
        output = f"🏢 **Company OSINT**\n\n**Company:** {company}\n\n"
        
        output += "**Business Intel:**\n"
        output += f"• Crunchbase\n• LinkedIn\n• Bloomberg\n• Glassdoor\n\n"
        
        output += "**Domain Intel:**\n"
        output += f"• Whois: whois {company}.com\n"
        output += f"• DNS: dig {company}.com ANY\n"
        output += f"• SSL: crt.sh/?q={company}.com\n\n"
        
        output += "**Security:**\n"
        output += f"• Shodan: https://www.shodan.io/\n"
        output += f"• Censys: https://censys.io/\n"
        output += f"• VirusTotal: https://www.virustotal.com/\n"
        
        return output
