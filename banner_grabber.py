import socket
import threading
import time
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

class BannerGrabber:
    def __init__(self, timeout=5, max_threads=50, retries=1, rate_limit_ms=0):
        self.timeout = timeout
        self.max_threads = max_threads
        self.retries = retries
        self.rate_limit_ms = rate_limit_ms
        self.results = []
        self.lock = threading.Lock()
        
        # Service-specific banner grabbing techniques
        self.service_techniques = {
            21: self._grab_ftp_banner,
            22: self._grab_ssh_banner,
            23: self._grab_telnet_banner,
            25: self._grab_smtp_banner,
            53: self._grab_dns_banner,
            80: self._grab_http_banner,
            110: self._grab_pop3_banner,
            143: self._grab_imap_banner,
            443: self._grab_https_banner,
            993: self._grab_imaps_banner,
            995: self._grab_pop3s_banner,
            3389: self._grab_rdp_banner,
            5432: self._grab_postgres_banner,
            3306: self._grab_mysql_banner,
            1433: self._grab_mssql_banner,
            6379: self._grab_redis_banner
        }

    def _connect_tcp(self, host, port):
        """Create a TCP connection with IPv4/IPv6 support and retries."""
        last_err = None
        for attempt in range(self.retries + 1):
            try:
                # Rate limiting between attempts
                if self.rate_limit_ms > 0 and attempt > 0:
                    time.sleep(self.rate_limit_ms / 1000.0)

                for family, socktype, proto, canonname, sockaddr in socket.getaddrinfo(host, port, 0, socket.SOCK_STREAM):
                    try:
                        s = socket.socket(family, socktype, proto)
                        s.settimeout(self.timeout)
                        s.connect(sockaddr)
                        return s
                    except Exception as e:
                        last_err = e
                        try:
                            s.close()
                        except Exception:
                            pass
                # brief backoff
                time.sleep(min(0.2 * (attempt + 1), 1.0))
            except Exception as e:
                last_err = e
        if last_err:
            raise last_err

    def _recv_banner(self, sock, bufsize=2048):
        try:
            data = sock.recv(bufsize)
            return data.decode('utf-8', errors='ignore').strip()
        except Exception:
            return None

    def _grab_ftp_banner(self, host, port):
        """Grab FTP banner."""
        try:
            s = self._connect_tcp(host, port)
            banner = self._recv_banner(s, 1024)
            s.close()
            return banner
        except:
            return None

    def _grab_ssh_banner(self, host, port):
        """Grab SSH banner."""
        try:
            s = self._connect_tcp(host, port)
            banner = self._recv_banner(s, 1024)
            s.close()
            return banner
        except:
            return None

    def _grab_telnet_banner(self, host, port):
        """Grab Telnet banner."""
        try:
            s = self._connect_tcp(host, port)
            banner = self._recv_banner(s, 1024)
            s.close()
            return banner
        except:
            return None

    def _grab_smtp_banner(self, host, port):
        """Grab SMTP banner."""
        try:
            s = self._connect_tcp(host, port)
            banner = self._recv_banner(s, 1024)
            s.close()
            return banner
        except:
            return None

    def _grab_dns_banner(self, host, port):
        """Grab DNS banner (usually no banner)."""
        try:
            s = self._connect_tcp(host, port)
            # DNS over TCP doesn't typically send banners
            s.close()
            return "DNS service detected (no banner)"
        except:
            return None

    def _grab_http_banner(self, host, port):
        """Grab HTTP banner."""
        try:
            s = self._connect_tcp(host, port)
            
            # Send HTTP request
            request = f"GET / HTTP/1.1\r\nHost: {host}\r\nUser-Agent: BannerGrabber/1.0\r\n\r\n"
            s.send(request.encode())
            
            response = self._recv_banner(s, 4096) or ""
            s.close()
            
            # Extract server header
            lines = response.split('\n') if response else []
            for line in lines:
                if line.lower().startswith('server:'):
                    return line.strip()
            
            return "HTTP service detected (no Server header)"
        except:
            return None

    def _grab_https_banner(self, host, port):
        """Grab HTTPS banner."""
        try:
            import ssl
            s = self._connect_tcp(host, port)

            # Wrap with SSL
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            context.set_alpn_protocols(["h2", "http/1.1"])  # ALPN hint
            ssl_sock = context.wrap_socket(s, server_hostname=host)

            # TLS session info
            tls_version = getattr(ssl_sock, 'version', lambda: None)()
            cipher = ssl_sock.cipher()
            negotiated_alpn = getattr(ssl_sock, 'selected_alpn_protocol', lambda: None)()
            cert = None
            try:
                cert = ssl_sock.getpeercert()
            except Exception:
                cert = None

            # Send HTTP request
            request = f"GET / HTTP/1.1\r\nHost: {host}\r\nUser-Agent: BannerGrabber/1.0\r\n\r\n"
            ssl_sock.send(request.encode())

            response = self._recv_banner(ssl_sock, 4096) or ""
            ssl_sock.close()

            server_header = None
            for line in response.split('\n'):
                if line.lower().startswith('server:'):
                    server_header = line.strip()
                    break

            tls_summary = {
                "tls_version": tls_version,
                "cipher": cipher[0] if cipher else None,
                "alpn": negotiated_alpn,
                "cert_subject": cert.get('subject', []) if isinstance(cert, dict) else None,
                "cert_issuer": cert.get('issuer', []) if isinstance(cert, dict) else None,
                "cert_notBefore": cert.get('notBefore') if isinstance(cert, dict) else None,
                "cert_notAfter": cert.get('notAfter') if isinstance(cert, dict) else None
            }

            return f"HTTPS: {server_header or 'no Server header'} | TLS: {json.dumps(tls_summary)}"
        except:
            return None

    def _grab_pop3_banner(self, host, port):
        """Grab POP3 banner."""
        try:
            s = self._connect_tcp(host, port)
            banner = self._recv_banner(s, 1024)
            s.close()
            return banner
        except:
            return None

    def _grab_imap_banner(self, host, port):
        """Grab IMAP banner."""
        try:
            s = self._connect_tcp(host, port)
            banner = self._recv_banner(s, 1024)
            s.close()
            return banner
        except:
            return None

    def _grab_imaps_banner(self, host, port):
        """Grab IMAPS banner."""
        try:
            import ssl
            s = self._connect_tcp(host, port)
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            ssl_sock = context.wrap_socket(s, server_hostname=host)
            banner = self._recv_banner(ssl_sock, 1024)
            ssl_sock.close()
            return f"IMAPS: {banner}"
        except:
            return None

    def _grab_pop3s_banner(self, host, port):
        """Grab POP3S banner."""
        try:
            import ssl
            s = self._connect_tcp(host, port)
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            ssl_sock = context.wrap_socket(s, server_hostname=host)
            banner = self._recv_banner(ssl_sock, 1024)
            ssl_sock.close()
            return f"POP3S: {banner}"
        except:
            return None

    def _grab_rdp_banner(self, host, port):
        """Grab RDP banner."""
        try:
            s = self._connect_tcp(host, port)
            banner = self._recv_banner(s, 1024)
            s.close()
            return banner if banner else "RDP service detected"
        except:
            return None

    def _grab_postgres_banner(self, host, port):
        """Grab PostgreSQL banner."""
        try:
            s = self._connect_tcp(host, port)
            banner = self._recv_banner(s, 1024)
            s.close()
            return banner
        except:
            return None

    def _grab_mysql_banner(self, host, port):
        """Grab MySQL banner."""
        try:
            s = self._connect_tcp(host, port)
            banner = self._recv_banner(s, 1024)
            s.close()
            return banner
        except:
            return None

    def _grab_mssql_banner(self, host, port):
        """Grab MSSQL banner."""
        try:
            s = self._connect_tcp(host, port)
            banner = self._recv_banner(s, 1024)
            s.close()
            return banner
        except:
            return None

    def _grab_redis_banner(self, host, port):
        """Grab Redis banner."""
        try:
            s = self._connect_tcp(host, port)
            banner = self._recv_banner(s, 1024)
            s.close()
            return banner
        except:
            return None

    def grab_banner(self, host, port):
        """Grab banner for a specific host and port."""
        if port in self.service_techniques:
            banner = self.service_techniques[port](host, port)
        else:
            # Generic banner grab
            try:
                s = self._connect_tcp(host, port)
                banner = self._recv_banner(s, 1024)
        s.close()
            except Exception:
                banner = None
        
        return banner

    def grab_banner_batch(self, targets, json_out=None):
        """Grab banners for multiple targets.
        If json_out is provided (path), append JSONL lines for each result.
        """
        print(f"[*] Grabbing banners for {len(targets)} targets...")

        json_file = None
        if json_out:
            try:
                json_file = open(json_out, 'a', encoding='utf-8')
    except Exception as e:
                print(f"[!] Could not open JSON output file: {e}")

        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = {
                executor.submit(self.grab_banner, host, port): (host, port)
                for host, port in targets
            }

            for future in as_completed(futures):
                host, port = futures[future]
                try:
                    banner = future.result()
                    record = {"host": host, "port": port, "banner": banner, "timestamp": int(time.time())}
                    if banner:
                        with self.lock:
                            self.results.append((host, port, banner))
                        print(f"[+] {host}:{port} - {banner}")
                    else:
                        print(f"[-] {host}:{port} - No banner received")
                    if json_file:
                        try:
                            json_file.write(json.dumps(record, ensure_ascii=False) + "\n")
                        except Exception:
                            pass

        if json_file:
            try:
                json_file.close()
            except Exception:
                pass

        return self.results

if __name__ == "__main__":
    # LEGAL DISCLAIMER: This tool is for authorized, non-malicious, and educational activities only.
    # It is designed for simulated environments and ethical research. Do not use for any illegal or unethical purposes.
    # Raw execution: edit these defaults or import and call from another script.
    default_targets = [("127.0.0.1", 21), ("127.0.0.1", 22), ("127.0.0.1", 80), ("127.0.0.1", 443)]
    grabber = BannerGrabber(timeout=5, max_threads=50, retries=1, rate_limit_ms=0)
    grabber.grab_banner_batch(default_targets)