import aiohttp
import asyncio
import random
import time
from typing import List, Dict, Optional
import re

class ProxyManager:
    def __init__(self):
        self.proxies = []
        self.working_proxies = []
        self.proxy_stats = {}
        self.use_proxy = False
        self.current_index = 0
        
    def enable_proxy_mode(self):
        self.use_proxy = True
        
    def disable_proxy_mode(self):
        self.use_proxy = False
        
    def add_proxy(self, proxy: str) -> bool:
        if self._validate_proxy_format(proxy):
            if proxy not in self.proxies:
                self.proxies.append(proxy)
                self.proxy_stats[proxy] = {
                    'success': 0,
                    'failed': 0,
                    'last_check': None,
                    'response_time': 0
                }
            return True
        return False
        
    def add_proxies_bulk(self, proxy_list: List[str]) -> Dict[str, int]:
        added = 0
        invalid = 0
        
        for proxy in proxy_list:
            if self.add_proxy(proxy.strip()):
                added += 1
            else:
                invalid += 1
                
        return {'added': added, 'invalid': invalid, 'total': len(self.proxies)}
        
    def _validate_proxy_format(self, proxy: str) -> bool:
        patterns = [
            r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}:\d{2,5}$',
            r'^http://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}:\d{2,5}$',
            r'^https://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}:\d{2,5}$',
            r'^socks4://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}:\d{2,5}$',
            r'^socks5://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}:\d{2,5}$',
            r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}:\d{2,5}:[^:]+:[^:]+$'
        ]
        
        return any(re.match(pattern, proxy) for pattern in patterns)
        
    def get_proxy(self, rotation: str = 'round-robin') -> Optional[str]:
        if not self.use_proxy:
            return None
            
        if not self.working_proxies:
            self.working_proxies = self.proxies.copy()
            
        if not self.working_proxies:
            return None
            
        if rotation == 'round-robin':
            proxy = self.working_proxies[self.current_index % len(self.working_proxies)]
            self.current_index += 1
            return proxy
        elif rotation == 'random':
            return random.choice(self.working_proxies)
        elif rotation == 'best':
            return self._get_best_proxy()
        else:
            return self.working_proxies[0] if self.working_proxies else None
            
    def _get_best_proxy(self) -> Optional[str]:
        if not self.working_proxies:
            return None
            
        best_proxy = None
        best_score = -1
        
        for proxy in self.working_proxies:
            stats = self.proxy_stats.get(proxy, {})
            total = stats.get('success', 0) + stats.get('failed', 0)
            
            if total == 0:
                score = 50
            else:
                success_rate = (stats.get('success', 0) / total) * 100
                response_time = stats.get('response_time', 999)
                score = success_rate - (response_time / 10)
                
            if score > best_score:
                best_score = score
                best_proxy = proxy
                
        return best_proxy
        
    def mark_success(self, proxy: str, response_time: float = 0):
        if proxy in self.proxy_stats:
            self.proxy_stats[proxy]['success'] += 1
            self.proxy_stats[proxy]['response_time'] = response_time
            self.proxy_stats[proxy]['last_check'] = time.time()
            
            if proxy not in self.working_proxies:
                self.working_proxies.append(proxy)
                
    def mark_failed(self, proxy: str):
        if proxy in self.proxy_stats:
            self.proxy_stats[proxy]['failed'] += 1
            self.proxy_stats[proxy]['last_check'] = time.time()
            
            if self.proxy_stats[proxy]['failed'] > 5:
                if proxy in self.working_proxies:
                    self.working_proxies.remove(proxy)
                    
    async def check_proxy(self, proxy: str, timeout: int = 10) -> Dict[str, any]:
        proxy_url = proxy if '://' in proxy else f'http://{proxy}'
        
        start_time = time.time()
        
        try:
            connector = aiohttp.TCPConnector(ssl=False)
            async with aiohttp.ClientSession(connector=connector) as session:
                async with session.get(
                    'http://httpbin.org/ip',
                    proxy=proxy_url,
                    timeout=aiohttp.ClientTimeout(total=timeout)
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        response_time = time.time() - start_time
                        
                        self.mark_success(proxy, response_time)
                        
                        return {
                            'proxy': proxy,
                            'status': 'working',
                            'response_time': round(response_time, 2),
                            'ip': data.get('origin', 'Unknown'),
                            'type': proxy.split('://')[0] if '://' in proxy else 'http'
                        }
        except asyncio.TimeoutError:
            self.mark_failed(proxy)
            return {'proxy': proxy, 'status': 'timeout', 'error': 'Connection timeout'}
        except Exception as e:
            self.mark_failed(proxy)
            return {'proxy': proxy, 'status': 'failed', 'error': str(e)}
            
    async def check_all_proxies(self, max_concurrent: int = 10) -> Dict[str, any]:
        if not self.proxies:
            return {'working': 0, 'failed': 0, 'total': 0, 'results': []}
            
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def check_with_semaphore(proxy):
            async with semaphore:
                return await self.check_proxy(proxy)
                
        tasks = [check_with_semaphore(proxy) for proxy in self.proxies]
        results = await asyncio.gather(*tasks)
        
        working = sum(1 for r in results if r.get('status') == 'working')
        failed = len(results) - working
        
        return {
            'working': working,
            'failed': failed,
            'total': len(results),
            'results': results
        }
        
    def get_stats(self) -> str:
        output = "📊 **Proxy Statistics**\n\n"
        output += f"**Total Proxies:** {len(self.proxies)}\n"
        output += f"**Working Proxies:** {len(self.working_proxies)}\n"
        output += f"**Proxy Mode:** {'✅ Enabled' if self.use_proxy else '❌ Disabled'}\n\n"
        
        if self.working_proxies:
            output += "**Top 5 Proxies:**\n"
            sorted_proxies = sorted(
                self.working_proxies[:5],
                key=lambda p: self.proxy_stats.get(p, {}).get('success', 0),
                reverse=True
            )
            
            for i, proxy in enumerate(sorted_proxies, 1):
                stats = self.proxy_stats.get(proxy, {})
                success = stats.get('success', 0)
                failed = stats.get('failed', 0)
                total = success + failed
                rate = (success / total * 100) if total > 0 else 0
                response_time = stats.get('response_time', 0)
                
                output += f"{i}. `{proxy}`\n"
                output += f"   Success: {success}/{total} ({rate:.1f}%)\n"
                output += f"   Speed: {response_time:.2f}s\n\n"
        else:
            output += "No working proxies available.\n"
            
        return output
        
    def clear_proxies(self):
        self.proxies.clear()
        self.working_proxies.clear()
        self.proxy_stats.clear()
        self.current_index = 0
        
    def remove_proxy(self, proxy: str) -> bool:
        if proxy in self.proxies:
            self.proxies.remove(proxy)
            if proxy in self.working_proxies:
                self.working_proxies.remove(proxy)
            if proxy in self.proxy_stats:
                del self.proxy_stats[proxy]
            return True
        return False
        
    async def scrape_free_proxies(self) -> Dict[str, int]:
        sources = [
            'https://api.proxyscrape.com/v2/?request=get&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all',
            'https://www.proxy-list.download/api/v1/get?type=http',
            'https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt',
            'https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/http.txt',
            'https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt'
        ]
        
        added = 0
        
        try:
            async with aiohttp.ClientSession() as session:
                for url in sources:
                    try:
                        async with session.get(url, timeout=aiohttp.ClientTimeout(total=15)) as response:
                            if response.status == 200:
                                text = await response.text()
                                proxies = text.strip().split('\n')
                                
                                for proxy in proxies:
                                    proxy = proxy.strip()
                                    if proxy and self.add_proxy(proxy):
                                        added += 1
                    except:
                        continue
                        
        except Exception as e:
            pass
            
        return {'scraped': added, 'total': len(self.proxies)}
        
    def export_proxies(self) -> str:
        return '\n'.join(self.proxies)
        
    def import_proxies_from_text(self, text: str) -> Dict[str, int]:
        lines = text.strip().split('\n')
        return self.add_proxies_bulk(lines)

    async def get_session(self, proxy: Optional[str] = None) -> aiohttp.ClientSession:
        if proxy and self.use_proxy:
            proxy_url = proxy if '://' in proxy else f'http://{proxy}'
            connector = aiohttp.TCPConnector(ssl=False)
            return aiohttp.ClientSession(connector=connector)
        else:
            return aiohttp.ClientSession()
            
    def format_proxy_for_request(self, proxy: Optional[str]) -> Optional[str]:
        if not proxy or not self.use_proxy:
            return None
            
        if '://' in proxy:
            return proxy
        else:
            return f'http://{proxy}'
