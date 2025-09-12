import requests
import argparse
import threading
import time
import os
import socket
import ssl
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse
import json
import math
from requests.adapters import HTTPAdapter
import logging
import dns.resolver

try:
    from urllib3.util.retry import Retry
except Exception:
    Retry = None

logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')

class SubdomainEnumerator:
    def __init__(self, domain, wordlist_path, max_threads=50, timeout=3, resolvers=None):
        self.domain = domain.lower().strip()
        self.wordlist_path = wordlist_path
        self.max_threads = max_threads
        self.timeout = timeout
        self.found_subdomains = []
        self.lock = threading.Lock()
        self.checked_count = 0
        self.start_time = None
        self.session = requests.Session()
        self.wildcard_ip = None
        self.resolvers = resolvers if resolvers else []

        # Set UA and retries/pooling
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) SubdomainEnumerator/1.0'
        })
        try:
            retry_strategy = Retry(
                total=2,
                status_forcelist=[429, 500, 502, 503, 504],
                allowed_methods=["HEAD", "GET"],
                backoff_factor=0.3,
            ) if Retry else None
            adapter = HTTPAdapter(max_retries=retry_strategy, pool_connections=50, pool_maxsize=50)
            self.session.mount("http://", adapter)
            self.session.mount("https://", adapter)
        except Exception as e:
            logging.warning(f"[!] Failed to set up HTTPAdapter with retries: {e}")
        
        # Common subdomain wordlist if file doesn't exist
        self.default_wordlist = [
            "www", "mail", "ftp", "localhost", "webmail", "smtp", "pop", "ns1", "webdisk", "ns2",
            "cpanel", "whm", "autodiscover", "autoconfig", "m", "imap", "test", "ns", "blog",
            "pop3", "dev", "www2", "admin", "forum", "news", "vpn", "ns3", "mail2", "new",
            "mysql", "old", "www1", "beta", "shop", "api", "secure", "demo", "app", "www3",
            "mail3", "search", "staging", "server", "mx", "chat", "wap", "my", "svn", "mail1",
            "sites", "proxy", "ads", "host", "crm", "cms", "backup", "mx1", "static", "docs",
            "beta2", "staging2", "api2", "news2", "www4", "mail4", "new2", "mx2", "cdn2",
            "api3", "secure2", "mail5", "mx3", "cdn3", "api4", "secure3", "mail6", "mx4",
            "cdn4", "api5", "secure4", "mail7", "mx5", "cdn5", "api6", "secure5", "mail8",
            "mx6", "cdn6", "api7", "secure6", "mail9", "mx7", "cdn7", "api8", "secure7",
            "mail10", "mx8", "cdn8", "api9", "secure8", "mail11", "mx9", "cdn9", "api10",
            "secure9", "mail12", "mx10", "cdn10", "api11", "secure10", "mail13", "mx11",
            "cdn11", "api12", "secure11", "mail14", "mx12", "cdn12", "api13", "secure12",
            "mail15", "mx13", "cdn13", "api14", "secure13", "mail16", "mx14", "cdn14",
            "api15", "secure14", "mail17", "mx15", "cdn15", "api16", "secure15", "mail18",
            "mx16", "cdn16", "api17", "secure16", "mail19", "mx17", "cdn17", "api18",
            "secure17", "mail20", "mx18", "cdn18", "api19", "secure19", "mail21", "mx19",
            "cdn19", "api20", "secure20"
        ]

    def _check_wildcard(self):
        """Checks for wildcard DNS entries by resolving a non-existent subdomain."""
        try:
            test_subdomain = f"nonexistent-{os.urandom(8).hex()}.{self.domain}"
            resolver = dns.resolver.Resolver()
            if self.resolvers:
                resolver.nameservers = self.resolvers
            answers = resolver.resolve(test_subdomain, 'A')
            self.wildcard_ip = answers[0].address
            logging.warning(f"[!] Wildcard DNS detected. All subdomains might resolve to {self.wildcard_ip}")
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
            self.wildcard_ip = None
        except Exception as e:
            logging.error(f"[!] Error checking for wildcard DNS: {e}")
            self.wildcard_ip = None

    def load_wordlist(self):
        """Load subdomain wordlist from file or use default."""
        if os.path.exists(self.wordlist_path):
            try:
                with open(self.wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
                    wordlist = [line.strip() for line in f if line.strip()]
                logging.info(f"[*] Loaded {len(wordlist)} subdomains from {self.wordlist_path}")
                return wordlist
            except Exception as e:
                logging.error(f"[!] Error reading wordlist: {e}")
                logging.info("[*] Using default wordlist")
                return self.default_wordlist
        else:
            logging.warning(f"[!] Wordlist not found at {self.wordlist_path}")
            logging.info("[*] Using default wordlist")
            return self.default_wordlist
    
    def check_subdomain_http(self, subdomain):
        """Check if subdomain exists via HTTP/HTTPS."""
        subdomain_url = f"{subdomain}.{self.domain}"
        
        # Try HTTP first
        try:
            response = self.session.get(f"http://{subdomain_url}", timeout=self.timeout, allow_redirects=True)
            if response.status_code < 400:
                return {
                    'subdomain': subdomain_url,
                    'protocol': 'http',
                    'status_code': response.status_code,
                    'title': self.extract_title(response.text),
                    'server': response.headers.get('Server', 'Unknown')
                }
        except requests.exceptions.RequestException as e:
            logging.debug(f"HTTP request to http://{subdomain_url} failed: {e}")
        
        # Try HTTPS
        try:
            response = self.session.get(f"https://{subdomain_url}", timeout=self.timeout, allow_redirects=True)
            if response.status_code < 400:
                return {
                    'subdomain': subdomain_url,
                    'protocol': 'https',
                    'status_code': response.status_code,
                    'title': self.extract_title(response.text),
                    'server': response.headers.get('Server', 'Unknown')
                }
        except requests.exceptions.RequestException as e:
            logging.debug(f"HTTPS request to https://{subdomain_url} failed: {e}")
        
        return None
    
    def check_subdomain_dns(self, subdomain):
        """Check if subdomain exists via DNS resolution."""
        subdomain_full = f"{subdomain}.{self.domain}"
        
        try:
            resolver = dns.resolver.Resolver()
            if self.resolvers:
                resolver.nameservers = self.resolvers
            
            # Try A record
            answers = resolver.resolve(subdomain_full, 'A')
            ip = answers[0].address
            if ip and (self.wildcard_ip is None or ip != self.wildcard_ip):
                return {
                    'subdomain': subdomain_full,
                    'ip': ip,
                    'type': 'A'
                }
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
            pass
        except Exception as e:
            logging.debug(f"DNS resolution for {subdomain_full} failed: {e}")
        
        try:
            resolver = dns.resolver.Resolver()
            if self.resolvers:
                resolver.nameservers = self.resolvers
            
            # Try CNAME record
            answers = resolver.resolve(subdomain_full, 'CNAME')
            cname = str(answers[0].target)
            if cname and (self.wildcard_ip is None or cname != self.wildcard_ip):
                return {
                    'subdomain': subdomain_full,
                    'cname': cname,
                    'type': 'CNAME'
                }
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
            pass
        except Exception as e:
            logging.debug(f"CNAME resolution for {subdomain_full} failed: {e}")
        
        try:
            resolver = dns.resolver.Resolver()
            if self.resolvers:
                resolver.nameservers = self.resolvers
            
            # Try MX record
            answers = resolver.resolve(subdomain_full, 'MX')
            mx_records = [str(r.exchange) for r in answers]
            if mx_records:
                return {
                    'subdomain': subdomain_full,
                    'mx_records': mx_records,
                    'type': 'MX'
                }
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
            pass
        except Exception as e:
            logging.debug(f"MX resolution for {subdomain_full} failed: {e}")

        try:
            resolver = dns.resolver.Resolver()
            if self.resolvers:
                resolver.nameservers = self.resolvers
            
            # Try NS record
            answers = resolver.resolve(subdomain_full, 'NS')
            ns_records = [str(r.target) for r in answers]
            if ns_records:
                return {
                    'subdomain': subdomain_full,
                    'ns_records': ns_records,
                    'type': 'NS'
                }
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
            pass
        except Exception as e:
            logging.debug(f"NS resolution for {subdomain_full} failed: {e}")

        try:
            resolver = dns.resolver.Resolver()
            if self.resolvers:
                resolver.nameservers = self.resolvers
            
            # Try TXT record
            answers = resolver.resolve(subdomain_full, 'TXT')
            txt_records = [str(r.strings[0].decode()) for r in answers]
            if txt_records:
                return {
                    'subdomain': subdomain_full,
                    'txt_records': txt_records,
                    'type': 'TXT'
                }
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
            pass
        except Exception as e:
            logging.debug(f"TXT resolution for {subdomain_full} failed: {e}")
        
        return None

    def _reverse_dns_lookup(self, ip_address):
        """Performs a reverse DNS lookup for a given IP address."""
        try:
            hostname, _, _ = socket.gethostbyaddr(ip_address)
            return hostname
        except socket.herror:
            return None
        except Exception as e:
            logging.debug(f"Reverse DNS lookup for {ip_address} failed: {e}")
            return None

    def extract_title(self, html_content):
        """Extract page title from HTML content."""
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html_content, 'html.parser')
            title = soup.find('title')
            return title.get_text().strip() if title else "No title"
        except ImportError:
            logging.warning("BeautifulSoup not found. Cannot extract page titles. Install with: pip install beautifulsoup4")
            return "N/A (BeautifulSoup not installed)"
        except Exception as e:
            logging.debug(f"Error extracting title: {e}")
            return "No title"
    
    def check_subdomain_batch(self, subdomains, check_type='http'):
        """Check a batch of subdomains."""
        
        for subdomain in subdomains:
            result = None
            if check_type == 'http':
                result = self.check_subdomain_http(subdomain)
            else: # DNS check
                result = self.check_subdomain_dns(subdomain)
            
            if result:
                with self.lock:
                    self.found_subdomains.append(result)
                    if check_type == 'http':
                        logging.info(f"[+] {result['subdomain']} ({result['protocol']}) - {result['status_code']} - {result['title']}")
                    else:
                        logging.info(f"[+] {result['subdomain']} ({result['type']}) - {result.get('ip', result.get('cname', 'N/A'))}")
                        if result.get('ip'):
                            reverse_hostname = self._reverse_dns_lookup(result['ip'])
                            if reverse_hostname:
                                logging.info(f"    [->] Reverse DNS: {reverse_hostname}")
            
            with self.lock:
                self.checked_count += 1
                if self.checked_count % 100 == 0:
                    elapsed = time.time() - self.start_time
                    rate = self.checked_count / elapsed if elapsed > 0 else 0
                    logging.info(f"[*] Checked {self.checked_count} subdomains ({rate:.0f} s/s)")
        
    def enumerate_subdomains(self, check_type='http'):
        """Main subdomain enumeration function."""
        logging.info(f"[*] Enumerating subdomains for {self.domain}")
        logging.info(f"[*] Using {self.max_threads} threads")
        logging.info(f"[*] Check type: {check_type}")
        
        if check_type == 'dns':
            self._check_wildcard()

        wordlist = self.load_wordlist()
        self.start_time = time.time()
        
        # Split wordlist into chunks for threading
        chunk_size = max(1, math.ceil(len(wordlist) / max(1, self.max_threads)))
        subdomain_chunks = [wordlist[i:i + chunk_size] for i in range(0, len(wordlist), chunk_size)]
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = [
                executor.submit(self.check_subdomain_batch, chunk, check_type)
                for chunk in subdomain_chunks
            ]
            
            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as e:
                    logging.error(f"[!] Error in subdomain check: {e}")
        
        end_time = time.time()
        scan_duration = end_time - self.start_time
        
        logging.info(f"\n[*] Scan completed in {scan_duration:.2f} seconds")
        logging.info(f"[*] Checked {self.checked_count} subdomains")
        logging.info(f"[*] Found {len(self.found_subdomains)} valid subdomains")
        
        return self.found_subdomains
    
    def save_results(self, filename=None):
        """Save results to file."""
        if not filename:
            filename = f"subdomains_{self.domain}_{int(time.time())}.json"
        
        results = {
            'domain': self.domain,
            'scan_time': time.time(),
            'total_found': len(self.found_subdomains),
            'subdomains': self.found_subdomains
        }
        
        try:
            with open(filename, 'w') as f:
                json.dump(results, f, indent=2)
            logging.info(f"[*] Results saved to {filename}")
            return filename
        except Exception as e:
            logging.error(f"[!] Error saving results to {filename}: {e}")
            return None

def main():
    parser = argparse.ArgumentParser(description="Enhanced Subdomain Enumerator")
    parser.add_argument("domain", help="Target domain to enumerate")
    parser.add_argument("-w", "--wordlist", default="subdomains.txt", help="Path to subdomain wordlist")
    parser.add_argument("-t", "--threads", type=int, default=50, help="Number of threads")
    parser.add_argument("-T", "--timeout", type=int, default=3, help="Request timeout in seconds")
    parser.add_argument("-d", "--dns-only", action="store_true", help="Only check DNS resolution")
    parser.add_argument("-o", "--output", help="Output file for results")
    parser.add_argument("-r", "--resolvers", nargs='+', help="List of custom DNS resolvers to use")
    
    args = parser.parse_args()
    
    enumerator = SubdomainEnumerator(args.domain, args.wordlist, args.threads, args.timeout, args.resolvers)
    
    check_type = 'dns' if args.dns_only else 'http'
    results = enumerator.enumerate_subdomains(check_type)
    
    if results:
        logging.info(f"\n--- Discovered Subdomains ({len(results)}) ---")
        for result in results:
            if 'protocol' in result:
                logging.info(f"{result['subdomain']} ({result['protocol']}) - {result['status_code']} - {result['title']}")
            else:
                logging.info(f"{result['subdomain']} ({result['type']}) - {result.get('ip', result.get('cname', 'N/A'))}")
    
    if args.output:
        enumerator.save_results(args.output)
    elif results:
        enumerator.save_results()

if __name__ == "__main__":
    logging.info("\n[LEGAL DISCLAIMER]\nThis tool is for educational and ethical testing purposes only. Unauthorized use of this tool against any system or network is illegal and strictly prohibited. The developer is not responsible for any misuse or damage caused by this software.\n")
    main()