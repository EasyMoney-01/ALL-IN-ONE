import asyncio
import aiohttp
import ssl
import socket
from urllib.parse import urlparse, urljoin, quote
from datetime import datetime
from config import Config
from bs4 import BeautifulSoup

class WebScanner:
    def __init__(self):
        self.timeout = aiohttp.ClientTimeout(total=Config.TIMEOUT)
    
    async def test_sqli(self, url):
        try:
            result = f"🔍 **SQL Injection Test**\n\n"
            result += f"Target: `{url}`\n\n"
            
            vulnerabilities = []
            
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                try:
                    original_response = await self.fetch_url(session, url)
                except:
                    return "❌ Unable to connect to target"
                
                for payload in Config.SQL_PAYLOADS:
                    separator = '&' if '?' in url else '?'
                    test_url = f"{url}{separator}id={quote(payload)}"
                    
                    try:
                        response = await self.fetch_url(session, test_url)
                        
                        if response and self.detect_sqli(response, original_response):
                            vulnerabilities.append(payload)
                    
                    except:
                        continue
            
            if vulnerabilities:
                result += "⚠️ **VULNERABLE! SQL Injection Found!**\n\n"
                result += f"Vulnerable Payloads: {len(vulnerabilities)}/{len(Config.SQL_PAYLOADS)}\n\n"
                result += "**Working Payloads:**\n"
                for payload in vulnerabilities[:10]:
                    result += f"• `{payload}`\n"
            else:
                result += "✅ No SQL injection vulnerabilities detected\n"
            
            result += "\n⚠️ **Disclaimer:** False positives possible. Manual verification recommended."
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    async def test_xss(self, url):
        try:
            result = f"🔍 **XSS Vulnerability Test**\n\n"
            result += f"Target: `{url}`\n\n"
            
            vulnerabilities = []
            reflected = []
            
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                try:
                    soup = await self.get_soup(session, url)
                    forms = soup.find_all('form')
                    
                    result += f"Found {len(forms)} forms to test\n\n"
                except:
                    forms = []
                
                for payload in Config.XSS_PAYLOADS:
                    separator = '&' if '?' in url else '?'
                    test_url = f"{url}{separator}q={quote(payload)}"
                    
                    try:
                        response = await self.fetch_url(session, test_url)
                        
                        if response and payload in response:
                            vulnerabilities.append(payload)
                            reflected.append(f"URL parameter reflected: {payload[:50]}")
                    
                    except:
                        continue
            
            if vulnerabilities:
                result += "⚠️ **VULNERABLE! XSS Found!**\n\n"
                result += f"Vulnerable Payloads: {len(vulnerabilities)}/{len(Config.XSS_PAYLOADS)}\n\n"
                result += "**Working Payloads:**\n"
                for i, payload in enumerate(vulnerabilities[:10]):
                    result += f"{i+1}. `{payload[:60]}...`\n"
                
                if reflected:
                    result += f"\n**Reflection Points:**\n"
                    for ref in reflected[:5]:
                        result += f"• {ref}\n"
            else:
                result += "✅ No XSS vulnerabilities detected\n"
            
            result += "\n⚠️ **Note:** Stored XSS and DOM-based XSS require manual testing."
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    async def check_ssl(self, domain):
        try:
            context = ssl.create_default_context()
            
            with socket.create_connection((domain, 443), timeout=Config.TIMEOUT) as sock:
                with context.wrap_socket(sock, server_hostname=domain) as ssock:
                    cert = ssock.getpeercert()
                    cipher = ssock.cipher()
            
            result = f"🔒 **SSL/TLS Certificate Check**\n\n"
            result += f"Domain: `{domain}`\n\n"
            
            if cert:
                subject = dict(x[0] for x in cert['subject'])
                issued_to = subject.get('commonName', 'N/A')
                
                issuer = dict(x[0] for x in cert['issuer'])
                issued_by = issuer.get('commonName', 'N/A')
                
                valid_from = cert.get('notBefore', 'N/A')
                valid_until = cert.get('notAfter', 'N/A')
                
                result += f"**Issued To:** {issued_to}\n"
                result += f"**Issued By:** {issued_by}\n"
                result += f"**Valid From:** {valid_from}\n"
                result += f"**Valid Until:** {valid_until}\n\n"
                
                version = ssock.version()
                result += f"**Protocol:** {version}\n"
                
                if cipher:
                    result += f"**Cipher:** {cipher[0]}\n"
                    result += f"**Bits:** {cipher[2]}\n"
                
                result += "\n✅ SSL certificate is valid"
            else:
                result += "❌ No certificate found"
            
            return result
        
        except ssl.SSLError as e:
            return f"❌ SSL Error: {str(e)}\n\n⚠️ Certificate may be invalid or expired!"
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    async def directory_scan(self, url):
        try:
            result = f"📂 **Directory Scan**\n\n"
            result += f"Target: `{url}`\n\n"
            
            common_dirs = [
                'admin', 'login', 'dashboard', 'wp-admin', 'phpmyadmin',
                'backup', 'old', 'test', 'dev', 'api', 'uploads', 
                'images', 'css', 'js', 'includes', 'config', 'database',
                '.git', '.env', 'robots.txt', 'sitemap.xml'
            ]
            
            found_dirs = []
            
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                for directory in common_dirs:
                    test_url = urljoin(url, directory)
                    
                    try:
                        async with session.get(test_url, allow_redirects=False) as response:
                            if response.status in [200, 301, 302, 403]:
                                found_dirs.append(f"{directory} [{response.status}]")
                    except:
                        continue
            
            if found_dirs:
                result += f"✅ Found {len(found_dirs)} directories/files:\n\n"
                for item in found_dirs:
                    result += f"• {item}\n"
            else:
                result += "❌ No common directories found"
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    async def fetch_url(self, session, url):
        try:
            async with session.get(url, headers={'User-Agent': Config.USER_AGENTS[0]}) as response:
                return await response.text()
        except:
            return None
    
    async def get_soup(self, session, url):
        try:
            html = await self.fetch_url(session, url)
            return BeautifulSoup(html, 'html.parser')
        except:
            return BeautifulSoup('', 'html.parser')
    
    def detect_sqli(self, response, original):
        sqli_errors = [
            'sql syntax', 'mysql_fetch', 'mysql error', 'ora-01',
            'postgresql', 'sqlite', 'unclosed quotation',
            'quoted string not properly terminated', 'syntax error',
            'warning: mysql', 'function.mysql', 'mysqli_', 'sqlstate',
            'pg_query', 'pg_exec', 'database error'
        ]
        
        response_lower = response.lower()
        
        for error in sqli_errors:
            if error in response_lower:
                return True
        
        if len(response) > len(original) * 1.5 or len(response) < len(original) * 0.5:
            return True
        
        return False
