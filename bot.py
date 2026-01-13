import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from modules.auth import AuthManager
from modules.network_scanner import NetworkScanner
from modules.password_tools import PasswordTools
from modules.web_scanner import WebScanner
from modules.osint import OSINTTools
from modules.crypto_tools import CryptoTools
from modules.database import Database
from modules.credit_card import CreditCardTools
from modules.bruteforce import BruteForce
from modules.admin_finder import AdminFinder
from modules.advanced_scanner import AdvancedWebScanner
from modules.hash_exploit import HashCracker, ExploitFinder
from modules.payment_gateways import PaymentGateways
from modules.phishing_tools import PhishingTools
from modules.exploitation_tools import ExploitationTools
from modules.encoding_tools import EncodingTools
from modules.advanced_osint import AdvancedOSINT
from modules.proxy_manager import ProxyManager
from config import Config
from keep_alive import keep_alive, self_ping
import threading

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class CyberSecurityBot:
    def __init__(self):
        self.auth = AuthManager()
        self.network = NetworkScanner()
        self.password = PasswordTools()
        self.web_scanner = WebScanner()
        self.osint = OSINTTools()
        self.crypto = CryptoTools()
        self.db = Database()
        self.cc = CreditCardTools()
        self.bruteforce = BruteForce()
        self.admin_finder = AdminFinder()
        self.advanced_scanner = AdvancedWebScanner()
        self.hash_cracker = HashCracker()
        self.exploit_finder = ExploitFinder()
        self.payment_gateways = PaymentGateways()
        self.phishing = PhishingTools()
        self.exploitation = ExploitationTools()
        self.encoding = EncodingTools()
        self.advanced_osint = AdvancedOSINT()
        self.proxy = ProxyManager()
        
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        username = update.effective_user.username
        
        if not self.auth.is_authorized(user_id):
            await update.message.reply_text(
                f"⚠️ **Unauthorized Access Detected!**\n\n"
                f"User ID: `{user_id}`\n"
                f"Username: @{username}\n\n"
                f"Contact admin for access.",
                parse_mode='Markdown'
            )
            logger.warning(f"Unauthorized access attempt by {user_id} (@{username})")
            return
        
        self.db.log_activity(user_id, "start", "Bot started")
        
        keyboard = [
            [InlineKeyboardButton("🔍 Network Tools", callback_data='network'),
             InlineKeyboardButton("🔐 Password Tools", callback_data='password')],
            [InlineKeyboardButton("🌐 Web Scanner", callback_data='web'),
             InlineKeyboardButton("🕵️ OSINT Tools", callback_data='osint')],
            [InlineKeyboardButton("🔒 Crypto Tools", callback_data='crypto'),
             InlineKeyboardButton("💳 CC Tools", callback_data='cc')],
            [InlineKeyboardButton("🔨 Brute Force", callback_data='brute'),
             InlineKeyboardButton("📊 Stats", callback_data='stats')],
            [InlineKeyboardButton("👑 Admin Panel", callback_data='admin'),
             InlineKeyboardButton("❓ Help", callback_data='help')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        welcome_text = f"""
🛡️ **CyberSecurity Bot v5.0 - Ultimate Edition**

Welcome @{username}!

**📋 ALL COMMANDS:**

**💳 Credit Card:**
• `/gencc <type> <qty>` - Generate cards
• `/validatecc <card>` - Validate card
• `/binlookup <bin>` - BIN lookup
• `/checkcc <card|mm|yy|cvv>` - LIVE checker
• `/masscc <cards...>` - Mass LIVE checker (max 20)
• `/multigate <card|mm|yy|cvv>` - Multi-gateway check

**🔍 Admin Panel:**
• `/findadmin <url>` - Find admin paths
• `/adminbrute <url> <user>` - Brute force

**🌐 Web Security:**
• `/sqli <url>` - SQL injection
• `/xss <url>` - XSS scanner
• `/lfi <url>` - LFI/RFI test
• `/dirscan <url>` - Directory scan
• `/ssl <domain>` - SSL check
• `/cms <url>` - CMS detection
• `/waf <url>` - WAF detection
• `/subdomain <domain>` - Subdomains
• `/reverseip <ip>` - Reverse IP

**🔓 Hash & Exploit:**
• `/crackhash <hash>` - Crack hash
• `/hash <text> <type>` - Generate hash
• `/exploit <keyword>` - Search exploits
• `/cve <CVE-ID>` - CVE lookup

**🎣 Phishing Tools:**
• `/genphish <type>` - Generate phishing page
• `/emailspoof <from> <subject>` - Email spoof template
• `/phishstats` - Phishing statistics

**💥 Exploitation:**
• `/revshell <type> <ip> <port>` - Reverse shell
• `/msfpayload <os> <ip> <port>` - Msfvenom payloads
• `/privesc <os>` - Privilege escalation guide
• `/encpayload <payload> <encoding>` - Encode payload

**🔐 Encoding/Obfuscation:**
• `/multiencode <text> <levels>` - Multi-layer encoding
• `/wafbypass <type> <payload>` - WAF bypass generator
• `/obfuscate <payload> <tech>` - Obfuscate payload
• `/polyglot` - Polyglot payloads
• `/charset <text> <charset>` - Charset conversion

**🕵️ Advanced OSINT:**
• `/socialsearch <username>` - Social media search
• `/phonelookup <number>` - Phone OSINT
• `/emaillookup <email>` - Email OSINT
• `/darkweb <keyword>` - Dark web search
• `/companyosint <company>` - Company intelligence
• `/userenum <username>` - Username enumeration

**🌐 Proxy Management:**
• `/proxyon` - Enable proxy mode
• `/proxyoff` - Disable proxy mode
• `/addproxy <proxy>` - Add single proxy
• `/addproxies <file/text>` - Add multiple proxies
• `/checkproxy <proxy>` - Check single proxy
• `/checkallproxies` - Check all proxies
• `/proxystats` - Proxy statistics
• `/scrapeproxies` - Auto-scrape free proxies
• `/clearproxies` - Clear all proxies
• `/exportproxies` - Export proxy list

**🔐 Password:**
• `/genpass [len]` - Generate password
• `/checkpass <pass>` - Check strength

**🕵️ OSINT:**
• `/geoip <ip>` - IP location
• `/email <email>` - Email info
• `/breach <email>` - Check breach

**🔒 Crypto:**
• `/encrypt <text>` - Encrypt
• `/decrypt <cipher>` - Decrypt
• `/b64enc <text>` - Base64 encode
• `/b64dec <text>` - Base64 decode

**🔍 Network:**
• `/portscan <ip> [ports]` - Port scan
• `/dns <domain>` - DNS lookup
• `/whois <domain>` - WHOIS

**🔨 Brute Force:**
• `/sshbrute <ip> <user>` - SSH brute
• `/ftpbrute <ip> <user>` - FTP brute

**👑 Admin (Owner Only):**
• `/adduser <id>` - Add user
• `/removeuser <id>` - Remove user
• `/listusers` - List users
• `/broadcast <msg>` - Broadcast

⚠️ **EDUCATIONAL ONLY - Use Responsibly!**
"""
        await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')

    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()
        
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            await query.edit_message_text("⚠️ Unauthorized!")
            return
        
        category = query.data
        
        handlers = {
            'network': self.show_network_menu,
            'password': self.show_password_menu,
            'web': self.show_web_menu,
            'osint': self.show_osint_menu,
            'crypto': self.show_crypto_menu,
            'cc': self.show_cc_menu,
            'brute': self.show_brute_menu,
            'admin': self.show_admin_menu,
            'stats': lambda q: self.show_stats(q, user_id),
            'help': self.show_help,
            'back': lambda q: self.show_main_menu(q, context)
        }
        
        handler = handlers.get(category)
        if handler:
            await handler(query)

    async def show_main_menu(self, query, context):
        keyboard = [
            [InlineKeyboardButton("🔍 Network Tools", callback_data='network'),
             InlineKeyboardButton("🔐 Password Tools", callback_data='password')],
            [InlineKeyboardButton("🌐 Web Scanner", callback_data='web'),
             InlineKeyboardButton("🕵️ OSINT Tools", callback_data='osint')],
            [InlineKeyboardButton("🔒 Crypto Tools", callback_data='crypto'),
             InlineKeyboardButton("💳 CC Tools", callback_data='cc')],
            [InlineKeyboardButton("🔨 Brute Force", callback_data='brute'),
             InlineKeyboardButton("📊 Stats", callback_data='stats')],
            [InlineKeyboardButton("👑 Admin Panel", callback_data='admin'),
             InlineKeyboardButton("❓ Help", callback_data='help')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        text = "🛡️ **Main Menu** - Select a category:"
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    async def show_network_menu(self, query):
        keyboard = [
            [InlineKeyboardButton("🔍 Port Scan", callback_data='portscan'),
             InlineKeyboardButton("📡 Ping Sweep", callback_data='pingsweep')],
            [InlineKeyboardButton("🌐 DNS Lookup", callback_data='dnslookup'),
             InlineKeyboardButton("🔎 Whois Lookup", callback_data='whois')],
            [InlineKeyboardButton("🗺️ Traceroute", callback_data='traceroute'),
             InlineKeyboardButton("🔍 Subdomain Scan", callback_data='subdomain')],
            [InlineKeyboardButton("🔙 Back", callback_data='back')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        text = """
🔍 **Network Scanning Tools**

**Available Commands:**
• `/portscan <ip> [ports]` - Port scanning
• `/dns <domain>` - DNS records lookup
• `/whois <domain>` - Domain information
• `/subdomain <domain>` - Find subdomains

**Example:**
`/portscan 192.168.1.1 80,443,22`
"""
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    async def show_password_menu(self, query):
        keyboard = [
            [InlineKeyboardButton("🔐 Generate Password", callback_data='genpass'),
             InlineKeyboardButton("💪 Check Strength", callback_data='checkpass')],
            [InlineKeyboardButton("🔨 Hash Generator", callback_data='hashgen'),
             InlineKeyboardButton("📝 Wordlist Gen", callback_data='wordlist')],
            [InlineKeyboardButton("🔙 Back", callback_data='back')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        text = """
🔐 **Password Security Tools**

**Available Commands:**
• `/genpass [length]` - Generate password
• `/checkpass <password>` - Strength check
• `/hash <text> <type>` - Generate hash
• `/wordlist <count>` - Generate wordlist

**Hash Types:** md5, sha1, sha256, sha512
"""
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    async def show_web_menu(self, query):
        keyboard = [
            [InlineKeyboardButton("🔍 SQL Injection", callback_data='sqli'),
             InlineKeyboardButton("🌐 XSS Scanner", callback_data='xss')],
            [InlineKeyboardButton("📂 Directory Scan", callback_data='dirscan'),
             InlineKeyboardButton("🔒 SSL Check", callback_data='sslcheck')],
            [InlineKeyboardButton("🔙 Back", callback_data='back')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        text = """
🌐 **Web Security Scanner**

**Available Commands:**
• `/sqli <url>` - SQL injection test
• `/xss <url>` - XSS vulnerability test
• `/dirscan <url>` - Directory enumeration
• `/ssl <domain>` - SSL certificate check

**Example:**
`/sqli http://example.com/page?id=1`
"""
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    async def show_osint_menu(self, query):
        keyboard = [
            [InlineKeyboardButton("📧 Email Lookup", callback_data='email'),
             InlineKeyboardButton("🌍 IP Geolocation", callback_data='geoip')],
            [InlineKeyboardButton("🗞️ Breach Check", callback_data='breach'),
             InlineKeyboardButton("🔍 Username Search", callback_data='username')],
            [InlineKeyboardButton("🔙 Back", callback_data='back')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        text = """
🕵️ **OSINT Intelligence Tools**

**Available Commands:**
• `/email <email>` - Email information
• `/geoip <ip>` - IP geolocation
• `/breach <email>` - Data breach check
• `/username <name>` - Social search

**Example:**
`/geoip 8.8.8.8`
"""
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    async def show_crypto_menu(self, query):
        keyboard = [
            [InlineKeyboardButton("🔒 Encrypt", callback_data='encrypt'),
             InlineKeyboardButton("🔓 Decrypt", callback_data='decrypt')],
            [InlineKeyboardButton("🔑 Base64 Encode", callback_data='b64enc'),
             InlineKeyboardButton("🔐 Base64 Decode", callback_data='b64dec')],
            [InlineKeyboardButton("🔙 Back", callback_data='back')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        text = """
🔒 **Encryption/Decryption Tools**

**Available Commands:**
• `/encrypt <text>` - AES encryption
• `/decrypt <cipher>` - AES decryption
• `/b64enc <text>` - Base64 encode
• `/b64dec <text>` - Base64 decode

**Example:**
`/encrypt Hello World`
"""
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    async def show_cc_menu(self, query):
        keyboard = [
            [InlineKeyboardButton("💳 Generate CC", callback_data='gencc'),
             InlineKeyboardButton("✅ Validate CC", callback_data='validatecc')],
            [InlineKeyboardButton("🔍 BIN Lookup", callback_data='binlookup'),
             InlineKeyboardButton("📋 Info", callback_data='ccinfo')],
            [InlineKeyboardButton("🔙 Back", callback_data='back')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        text = """
💳 **Credit Card Tools (Educational)**

**Available Commands:**
• `/gencc <type> [qty]` - Generate cards
• `/validatecc <number>` - Validate card
• `/binlookup <bin>` - BIN information

**Card Types:** visa, mastercard, amex, discover, jcb

**Example:**
`/gencc visa 5`

⚠️ **EDUCATIONAL ONLY - NOT FOR FRAUD!**
"""
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    async def show_brute_menu(self, query):
        keyboard = [
            [InlineKeyboardButton("🔓 SSH Brute", callback_data='sshbrute'),
             InlineKeyboardButton("🔓 FTP Brute", callback_data='ftpbrute')],
            [InlineKeyboardButton("🔓 HTTP Brute", callback_data='httpbrute'),
             InlineKeyboardButton("📝 Gen Wordlist", callback_data='genwordlist')],
            [InlineKeyboardButton("🔙 Back", callback_data='back')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        text = """
🔨 **Brute Force Attack Tools**

**Available Commands:**
• `/sshbrute <ip> <user>` - SSH brute force
• `/ftpbrute <ip> <user>` - FTP brute force
• `/httpbrute <url> <user>` - HTTP brute force

**Example:**
`/sshbrute 192.168.1.1 root`

⚠️ **ONLY ON AUTHORIZED TARGETS!**
Unauthorized access is a CRIME!
"""
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    async def show_admin_menu(self, query):
        user_id = query.from_user.id
        
        if user_id != Config.ADMIN_ID:
            await query.edit_message_text("⚠️ Admin access required!")
            return
        
        keyboard = [
            [InlineKeyboardButton("👥 List Users", callback_data='listusers'),
             InlineKeyboardButton("➕ Add User", callback_data='adduser')],
            [InlineKeyboardButton("➖ Remove User", callback_data='removeuser'),
             InlineKeyboardButton("📊 All Stats", callback_data='allstats')],
            [InlineKeyboardButton("📝 Activity Log", callback_data='activitylog'),
             InlineKeyboardButton("🗑️ Clear Logs", callback_data='clearlogs')],
            [InlineKeyboardButton("📢 Broadcast", callback_data='broadcast'),
             InlineKeyboardButton("💾 Backup DB", callback_data='backup')],
            [InlineKeyboardButton("🔙 Back", callback_data='back')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        total_users = len(self.auth.get_all_users())
        
        text = f"""
👑 **Admin Control Panel**

**System Status:**
• Total Users: {total_users}
• Bot Status: 🟢 Online
• Database: 🟢 Connected

**Admin Commands:**
• `/adduser <user_id>` - Add authorized user
• `/removeuser <user_id>` - Remove user
• `/listusers` - Show all users
• `/broadcast <message>` - Send to all users
• `/stats <user_id>` - User statistics
• `/clearlog` - Clear activity logs

Select an option below:
"""
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    async def show_stats(self, query, user_id):
        stats = self.db.get_user_stats(user_id)
        text = f"""
📊 **Your Statistics**

**Activity Summary:**
• Total Commands: {stats['total_commands']}
• Network Scans: {stats['network_scans']}
• Web Scans: {stats['web_scans']}
• OSINT Queries: {stats['osint_queries']}
• Last Active: {stats['last_active']}

**Account Info:**
• User ID: `{user_id}`
• Status: ✅ Authorized
"""
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data='back')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    async def show_help(self, query):
        text = """
❓ **Help & Documentation**

**🔍 Network Tools:**
Port scanning, DNS lookup, Whois, Subdomains

**🔐 Password Tools:**
Generator, Strength checker, Hash tools

**🌐 Web Scanner:**
SQL injection, XSS, Directory scan, SSL

**🕵️ OSINT:**
Email/IP lookup, Breach check, Username search

**🔒 Crypto Tools:**
AES Encryption, Base64, Hashing

**💳 CC Tools:**
Card generator, Validator, BIN lookup

**🔨 Brute Force:**
SSH, FTP, HTTP brute forcing

**⚠️ Legal Warning:**
• Educational purposes ONLY
• Unauthorized scanning is ILLEGAL
• Get permission before testing
• Follow responsible disclosure
• Obey all laws & regulations

**Support:**
Contact admin for issues or questions.
"""
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data='back')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    async def port_scan_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            await update.message.reply_text("⚠️ Unauthorized!")
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/portscan <ip> [ports]`\nExample: `/portscan 192.168.1.1 80,443,22`", parse_mode='Markdown')
            return
        
        target = context.args[0]
        ports = context.args[1] if len(context.args) > 1 else "common"
        
        await update.message.reply_text(f"🔍 Scanning {target}...\nThis may take a moment...")
        
        result = await self.network.port_scan(target, ports)
        self.db.log_activity(user_id, "portscan", f"Target: {target}")
        
        await update.message.reply_text(result, parse_mode='Markdown')

    async def dns_lookup_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/dns <domain>`", parse_mode='Markdown')
            return
        
        domain = context.args[0]
        result = await self.network.dns_lookup(domain)
        self.db.log_activity(user_id, "dns", f"Domain: {domain}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def whois_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/whois <domain>`", parse_mode='Markdown')
            return
        
        domain = context.args[0]
        result = await self.network.whois_lookup(domain)
        self.db.log_activity(user_id, "whois", f"Domain: {domain}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def genpass_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        length = int(context.args[0]) if context.args else 16
        result = self.password.generate_password(length)
        self.db.log_activity(user_id, "genpass", f"Length: {length}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def checkpass_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/checkpass <password>`", parse_mode='Markdown')
            return
        
        password = ' '.join(context.args)
        result = self.password.check_strength(password)
        self.db.log_activity(user_id, "checkpass", "Password check")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def hash_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if len(context.args) < 2:
            await update.message.reply_text("Usage: `/hash <text> <type>`\nTypes: md5, sha1, sha256, sha512", parse_mode='Markdown')
            return
        
        hash_type = context.args[-1]
        text = ' '.join(context.args[:-1])
        result = self.password.generate_hash(text, hash_type)
        self.db.log_activity(user_id, "hash", f"Type: {hash_type}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def sqli_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/sqli <url>`", parse_mode='Markdown')
            return
        
        url = context.args[0]
        await update.message.reply_text(f"🔍 Testing {url} for SQL injection...\nPlease wait...")
        
        result = await self.web_scanner.test_sqli(url)
        self.db.log_activity(user_id, "sqli", f"URL: {url}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def xss_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/xss <url>`", parse_mode='Markdown')
            return
        
        url = context.args[0]
        await update.message.reply_text(f"🔍 Testing {url} for XSS...\nPlease wait...")
        
        result = await self.web_scanner.test_xss(url)
        self.db.log_activity(user_id, "xss", f"URL: {url}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def dirscan_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/dirscan <url>`", parse_mode='Markdown')
            return
        
        url = context.args[0]
        await update.message.reply_text(f"📂 Scanning directories on {url}...\nPlease wait...")
        
        result = await self.web_scanner.directory_scan(url)
        self.db.log_activity(user_id, "dirscan", f"URL: {url}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def ssl_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/ssl <domain>`", parse_mode='Markdown')
            return
        
        domain = context.args[0]
        result = await self.web_scanner.check_ssl(domain)
        self.db.log_activity(user_id, "ssl", f"Domain: {domain}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def geoip_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/geoip <ip>`", parse_mode='Markdown')
            return
        
        ip = context.args[0]
        result = await self.osint.geoip_lookup(ip)
        self.db.log_activity(user_id, "geoip", f"IP: {ip}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def email_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/email <email>`", parse_mode='Markdown')
            return
        
        email = context.args[0]
        result = await self.osint.email_lookup(email)
        self.db.log_activity(user_id, "email", f"Email: {email}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def breach_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/breach <email>`", parse_mode='Markdown')
            return
        
        email = context.args[0]
        result = await self.osint.check_breach(email)
        self.db.log_activity(user_id, "breach", f"Email: {email}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def encrypt_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/encrypt <text>`", parse_mode='Markdown')
            return
        
        text = ' '.join(context.args)
        result = self.crypto.encrypt_text(text)
        self.db.log_activity(user_id, "encrypt", "Text encrypted")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def decrypt_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/decrypt <cipher>`", parse_mode='Markdown')
            return
        
        text = ' '.join(context.args)
        result = self.crypto.decrypt_text(text)
        self.db.log_activity(user_id, "decrypt", "Text decrypted")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def b64enc_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/b64enc <text>`", parse_mode='Markdown')
            return
        
        text = ' '.join(context.args)
        result = self.crypto.base64_encode(text)
        await update.message.reply_text(result, parse_mode='Markdown')

    async def b64dec_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/b64dec <text>`", parse_mode='Markdown')
            return
        
        text = ' '.join(context.args)
        result = self.crypto.base64_decode(text)
        await update.message.reply_text(result, parse_mode='Markdown')

    async def gencc_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/gencc <type> [quantity]`\nTypes: visa, mastercard, amex, discover, jcb", parse_mode='Markdown')
            return
        
        card_type = context.args[0]
        quantity = int(context.args[1]) if len(context.args) > 1 else 1
        
        result = self.cc.generate_card(card_type, quantity)
        self.db.log_activity(user_id, "gencc", f"Type: {card_type}, Qty: {quantity}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def validatecc_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/validatecc <card_number>`", parse_mode='Markdown')
            return
        
        card_number = ''.join(context.args)
        result = self.cc.validate_card(card_number)
        self.db.log_activity(user_id, "validatecc", "Card validated")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def binlookup_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/binlookup <bin>`", parse_mode='Markdown')
            return
        
        bin_number = context.args[0]
        result = self.cc.bin_lookup(bin_number)
        self.db.log_activity(user_id, "binlookup", f"BIN: {bin_number}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def sshbrute_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if len(context.args) < 2:
            await update.message.reply_text("Usage: `/sshbrute <ip> <username>`", parse_mode='Markdown')
            return
        
        target = context.args[0]
        username = context.args[1]
        
        wordlist = self.bruteforce.generate_wordlist('common')
        
        await update.message.reply_text(f"🔓 Starting SSH brute force on {target}...\nThis may take time...")
        
        result = await self.bruteforce.ssh_brute(target, username, wordlist)
        self.db.log_activity(user_id, "sshbrute", f"Target: {target}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def ftpbrute_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if len(context.args) < 2:
            await update.message.reply_text("Usage: `/ftpbrute <ip> <username>`", parse_mode='Markdown')
            return
        
        target = context.args[0]
        username = context.args[1]
        
        wordlist = self.bruteforce.generate_wordlist('common')
        
        await update.message.reply_text(f"🔓 Starting FTP brute force on {target}...")
        
        result = await self.bruteforce.ftp_brute(target, username, wordlist)
        self.db.log_activity(user_id, "ftpbrute", f"Target: {target}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def listusers_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if user_id != Config.ADMIN_ID:
            await update.message.reply_text("⚠️ Admin only!")
            return
        
        users = self.auth.get_all_users()
        result = f"👥 **Authorized Users ({len(users)}):**\n\n"
        for uid in users:
            result += f"• `{uid}`\n"
        
        await update.message.reply_text(result, parse_mode='Markdown')

    async def adduser_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if user_id != Config.ADMIN_ID:
            await update.message.reply_text("⚠️ Admin only!")
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/adduser <user_id>`", parse_mode='Markdown')
            return
        
        new_user_id = int(context.args[0])
        self.auth.add_authorized_user(new_user_id)
        await update.message.reply_text(f"✅ User `{new_user_id}` has been authorized!", parse_mode='Markdown')

    async def removeuser_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if user_id != Config.ADMIN_ID:
            await update.message.reply_text("⚠️ Admin only!")
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/removeuser <user_id>`", parse_mode='Markdown')
            return
        
        remove_user_id = int(context.args[0])
        self.auth.remove_authorized_user(remove_user_id)
        await update.message.reply_text(f"✅ User `{remove_user_id}` has been removed!", parse_mode='Markdown')

    async def broadcast_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if user_id != Config.ADMIN_ID:
            await update.message.reply_text("⚠️ Admin only!")
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/broadcast <message>`", parse_mode='Markdown')
            return
        
        message = ' '.join(context.args)
        users = self.auth.get_all_users()
        
        sent = 0
        for uid in users:
            try:
                await context.bot.send_message(chat_id=uid, text=f"📢 **Broadcast Message:**\n\n{message}", parse_mode='Markdown')
                sent += 1
            except:
                continue
        
        await update.message.reply_text(f"✅ Broadcast sent to {sent}/{len(users)} users!", parse_mode='Markdown')

    async def checkcc_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/checkcc card|mm|yyyy|cvv`\nExample: `/checkcc 4532015112830366|12|2025|123`", parse_mode='Markdown')
            return
        
        card_data = ' '.join(context.args)
        await update.message.reply_text("💳 Checking card status...\nPlease wait...")
        
        result = await self.cc.check_card_live(card_data)
        self.db.log_activity(user_id, "checkcc", "Live CC check")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def masscc_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            help_text = """
**💳 Mass CC Checker**

**Usage:**
Send cards separated by space:
`/masscc card1|mm|yy|cvv card2|mm|yy|cvv ...`

**Example:**
`/masscc 4532015112830366|12|25|123 5425233430109903|11|26|456`

**Or reply to a message:**
Reply to a message containing cards with `/masscc`

**Format:** `card|mm|yy|cvv` (one card per line or space-separated)
**Max:** 20 cards per check
"""
            await update.message.reply_text(help_text, parse_mode='Markdown')
            return
        
        cards_list = []
        if update.message.reply_to_message:
            cards_text = update.message.reply_to_message.text
            cards_list = [card.strip() for card in cards_text.split('\n') if '|' in card]
        else:
            cards_text = ' '.join(context.args)
            cards_list = cards_text.split()
        
        if not cards_list:
            await update.message.reply_text("❌ No cards found! Use format: `card|mm|yy|cvv`", parse_mode='Markdown')
            return
        
        if len(cards_list) > 20:
            await update.message.reply_text("❌ Maximum 20 cards allowed per check!", parse_mode='Markdown')
            return
        
        progress_msg = await update.message.reply_text(
            f"💳 **Mass CC Checker Started**\n\n"
            f"Total Cards: {len(cards_list)}\n"
            f"Status: Checking...\n\n"
            f"⏳ Please wait..."
        )
        
        async def update_progress(text):
            try:
                await progress_msg.edit_text(f"💳 **Mass CC Checker**\n\n{text}", parse_mode='Markdown')
            except:
                pass
        
        results = await self.cc.mass_check_cards(cards_list, update_progress)
        final_result = self.cc.format_mass_results(results)
        self.db.log_activity(user_id, "masscc", f"Checked {len(cards_list)} cards")
        
        await progress_msg.edit_text(final_result, parse_mode='Markdown')
        
        if len(results['live']) > 10:
            live_cards_text = "LIVE CARDS:\n\n"
            for card in results['live']:
                live_cards_text += f"{card['card']}|{card['expiry'].replace('/', '|')}|{card['cvv']}\n"
                live_cards_text += f"Type: {card['type']} | {card['message']}\n\n"
            
            with open('live_cards.txt', 'w') as f:
                f.write(live_cards_text)
            
            with open('live_cards.txt', 'rb') as f:
                await update.message.reply_document(
                    document=f,
                    filename=f'live_cards_{user_id}.txt',
                    caption=f"✅ {len(results['live'])} Live Cards Found!"
                )
            
            import os
            os.remove('live_cards.txt')

    async def findadmin_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/findadmin <url>`\nExample: `/findadmin http://example.com`", parse_mode='Markdown')
            return
        
        url = context.args[0]
        await update.message.reply_text(f"🔍 Searching for admin panels on {url}...\nThis may take time...")
        
        result = await self.admin_finder.find_admin_panel(url)
        self.db.log_activity(user_id, "findadmin", f"URL: {url}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def adminbrute_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if len(context.args) < 2:
            await update.message.reply_text("Usage: `/adminbrute <url> <username>`\nExample: `/adminbrute http://example.com/admin admin`", parse_mode='Markdown')
            return
        
        url = context.args[0]
        username = context.args[1]
        
        await update.message.reply_text(f"🔨 Starting brute force attack...\nTarget: {url}\nUsername: {username}")
        
        result = await self.admin_finder.brute_admin_login(url, username)
        self.db.log_activity(user_id, "adminbrute", f"URL: {url}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def lfi_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/lfi <url>`\nExample: `/lfi http://example.com/page.php`", parse_mode='Markdown')
            return
        
        url = context.args[0]
        await update.message.reply_text(f"📂 Testing {url} for LFI/RFI...\nPlease wait...")
        
        result = await self.advanced_scanner.scan_lfi_rfi(url)
        self.db.log_activity(user_id, "lfi", f"URL: {url}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def cms_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/cms <url>`\nExample: `/cms http://example.com`", parse_mode='Markdown')
            return
        
        url = context.args[0]
        await update.message.reply_text(f"🔍 Detecting CMS on {url}...")
        
        result = await self.advanced_scanner.detect_cms(url)
        self.db.log_activity(user_id, "cms", f"URL: {url}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def subdomain_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/subdomain <domain>`\nExample: `/subdomain example.com`", parse_mode='Markdown')
            return
        
        domain = context.args[0]
        await update.message.reply_text(f"🔍 Finding subdomains of {domain}...\nPlease wait...")
        
        result = await self.advanced_scanner.find_subdomains(domain)
        self.db.log_activity(user_id, "subdomain", f"Domain: {domain}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def waf_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/waf <url>`\nExample: `/waf http://example.com`", parse_mode='Markdown')
            return
        
        url = context.args[0]
        result = await self.advanced_scanner.check_waf(url)
        self.db.log_activity(user_id, "waf", f"URL: {url}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def reverseip_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/reverseip <ip>`\nExample: `/reverseip 8.8.8.8`", parse_mode='Markdown')
            return
        
        ip = context.args[0]
        await update.message.reply_text(f"🔄 Finding domains on {ip}...")
        
        result = await self.advanced_scanner.reverse_ip_lookup(ip)
        self.db.log_activity(user_id, "reverseip", f"IP: {ip}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def crackhash_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/crackhash <hash>`\nExample: `/crackhash 5f4dcc3b5aa765d61d8327deb882cf99`", parse_mode='Markdown')
            return
        
        hash_value = context.args[0]
        await update.message.reply_text(f"🔓 Cracking hash...\nPlease wait...")
        
        result = await self.hash_cracker.crack_hash_online(hash_value)
        self.db.log_activity(user_id, "crackhash", "Hash crack attempt")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def exploit_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/exploit <keyword>`\nExample: `/exploit wordpress 5.0`", parse_mode='Markdown')
            return
        
        keyword = ' '.join(context.args)
        result = await self.exploit_finder.search_exploits(keyword)
        self.db.log_activity(user_id, "exploit", f"Keyword: {keyword}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def cve_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/cve <CVE-ID>`\nExample: `/cve CVE-2021-44228`", parse_mode='Markdown')
            return
        
        cve_id = context.args[0]
        result = await self.exploit_finder.check_cve(cve_id)
        self.db.log_activity(user_id, "cve", f"CVE: {cve_id}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        logger.error(f"Exception: {context.error}")
        if update and update.effective_message:
            await update.effective_message.reply_text("❌ An error occurred! Admin has been notified.")

    async def multigate_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/multigate <card|mm|yy|cvv>`\nExample: `/multigate 4532015112830366|12|2025|123`", parse_mode='Markdown')
            return
        
        card_data = context.args[0].split('|')
        if len(card_data) != 4:
            await update.message.reply_text("❌ Invalid format! Use: `card|mm|yy|cvv`", parse_mode='Markdown')
            return
        
        card, month, year, cvv = card_data
        await update.message.reply_text(f"🔄 Checking card on multiple gateways...\nPlease wait...")
        
        result = await self.payment_gateways.check_multi_gateway(card, month, year, cvv)
        self.db.log_activity(user_id, "multigate", "Multi-gateway check")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def genphish_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/genphish <type>`\nTypes: facebook, instagram, google, microsoft, paypal, amazon, linkedin, twitter", parse_mode='Markdown')
            return
        
        target_type = context.args[0]
        result = await self.phishing.generate_phishing_page(target_type)
        self.db.log_activity(user_id, "genphish", f"Type: {target_type}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def emailspoof_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if len(context.args) < 2:
            await update.message.reply_text("Usage: `/emailspoof <from_email> <subject>`\nExample: `/emailspoof admin@bank.com Account Verification`", parse_mode='Markdown')
            return
        
        from_email = context.args[0]
        subject = ' '.join(context.args[1:])
        body = "Click here to verify your account: [LINK]"
        
        result = await self.phishing.generate_email_spoof("Admin", from_email, subject, body)
        self.db.log_activity(user_id, "emailspoof", "Email spoof template")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def phishstats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        result = await self.phishing.get_phishing_statistics()
        self.db.log_activity(user_id, "phishstats", "Phishing stats")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def revshell_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if len(context.args) < 3:
            await update.message.reply_text("Usage: `/revshell <type> <ip> <port>`\nTypes: bash, python, php, powershell, netcat, perl, ruby, java\nExample: `/revshell bash 10.10.10.5 4444`", parse_mode='Markdown')
            return
        
        shell_type, ip, port = context.args[0], context.args[1], context.args[2]
        result = await self.exploitation.generate_reverse_shell(shell_type, ip, port)
        self.db.log_activity(user_id, "revshell", f"Type: {shell_type}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def msfpayload_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if len(context.args) < 3:
            await update.message.reply_text("Usage: `/msfpayload <os> <ip> <port>`\nOS: windows, linux, php, python, android, macos\nExample: `/msfpayload windows 10.10.10.5 4444`", parse_mode='Markdown')
            return
        
        target_os, ip, port = context.args[0], context.args[1], context.args[2]
        result = await self.exploitation.generate_msfvenom_payloads(target_os, ip, port)
        self.db.log_activity(user_id, "msfpayload", f"OS: {target_os}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def privesc_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/privesc <os>`\nOS: linux, windows\nExample: `/privesc linux`", parse_mode='Markdown')
            return
        
        target_os = context.args[0]
        result = await self.exploitation.generate_privilege_escalation(target_os)
        self.db.log_activity(user_id, "privesc", f"OS: {target_os}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def encpayload_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if len(context.args) < 2:
            await update.message.reply_text("Usage: `/encpayload <payload> <encoding>`\nEncodings: base64, url, hex, unicode, html, rot13\nExample: `/encpayload alert(1) base64`", parse_mode='Markdown')
            return
        
        encoding = context.args[-1]
        payload = ' '.join(context.args[:-1])
        result = await self.exploitation.generate_payload_encoder(payload, encoding)
        self.db.log_activity(user_id, "encpayload", f"Encoding: {encoding}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def multiencode_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if len(context.args) < 2:
            await update.message.reply_text("Usage: `/multiencode <text> <levels>`\nExample: `/multiencode alert(1) 3`", parse_mode='Markdown')
            return
        
        levels = int(context.args[-1])
        text = ' '.join(context.args[:-1])
        result = await self.encoding.multi_encode(text, levels)
        self.db.log_activity(user_id, "multiencode", f"Levels: {levels}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def wafbypass_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if len(context.args) < 2:
            await update.message.reply_text("Usage: `/wafbypass <type> <payload>`\nTypes: sql, xss, lfi, command\nExample: `/wafbypass sql SELECT * FROM users`", parse_mode='Markdown')
            return
        
        attack_type = context.args[0]
        payload = ' '.join(context.args[1:])
        result = await self.encoding.waf_bypass_generator(attack_type, payload)
        self.db.log_activity(user_id, "wafbypass", f"Type: {attack_type}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def obfuscate_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if len(context.args) < 2:
            await update.message.reply_text("Usage: `/obfuscate <payload> <technique>`\nTechniques: javascript, powershell, python, bash\nExample: `/obfuscate alert(1) javascript`", parse_mode='Markdown')
            return
        
        technique = context.args[-1]
        payload = ' '.join(context.args[:-1])
        result = await self.encoding.generate_obfuscated_payload(payload, technique)
        self.db.log_activity(user_id, "obfuscate", f"Technique: {technique}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def polyglot_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        result = await self.encoding.generate_polyglot_payload()
        self.db.log_activity(user_id, "polyglot", "Polyglot payloads")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def charset_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if len(context.args) < 2:
            await update.message.reply_text("Usage: `/charset <text> <charset>`\nCharsets: hex, octal, unicode, url, html, base64, binary\nExample: `/charset hello hex`", parse_mode='Markdown')
            return
        
        charset = context.args[-1]
        text = ' '.join(context.args[:-1])
        result = await self.encoding.charset_converter(text, charset)
        self.db.log_activity(user_id, "charset", f"Charset: {charset}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def socialsearch_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/socialsearch <username>`\nExample: `/socialsearch johndoe`", parse_mode='Markdown')
            return
        
        username = context.args[0]
        await update.message.reply_text(f"🔍 Searching social media for @{username}...")
        result = await self.advanced_osint.social_media_search(username)
        self.db.log_activity(user_id, "socialsearch", f"Username: {username}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def phonelookup_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/phonelookup <number>`\nExample: `/phonelookup +1234567890`", parse_mode='Markdown')
            return
        
        phone = context.args[0]
        result = await self.advanced_osint.phone_number_osint(phone)
        self.db.log_activity(user_id, "phonelookup", "Phone lookup")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def emaillookup_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/emaillookup <email>`\nExample: `/emaillookup user@example.com`", parse_mode='Markdown')
            return
        
        email = context.args[0]
        await update.message.reply_text(f"📧 Analyzing {email}...")
        result = await self.advanced_osint.email_osint(email)
        self.db.log_activity(user_id, "emaillookup", "Email lookup")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def darkweb_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/darkweb <keyword>`\nExample: `/darkweb credentials`", parse_mode='Markdown')
            return
        
        keyword = ' '.join(context.args)
        result = await self.advanced_osint.dark_web_search(keyword)
        self.db.log_activity(user_id, "darkweb", f"Keyword: {keyword}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def companyosint_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/companyosint <company>`\nExample: `/companyosint Tesla`", parse_mode='Markdown')
            return
        
        company = ' '.join(context.args)
        result = await self.advanced_osint.company_osint(company)
        self.db.log_activity(user_id, "companyosint", f"Company: {company}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def userenum_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/userenum <username>`\nExample: `/userenum johndoe`", parse_mode='Markdown')
            return
        
        username = context.args[0]
        result = await self.advanced_osint.social_media_search(username)
        self.db.log_activity(user_id, "userenum", f"Username: {username}")
        await update.message.reply_text(result, parse_mode='Markdown')

    async def proxyon_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        self.proxy.enable_proxy_mode()
        await update.message.reply_text("✅ **Proxy Mode Enabled**\n\nAll requests will now use proxies.", parse_mode='Markdown')
        self.db.log_activity(user_id, "proxyon", "Proxy enabled")

    async def proxyoff_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        self.proxy.disable_proxy_mode()
        await update.message.reply_text("❌ **Proxy Mode Disabled**\n\nRequests will use direct connection.", parse_mode='Markdown')
        self.db.log_activity(user_id, "proxyoff", "Proxy disabled")

    async def addproxy_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text(
                "Usage: `/addproxy <proxy>`\n\n"
                "**Formats:**\n"
                "• IP:PORT - `1.2.3.4:8080`\n"
                "• HTTP - `http://1.2.3.4:8080`\n"
                "• SOCKS5 - `socks5://1.2.3.4:1080`\n"
                "• With Auth - `1.2.3.4:8080:user:pass`",
                parse_mode='Markdown'
            )
            return
        
        proxy = context.args[0]
        if self.proxy.add_proxy(proxy):
            await update.message.reply_text(f"✅ Proxy added: `{proxy}`\nTotal proxies: {len(self.proxy.proxies)}", parse_mode='Markdown')
        else:
            await update.message.reply_text("❌ Invalid proxy format!", parse_mode='Markdown')
        
        self.db.log_activity(user_id, "addproxy", "Proxy added")

    async def addproxies_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if update.message.reply_to_message and update.message.reply_to_message.document:
            file = await context.bot.get_file(update.message.reply_to_message.document.file_id)
            file_content = await file.download_as_bytearray()
            proxy_text = file_content.decode('utf-8')
            
            result = self.proxy.import_proxies_from_text(proxy_text)
            await update.message.reply_text(
                f"✅ **Proxies Imported**\n\n"
                f"Added: {result['added']}\n"
                f"Invalid: {result['invalid']}\n"
                f"Total: {result['total']}",
                parse_mode='Markdown'
            )
        elif update.message.reply_to_message and update.message.reply_to_message.text:
            proxy_text = update.message.reply_to_message.text
            result = self.proxy.import_proxies_from_text(proxy_text)
            await update.message.reply_text(
                f"✅ **Proxies Imported**\n\n"
                f"Added: {result['added']}\n"
                f"Invalid: {result['invalid']}\n"
                f"Total: {result['total']}",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                "Usage: Reply to a message/file containing proxies with `/addproxies`\n\n"
                "**Format:** One proxy per line\n"
                "Example:\n"
                "```\n1.2.3.4:8080\n5.6.7.8:3128\n9.10.11.12:1080```",
                parse_mode='Markdown'
            )
        
        self.db.log_activity(user_id, "addproxies", f"Bulk import")

    async def checkproxy_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not context.args:
            await update.message.reply_text("Usage: `/checkproxy <proxy>`\nExample: `/checkproxy 1.2.3.4:8080`", parse_mode='Markdown')
            return
        
        proxy = context.args[0]
        await update.message.reply_text(f"🔄 Checking proxy `{proxy}`...", parse_mode='Markdown')
        
        result = await self.proxy.check_proxy(proxy)
        
        if result['status'] == 'working':
            response = f"✅ **Proxy Working**\n\n"
            response += f"Proxy: `{result['proxy']}`\n"
            response += f"Response Time: {result['response_time']}s\n"
            response += f"IP: {result['ip']}\n"
            response += f"Type: {result['type']}"
        else:
            response = f"❌ **Proxy Failed**\n\n"
            response += f"Proxy: `{result['proxy']}`\n"
            response += f"Status: {result['status']}\n"
            response += f"Error: {result.get('error', 'Unknown')}"
        
        await update.message.reply_text(response, parse_mode='Markdown')
        self.db.log_activity(user_id, "checkproxy", "Single check")

    async def checkallproxies_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not self.proxy.proxies:
            await update.message.reply_text("❌ No proxies added! Use `/addproxy` or `/scrapeproxies` first.", parse_mode='Markdown')
            return
        
        progress_msg = await update.message.reply_text(
            f"🔄 **Checking {len(self.proxy.proxies)} proxies...**\n\n"
            f"This may take a few minutes.\nPlease wait..."
        )
        
        result = await self.proxy.check_all_proxies()
        
        response = f"✅ **Proxy Check Complete**\n\n"
        response += f"Total: {result['total']}\n"
        response += f"Working: {result['working']} ✅\n"
        response += f"Failed: {result['failed']} ❌\n\n"
        
        if result['working'] > 0:
            response += "**Working Proxies:**\n"
            for r in result['results']:
                if r['status'] == 'working':
                    response += f"• `{r['proxy']}` ({r['response_time']}s)\n"
        
        await progress_msg.edit_text(response, parse_mode='Markdown')
        self.db.log_activity(user_id, "checkallproxies", f"Checked {result['total']}")

    async def proxystats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        result = self.proxy.get_stats()
        await update.message.reply_text(result, parse_mode='Markdown')
        self.db.log_activity(user_id, "proxystats", "Stats viewed")

    async def scrapeproxies_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        progress_msg = await update.message.reply_text("🔄 **Scraping free proxies...**\n\nPlease wait...")
        
        result = await self.proxy.scrape_free_proxies()
        
        response = f"✅ **Proxy Scraping Complete**\n\n"
        response += f"Scraped: {result['scraped']}\n"
        response += f"Total Proxies: {result['total']}\n\n"
        response += f"Use `/checkallproxies` to validate them."
        
        await progress_msg.edit_text(response, parse_mode='Markdown')
        self.db.log_activity(user_id, "scrapeproxies", f"Scraped {result['scraped']}")

    async def clearproxies_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        count = len(self.proxy.proxies)
        self.proxy.clear_proxies()
        
        await update.message.reply_text(f"✅ **Cleared {count} proxies**", parse_mode='Markdown')
        self.db.log_activity(user_id, "clearproxies", f"Cleared {count}")

    async def exportproxies_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self.auth.is_authorized(user_id):
            return
        
        if not self.proxy.proxies:
            await update.message.reply_text("❌ No proxies to export!", parse_mode='Markdown')
            return
        
        proxy_list = self.proxy.export_proxies()
        
        with open('proxies.txt', 'w') as f:
            f.write(proxy_list)
        
        with open('proxies.txt', 'rb') as f:
            await update.message.reply_document(
                document=f,
                filename=f'proxies_{user_id}.txt',
                caption=f"✅ Exported {len(self.proxy.proxies)} proxies"
            )
        
        import os
        os.remove('proxies.txt')
        
        self.db.log_activity(user_id, "exportproxies", f"Exported {len(self.proxy.proxies)}")



def main():
    TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    RENDER_URL = os.getenv('RENDER_URL', None)
    
    if not TOKEN:
        print("❌ Error: TELEGRAM_BOT_TOKEN not set!")
        return
    
    keep_alive()
    
    if RENDER_URL:
        threading.Thread(target=self_ping, args=(RENDER_URL,), daemon=True).start()
        print(f"✅ Keep-alive started for {RENDER_URL}")
    
    bot = CyberSecurityBot()
    application = Application.builder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("start", bot.start))
    application.add_handler(CallbackQueryHandler(bot.button_callback))
    
    application.add_handler(CommandHandler("portscan", bot.port_scan_command))
    application.add_handler(CommandHandler("dns", bot.dns_lookup_command))
    application.add_handler(CommandHandler("whois", bot.whois_command))
    
    application.add_handler(CommandHandler("genpass", bot.genpass_command))
    application.add_handler(CommandHandler("checkpass", bot.checkpass_command))
    application.add_handler(CommandHandler("hash", bot.hash_command))
    
    application.add_handler(CommandHandler("sqli", bot.sqli_command))
    application.add_handler(CommandHandler("xss", bot.xss_command))
    application.add_handler(CommandHandler("dirscan", bot.dirscan_command))
    application.add_handler(CommandHandler("ssl", bot.ssl_command))
    
    application.add_handler(CommandHandler("geoip", bot.geoip_command))
    application.add_handler(CommandHandler("email", bot.email_command))
    application.add_handler(CommandHandler("breach", bot.breach_command))
    
    application.add_handler(CommandHandler("encrypt", bot.encrypt_command))
    application.add_handler(CommandHandler("decrypt", bot.decrypt_command))
    application.add_handler(CommandHandler("b64enc", bot.b64enc_command))
    application.add_handler(CommandHandler("b64dec", bot.b64dec_command))
    
    application.add_handler(CommandHandler("gencc", bot.gencc_command))
    application.add_handler(CommandHandler("validatecc", bot.validatecc_command))
    application.add_handler(CommandHandler("binlookup", bot.binlookup_command))
    application.add_handler(CommandHandler("checkcc", bot.checkcc_command))
    application.add_handler(CommandHandler("masscc", bot.masscc_command))
    application.add_handler(CommandHandler("multigate", bot.multigate_command))
    
    application.add_handler(CommandHandler("sshbrute", bot.sshbrute_command))
    application.add_handler(CommandHandler("ftpbrute", bot.ftpbrute_command))
    
    application.add_handler(CommandHandler("findadmin", bot.findadmin_command))
    application.add_handler(CommandHandler("adminbrute", bot.adminbrute_command))
    application.add_handler(CommandHandler("lfi", bot.lfi_command))
    application.add_handler(CommandHandler("cms", bot.cms_command))
    application.add_handler(CommandHandler("subdomain", bot.subdomain_command))
    application.add_handler(CommandHandler("waf", bot.waf_command))
    application.add_handler(CommandHandler("reverseip", bot.reverseip_command))
    application.add_handler(CommandHandler("crackhash", bot.crackhash_command))
    application.add_handler(CommandHandler("exploit", bot.exploit_command))
    application.add_handler(CommandHandler("cve", bot.cve_command))
    
    application.add_handler(CommandHandler("genphish", bot.genphish_command))
    application.add_handler(CommandHandler("emailspoof", bot.emailspoof_command))
    application.add_handler(CommandHandler("phishstats", bot.phishstats_command))
    
    application.add_handler(CommandHandler("revshell", bot.revshell_command))
    application.add_handler(CommandHandler("msfpayload", bot.msfpayload_command))
    application.add_handler(CommandHandler("privesc", bot.privesc_command))
    application.add_handler(CommandHandler("encpayload", bot.encpayload_command))
    
    application.add_handler(CommandHandler("multiencode", bot.multiencode_command))
    application.add_handler(CommandHandler("wafbypass", bot.wafbypass_command))
    application.add_handler(CommandHandler("obfuscate", bot.obfuscate_command))
    application.add_handler(CommandHandler("polyglot", bot.polyglot_command))
    application.add_handler(CommandHandler("charset", bot.charset_command))
    
    application.add_handler(CommandHandler("socialsearch", bot.socialsearch_command))
    application.add_handler(CommandHandler("phonelookup", bot.phonelookup_command))
    application.add_handler(CommandHandler("emaillookup", bot.emaillookup_command))
    application.add_handler(CommandHandler("darkweb", bot.darkweb_command))
    application.add_handler(CommandHandler("companyosint", bot.companyosint_command))
    application.add_handler(CommandHandler("userenum", bot.userenum_command))
    
    application.add_handler(CommandHandler("proxyon", bot.proxyon_command))
    application.add_handler(CommandHandler("proxyoff", bot.proxyoff_command))
    application.add_handler(CommandHandler("addproxy", bot.addproxy_command))
    application.add_handler(CommandHandler("addproxies", bot.addproxies_command))
    application.add_handler(CommandHandler("checkproxy", bot.checkproxy_command))
    application.add_handler(CommandHandler("checkallproxies", bot.checkallproxies_command))
    application.add_handler(CommandHandler("proxystats", bot.proxystats_command))
    application.add_handler(CommandHandler("scrapeproxies", bot.scrapeproxies_command))
    application.add_handler(CommandHandler("clearproxies", bot.clearproxies_command))
    application.add_handler(CommandHandler("exportproxies", bot.exportproxies_command))
    
    application.add_handler(CommandHandler("adduser", bot.adduser_command))
    application.add_handler(CommandHandler("removeuser", bot.removeuser_command))
    application.add_handler(CommandHandler("listusers", bot.listusers_command))
    application.add_handler(CommandHandler("broadcast", bot.broadcast_command))
    
    application.add_error_handler(bot.error_handler)
    
    print("🛡️ CyberSecurity Bot v5.0 - Ultimate Edition")
    print("✅ All features loaded successfully!")
    print("📊 Total Commands: 80+")
    print("🔥 New Features:")
    print("   • Multi-Gateway CC Checking (Authorize.Net, PayPal, Square, Razorpay)")
    print("   • Phishing Tools (Page Generator, Email Spoof)")
    print("   • Exploitation Tools (Reverse Shells, Msfvenom, Privesc)")
    print("   • Encoding/WAF Bypass (Multi-layer, Polyglot)")
    print("   • Advanced OSINT (Social, Phone, Email, Dark Web)")
    print("   • Proxy Manager (Rotation, Auto-scrape, Checker)")
    print("   • Keep-Alive System (No 15-min sleep on Render)")
    print("🔥 Ready for action!")
    print("Press Ctrl+C to stop")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
