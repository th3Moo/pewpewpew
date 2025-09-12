import subprocess
import platform
import socket
import threading
import time
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import ipaddress

class NetworkReconnaissance:
    def __init__(self, max_threads=100, timeout=1):
        self.max_threads = max_threads
        self.timeout = timeout
        self.active_hosts = []
        self.lock = threading.Lock()
        
    def ping_host(self, ip_address):
        """Ping a single host to check if it's alive."""
    param = "-n 1 -w 100" if platform.system().lower() == "windows" else "-c 1 -W 1"
        command = ["ping", param, ip_address]
        
        try:
            output = subprocess.run(command, capture_output=True, text=True, timeout=self.timeout)
            if "ttl=" in output.stdout.lower() or "time=" in output.stdout.lower():
                return ip_address
        except (subprocess.TimeoutExpired, Exception):
            pass
        return None
    
    def tcp_scan_host(self, ip_address, ports):
        """Scan TCP ports on a host."""
        open_ports = []
        for port in ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(self.timeout)
                result = sock.connect_ex((ip_address, port))
                if result == 0:
                    open_ports.append(port)
                sock.close()
            except:
                pass
        return open_ports if open_ports else None
    
    def get_hostname(self, ip_address):
        """Get hostname for an IP address."""
        try:
            hostname = socket.gethostbyaddr(ip_address)[0]
            return hostname
        except:
            return "Unknown"
    
    def arp_scan(self, network):
        """Perform ARP scan for local network discovery."""
        print(f"[*] Performing ARP scan on {network}")
        active_hosts = []
        
        try:
            if platform.system().lower() == "windows":
                # Windows ARP scan
                result = subprocess.run(["arp", "-a"], capture_output=True, text=True)
                lines = result.stdout.split('\n')
                for line in lines:
                    if network.split('.')[0] in line and '(' in line and ')' in line:
                        ip = line.split('(')[1].split(')')[0]
                        if ip.startswith(network.split('.')[0]):
                            active_hosts.append(ip)
            else:
                # Linux ARP scan using nmap if available
                try:
                    result = subprocess.run(["nmap", "-sn", network], capture_output=True, text=True)
                    lines = result.stdout.split('\n')
                    for line in lines:
                        if "Nmap scan report for" in line:
                            ip = line.split()[-1].strip('()')
                            active_hosts.append(ip)
                except FileNotFoundError:
                    print("[!] nmap not found, falling back to ping scan")
                    return None
        except Exception as e:
            print(f"[!] ARP scan error: {e}")
            return None
        
        return active_hosts
    
    def discover_hosts(self, network, scan_type="ping"):
        """Discover active hosts on a network."""
        print(f"[*] Starting {scan_type} scan on {network}")
        
        if scan_type == "arp":
            return self.arp_scan(network)
        
        # Parse network range
        try:
            if '/' in network:
                # CIDR notation
                network_obj = ipaddress.ip_network(network, strict=False)
                ip_list = [str(ip) for ip in network_obj.hosts()]
            elif '-' in network:
                # Range notation (192.168.1.1-254)
                base_ip = network.split('-')[0]
                start = int(base_ip.split('.')[-1])
                end = int(network.split('-')[1])
                base = '.'.join(base_ip.split('.')[:-1]) + '.'
                ip_list = [f"{base}{i}" for i in range(start, end + 1)]
            else:
                # Single IP
                ip_list = [network]
        except Exception as e:
            print(f"[!] Invalid network format: {e}")
            return []
        
        print(f"[*] Scanning {len(ip_list)} IP addresses...")
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = {executor.submit(self.ping_host, ip): ip for ip in ip_list}
            
            for future in as_completed(futures):
                ip = futures[future]
                try:
                    result = future.result()
                    if result:
                        with self.lock:
                            self.active_hosts.append(result)
                        print(f"[+] {result} is UP")
                except Exception as e:
                    print(f"[!] Error scanning {ip}: {e}")
        
        return self.active_hosts
    
    def port_scan_hosts(self, hosts, ports):
        """Scan ports on discovered hosts."""
        if not hosts:
            print("[!] No hosts to scan")
            return {}
        
        print(f"[*] Port scanning {len(hosts)} hosts on ports {ports}")
        results = {}
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = {executor.submit(self.tcp_scan_host, host, ports): host for host in hosts}
            
            for future in as_completed(futures):
                host = futures[future]
                try:
                    open_ports = future.result()
                    if open_ports:
                        hostname = self.get_hostname(host)
                        results[host] = {
                            'hostname': hostname,
                            'open_ports': open_ports
                        }
                        print(f"[+] {host} ({hostname}): {open_ports}")
                except Exception as e:
                    print(f"[!] Error port scanning {host}: {e}")
        
        return results
    
    def comprehensive_scan(self, network, common_ports=None):
        """Perform comprehensive network reconnaissance."""
        if common_ports is None:
            common_ports = [21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445, 993, 995, 3389, 5432, 3306, 1433]
        
        print(f"[*] Starting comprehensive network reconnaissance on {network}")
        start_time = time.time()
        
        # Step 1: Host discovery
        hosts = self.discover_hosts(network)
        
        if not hosts:
            print("[-] No active hosts found")
            return {}
        
        print(f"\n[*] Found {len(hosts)} active hosts")
        
        # Step 2: Port scanning
        port_results = self.port_scan_hosts(hosts, common_ports)
        
        # Step 3: Generate report
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"\n[*] Reconnaissance completed in {duration:.2f} seconds")
        print(f"[*] Active hosts: {len(hosts)}")
        print(f"[*] Hosts with open ports: {len(port_results)}")
        
        return {
            'network': network,
            'active_hosts': hosts,
            'port_scan_results': port_results,
            'scan_duration': duration
        }

    def generate_report(self, report):
        """Generates a text report of the network reconnaissance scan."""
        report_filename = f"network_recon_report_{int(time.time())}.txt"
        with open(report_filename, 'w') as f:
            f.write("--- Network Reconnaissance Report ---\n")
            f.write(f"Scan Date: {time.ctime()}\n")
            f.write(f"Network Scanned: {report['network']}\n")
            f.write(f"Scan Duration: {report['scan_duration']:.2f} seconds\n")
            f.write(f"\nActive Hosts Found: {len(report['active_hosts'])}\n")
            for host in report['active_hosts']:
                f.write(f"- {host}\n")
            
            f.write(f"\nHosts with Open Ports: {len(report['port_scan_results'])}\n")
            for host, data in report['port_scan_results'].items():
                f.write(f"\nHost: {host} ({data['hostname']})\n")
                f.write(f"  Open Ports: {', '.join(map(str, data['open_ports']))}\n")
        print(f"[*] Report saved to {report_filename}")

def main():
    parser = argparse.ArgumentParser(description="Enhanced Network Reconnaissance Tool")
    parser.add_argument("network", help="Network to scan (e.g., 192.168.1.0/24, 192.168.1.1-254, 192.168.1.1)")
    parser.add_argument("-t", "--threads", type=int, default=100, help="Number of threads")
    parser.add_argument("-T", "--timeout", type=float, default=1, help="Timeout in seconds")
    parser.add_argument("-s", "--scan-type", choices=["ping", "arp"], default="ping", help="Scan type")
    parser.add_argument("-p", "--ports", help="Ports to scan (e.g., 1-1000, 80,443,22)")
    parser.add_argument("--comprehensive", action="store_true", help="Perform comprehensive scan")
    
    args = parser.parse_args()
    
    recon = NetworkReconnaissance(args.threads, args.timeout)
    
    if args.ports:
        # Parse ports
        if '-' in args.ports:
            start, end = map(int, args.ports.split('-'))
            ports = list(range(start, end + 1))
        else:
            ports = [int(p) for p in args.ports.split(',')]
    else:
        ports = [21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445, 993, 995, 3389]
    
    if args.comprehensive:
        results = recon.comprehensive_scan(args.network, ports)
        
        if results['port_scan_results']:
            print("\n--- Network Reconnaissance Report ---")
            for host, data in results['port_scan_results'].items():
                print(f"\n{host} ({data['hostname']})")
                print(f"  Open ports: {data['open_ports']}")
    else:
        # Simple host discovery
        hosts = recon.discover_hosts(args.network, args.scan_type)
        
        if hosts and args.ports:
            # Port scan discovered hosts
            recon.port_scan_hosts(hosts, ports)

if __name__ == "__main__":
    main()