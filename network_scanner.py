import asyncio
import socket
import dns.resolver
import whois
from datetime import datetime
from config import Config

class NetworkScanner:
    def __init__(self):
        self.timeout = Config.TIMEOUT
    
    async def port_scan(self, target, ports="common"):
        try:
            if ports == "common":
                port_list = Config.COMMON_PORTS
            else:
                port_list = [int(p.strip()) for p in ports.split(',')]
            
            open_ports = []
            
            for port in port_list:
                if await self.check_port(target, port):
                    open_ports.append(port)
            
            result = f"🔍 **Port Scan Results**\n\n"
            result += f"Target: `{target}`\n"
            result += f"Scanned Ports: {len(port_list)}\n"
            result += f"Open Ports: {len(open_ports)}\n\n"
            
            if open_ports:
                result += "**Open Ports:**\n"
                for port in open_ports:
                    service = self.get_service_name(port)
                    result += f"• Port {port} - {service}\n"
            else:
                result += "❌ No open ports found"
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    async def check_port(self, target, port):
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(target, port),
                timeout=self.timeout
            )
            writer.close()
            await writer.wait_closed()
            return True
        except:
            return False
    
    def get_service_name(self, port):
        services = {
            21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
            53: "DNS", 80: "HTTP", 110: "POP3", 143: "IMAP",
            443: "HTTPS", 445: "SMB", 3306: "MySQL",
            3389: "RDP", 5432: "PostgreSQL", 8080: "HTTP-Alt",
            8443: "HTTPS-Alt"
        }
        return services.get(port, "Unknown")
    
    async def dns_lookup(self, domain):
        try:
            result = f"🌐 **DNS Lookup Results**\n\n"
            result += f"Domain: `{domain}`\n\n"
            
            try:
                a_records = dns.resolver.resolve(domain, 'A')
                result += "**A Records (IPv4):**\n"
                for rdata in a_records:
                    result += f"• {rdata}\n"
                result += "\n"
            except:
                pass
            
            try:
                aaaa_records = dns.resolver.resolve(domain, 'AAAA')
                result += "**AAAA Records (IPv6):**\n"
                for rdata in aaaa_records:
                    result += f"• {rdata}\n"
                result += "\n"
            except:
                pass
            
            try:
                mx_records = dns.resolver.resolve(domain, 'MX')
                result += "**MX Records (Mail):**\n"
                for rdata in mx_records:
                    result += f"• {rdata.exchange} (Priority: {rdata.preference})\n"
                result += "\n"
            except:
                pass
            
            try:
                ns_records = dns.resolver.resolve(domain, 'NS')
                result += "**NS Records (Nameservers):**\n"
                for rdata in ns_records:
                    result += f"• {rdata}\n"
                result += "\n"
            except:
                pass
            
            try:
                txt_records = dns.resolver.resolve(domain, 'TXT')
                result += "**TXT Records:**\n"
                for rdata in txt_records:
                    result += f"• {rdata}\n"
            except:
                pass
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    async def whois_lookup(self, domain):
        try:
            w = whois.whois(domain)
            
            result = f"🔎 **WHOIS Lookup**\n\n"
            result += f"Domain: `{domain}`\n\n"
            
            if w.domain_name:
                if isinstance(w.domain_name, list):
                    result += f"**Domain Name:** {w.domain_name[0]}\n"
                else:
                    result += f"**Domain Name:** {w.domain_name}\n"
            
            if w.registrar:
                result += f"**Registrar:** {w.registrar}\n"
            
            if w.creation_date:
                if isinstance(w.creation_date, list):
                    result += f"**Created:** {w.creation_date[0]}\n"
                else:
                    result += f"**Created:** {w.creation_date}\n"
            
            if w.expiration_date:
                if isinstance(w.expiration_date, list):
                    result += f"**Expires:** {w.expiration_date[0]}\n"
                else:
                    result += f"**Expires:** {w.expiration_date}\n"
            
            if w.name_servers:
                result += f"\n**Name Servers:**\n"
                for ns in w.name_servers:
                    result += f"• {ns}\n"
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
