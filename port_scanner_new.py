import socket
import threading
import time
import argparse
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

class PortScanner:
    def __init__(self, max_threads=100, timeout=1):
        self.max_threads = max_threads
        self.timeout = timeout
        self.open_ports = []
        self.lock = threading.Lock()
        
        # Common ports and services
        self.common_ports = {
            21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 80: "HTTP",
            110: "POP3", 135: "RPC", 139: "NetBIOS", 143: "IMAP", 443: "HTTPS",
            445: "SMB", 993: "IMAPS", 995: "POP3S", 3389: "RDP", 5432: "PostgreSQL",
            3306: "MySQL", 1433: "MSSQL", 6379: "Redis", 8080: "HTTP-Alt"
        }
    
    def scan_port(self, ip, port):
        """Scan a single port."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            result = sock.connect_ex((ip, port))
            sock.close()
            return result == 0
        except:
            return False
    
    def scan_ports(self, ip, ports, jsonl_path=None):
        """Scan multiple ports with threading."""
        print(f"[*] Scanning {ip} on {len(ports)} ports...")
        jsonl = None
        if jsonl_path:
            try:
                jsonl = open(jsonl_path, 'a', encoding='utf-8')
            except Exception as e:
                print(f"[!] Could not open output file {jsonl_path}: {e}")
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = {executor.submit(self.scan_port, ip, port): port for port in ports}
            
            for future in as_completed(futures):
                port = futures[future]
                try:
                    if future.result():
                        service = self.common_ports.get(port, "Unknown")
                        with self.lock:
                            self.open_ports.append((port, service))
                        print(f"[+] {ip}:{port} - {service}")
                        if jsonl:
                            try:
                                jsonl.write(json.dumps({"ip": ip, "port": port, "service": service, "open": True, "ts": int(time.time())}) + "\n")
                            except Exception:
                                pass
                except Exception as e:
                    print(f"[!] Error scanning {ip}:{port} - {e}")
        if jsonl:
            try:
                jsonl.close()
            except Exception:
                pass
        
        return self.open_ports

def main():
    parser = argparse.ArgumentParser(description="Enhanced Port Scanner")
    parser.add_argument("target", help="Target IP address")
    parser.add_argument("-p", "--ports", help="Port range (e.g., 1-1000) or comma-separated list")
    parser.add_argument("-t", "--threads", type=int, default=100, help="Number of threads")
    parser.add_argument("-T", "--timeout", type=float, default=1, help="Timeout in seconds")
    parser.add_argument("--common", action="store_true", help="Scan only common ports")
    parser.add_argument("--jsonl", help="Append JSONL results to this file")
    
    args = parser.parse_args()
    
    scanner = PortScanner(args.threads, args.timeout)
    
    if args.common:
        ports = list(scanner.common_ports.keys())
    elif args.ports:
        if '-' in args.ports:
            start, end = map(int, args.ports.split('-'))
            ports = list(range(start, end + 1))
        else:
            ports = [int(p) for p in args.ports.split(',')]
    else:
        ports = list(range(1, 1025))
    
    start_time = time.time()
    results = scanner.scan_ports(args.target, ports, jsonl_path=args.jsonl)
    end_time = time.time()
    
    print(f"\n[*] Scan completed in {end_time - start_time:.2f} seconds")
    print(f"[*] Found {len(results)} open ports")

if __name__ == "__main__":
    main()