import socket
import argparse
import time
import json
import concurrent.futures
import logging

logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')

def check_port(host, port, timeout=1.0):
    """Checks if a given port is open on a host."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            s.connect((host, port))
            return True
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False

def resolve_targets(target: str):
    """Resolve target (IPv4/IPv6). Returns list of sockaddr tuples for connect."""
    try:
        infos = socket.getaddrinfo(target, None, 0, socket.SOCK_STREAM)
        # Deduplicate by address string
        seen = set()
        sockaddrs = []
        for family, socktype, proto, canonname, sockaddr in infos:
            addr_str = sockaddr[0]
            if addr_str not in seen:
                seen.add(addr_str)
                sockaddrs.append((family, sockaddr[0]))
        return sockaddrs
    except Exception as e:
        logging.error(f"[!] Resolution failed for {target}: {e}")
        return []

def get_banner(host, port, timeout=1.0):
    """Attempts to grab a banner from an open port and identify the service with enhanced probes."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        s.connect((host, port))

        service_info = {"service": "unknown", "banner": "", "version": ""}

        # Enhanced service probes with version detection
        if port == 21:  # FTP
            s.sendall(b"HELP\r\n")
            banner = s.recv(4096).decode('utf-8', errors='ignore')
            if "FTP" in banner:
                service_info["service"] = "FTP"
                if "Version" in banner:
                    service_info["version"] = banner.split("Version")[1].split("\n")[0].strip()

        elif port == 22:  # SSH
            banner = s.recv(4096).decode('utf-8', errors='ignore')
            if "SSH" in banner:
                service_info["service"] = "SSH"
                service_info["version"] = banner.split("SSH-")[1].split(" ")[0] if "SSH-" in banner else ""

        elif port == 23:  # Telnet
            banner = s.recv(4096).decode('utf-8', errors='ignore')
            if "Telnet" in banner:
                service_info["service"] = "Telnet"

        elif port == 25 or port == 587:  # SMTP
            s.sendall(b"EHLO example.com\r\n")
            banner = s.recv(4096).decode('utf-8', errors='ignore')
            if "SMTP" in banner or "ESMTP" in banner:
                service_info["service"] = "SMTP"
                service_info["version"] = banner.split("ESMTP ")[1].split("\n")[0].strip() if "ESMTP " in banner else ""

        elif port == 80 or port == 443:  # HTTP/HTTPS
            s.sendall(b"GET / HTTP/1.0\r\nHost: " + host.encode() + b"\r\n\r\n")
            banner = s.recv(4096).decode('utf-8', errors='ignore')
            if "HTTP" in banner:
                service_info["service"] = "HTTP"
                if "Server:" in banner:
                    service_info["version"] = banner.split("Server:")[1].split("\n")[0].strip()

        elif port == 110:  # POP3
            banner = s.recv(4096).decode('utf-8', errors='ignore')
            if "POP3" in banner:
                service_info["service"] = "POP3"
                service_info["version"] = banner.split("POP3 ")[1].split("\n")[0].strip() if "POP3 " in banner else ""

        elif port == 143:  # IMAP
            banner = s.recv(4096).decode('utf-8', errors='ignore')
            if "IMAP" in banner:
                service_info["service"] = "IMAP"
                service_info["version"] = banner.split("IMAP ")[1].split("\n")[0].strip() if "IMAP " in banner else ""

        elif port == 3306:  # MySQL
            banner = s.recv(4096).decode('utf-8', errors='ignore')
            if "MySQL" in banner:
                service_info["service"] = "MySQL"
                service_info["version"] = banner.split("MySQL ")[1].split("\n")[0].strip() if "MySQL " in banner else ""

        elif port == 5432:  # PostgreSQL
            banner = s.recv(4096).decode('utf-8', errors='ignore')
            if "PostgreSQL" in banner:
                service_info["service"] = "PostgreSQL"
                service_info["version"] = banner.split("PostgreSQL ")[1].split("\n")[0].strip() if "PostgreSQL " in banner else ""

        elif port == 3389:  # RDP
            banner = s.recv(4096).decode('utf-8', errors='ignore')
            if "RDP" in banner or "Remote Desktop" in banner:
                service_info["service"] = "RDP"

        elif port == 5900:  # VNC
            banner = s.recv(4096).decode('utf-8', errors='ignore')
            if "RFB" in banner:
                service_info["service"] = "VNC"
                service_info["version"] = banner.split("RFB ")[1].split("\n")[0].strip() if "RFB " in banner else ""

        else:  # Generic banner grab
            banner = s.recv(4096).decode('utf-8', errors='ignore')

        if banner:
            service_info["banner"] = banner.split('\n')[0]  # Return only the first line of the banner

        s.close()
        return service_info
    except Exception as e:
        logging.debug(f"Could not grab banner from {host}:{port}: {e}")
        return {"service": "unknown", "banner": "", "version": ""}

def connect_check(family, host, port, timeout, retries=1):
    last_err = None
    for attempt in range(retries + 1):
        try:
            s = socket.socket(family, socket.SOCK_STREAM)
            s.settimeout(timeout)
            s.connect((host, port))
            s.close()
            return True
        except Exception as e:
            last_err = e
            try:
                s.close()
            except Exception:
                pass
            time.sleep(min(0.2 * (attempt + 1), 1.0))
    if last_err:
        return False
    return False

def parse_ports(spec: str):
    ports = set()
    if not spec:
        return list(range(1, 1025))
    if ',' in spec:
        for p in spec.split(','):
            p = p.strip()
            if not p:
                continue
            if '-' in p:
                a, b = p.split('-', 1)
                ports.update(range(int(a), int(b) + 1))
            else:
                ports.add(int(p))
    elif '-' in spec:
        a, b = spec.split('-', 1)
        ports.update(range(int(a), int(b) + 1))
    else:
        ports.add(int(spec))
    return sorted(ports)

def scan_target(target: str, ports, timeout=1.0, threads=200, retries=1, jsonl_path=None):
    results = []
    start = time.time()
    addr_list = resolve_targets(target)
    if not addr_list:
        return results

    jsonl = None
    if jsonl_path:
        try:
            jsonl = open(jsonl_path, 'a', encoding='utf-8')
        except Exception as e:
            logging.error(f"[!] Could not open output file {jsonl_path}: {e}")

    logging.info(f"[*] Scanning {target} on {len(ports)} ports with up to {threads} threads")

    def task(port):
        for family, host in addr_list:
            if connect_check(family, host, port, timeout, retries):
                banner_info = get_banner(host, port, timeout)
                rec = {"target": target, "address": host, "port": port, "open": True, "timestamp": int(time.time()), "service": banner_info["service"], "banner": banner_info["banner"]}
                if jsonl:
                    try:
                        jsonl.write(json.dumps(rec) + "\n")
                    except Exception:
                        pass
                return (host, port, banner_info["service"], banner_info["banner"])
        return None

    with concurrent.futures.ThreadPoolExecutor(max_workers=threads) as executor:
        futures = {executor.submit(task, p): p for p in ports}
        for future in concurrent.futures.as_completed(futures):
            port = futures[future]
            try:
                res = future.result()
                if res:
                    host, p, service, banner = res
                    logging.info(f"[+] {target} ({host}):{p} OPEN - Service: {service} - Banner: {banner}")
                    results.append({"address": host, "port": p, "service": service, "banner": banner})
            except Exception as e:
                logging.error(f"[!] Error on port {port}: {e}")

    if jsonl:
        try:
            jsonl.close()
        except Exception:
            pass

    dur = time.time() - start
    logging.info(f"\n[*] Completed in {dur:.2f}s, open ports: {len(results)}")
    return results

def scan_targets(targets, ports, num_threads):
    """Scans a list of targets for open ports and attempts to grab banners."""
    all_results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=num_threads) as executor:
        future_to_target = {executor.submit(scan_target, target['host'], ports, threads=num_threads): target for target in targets}
        for future in concurrent.futures.as_completed(future_to_target):
            target = future_to_target[future]
            try:
                results = future.result()
                all_results.extend(results)
            except Exception as exc:
                logging.error(f'Target {target['host']} generated an exception: {exc}')
    return all_results

def main():
    parser = argparse.ArgumentParser(description="Threaded Network Scanner (IPv4/IPv6)")
    parser.add_argument('--target', type=str, help='Target host or IP address.')
    parser.add_argument('--target-file', type=str, help='File containing a list of target hosts or IP addresses, one per line.')
    parser.add_argument('--ports', type=str, default='1-1024', help='Ports to scan (e.g., "80,443,8080" or "1-1024").')
    parser.add_argument('--threads', type=int, default=10, help='Number of threads to use for scanning.')
    args = parser.parse_args()

    targets = []
    if args.target:
        targets.append({'host': args.target})
    elif args.target_file:
        with open(args.target_file, 'r') as f:
            for line in f:
                targets.append({'host': line.strip()})

    if not targets:
        print("No targets specified. Use --target or --target-file.")
        return

    ports = parse_ports(args.ports)

    print(f"Scanning {len(targets)} target(s) on {len(ports)} port(s) with {args.threads} threads...")
    results = scan_targets(targets, ports, args.threads)

    if results:
        print("\nScan Results:")
        for res in results:
            print(f"Host: {res['address']}\tPort: {res['port']}\tService: {res['service']}\tBanner: {res['banner']}")
    else:
        print("No open ports found.")

if __name__ == "__main__":
    main()