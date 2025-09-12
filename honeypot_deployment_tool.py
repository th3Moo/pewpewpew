import argparse
import socket
import threading
import time
import os

class HoneypotDeploymentTool:
    """
    A conceptual example of a Honeypot Deployment Tool.
    This tool simulates deploying and managing honeypots to attract and detect malicious activities.

    WARNING: This tool is for educational and ethical hacking purposes ONLY.
    Deploying honeypots and collecting data may have legal implications depending on your jurisdiction
    and the nature of the data collected. Ensure you comply with all applicable laws and regulations.
    Unauthorized access to or manipulation of systems is illegal and harmful. Do not deploy or use
    this code on any system without explicit permission. The developer is not
    responsible for any misuse or damage caused by this software.
    """

    def __init__(self, log_file="honeypot.log"):
        self.log_file = log_file
        self.running_honeypots = {}
        self._init_log_file()

    def _init_log_file(self):
        if not os.path.exists(self.log_file):
            with open(self.log_file, "w") as f:
                f.write(f"Honeypot Log - Initialized at {time.ctime()}\n")
                f.write("----------------------------------------------------\n")

    def _log_interaction(self, service_name, client_address, data):
        timestamp = time.ctime()
        log_entry = f"[{timestamp}] [{service_name}] Connection from {client_address}: {data}\n"
        with open(self.log_file, "a") as f:
            f.write(log_entry)
        print(f"[LOG] {log_entry.strip()}")

    def _handle_tcp_honeypot(self, service_name, host, port):
        try:
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server_socket.bind((host, port))
            server_socket.listen(5)
            print(f"[+] TCP Honeypot '{service_name}' listening on {host}:{port}")

            while self.running_honeypots.get(service_name, False):
                conn, addr = server_socket.accept()
                client_address = f"{addr[0]}:{addr[1]}"
                print(f"[+] TCP Honeypot '{service_name}': Connection from {client_address}")
                try:
                    conn.settimeout(5) # Timeout for receiving data
                    data = conn.recv(1024).decode('utf-8', errors='ignore').strip()
                    if data:
                        self._log_interaction(service_name, client_address, data)
                        # Simulate a response
                        conn.sendall(f"Welcome to {service_name} service.\n".encode())
                except socket.timeout:
                    self._log_interaction(service_name, client_address, "No data received (timeout).")
                except Exception as e:
                    self._log_interaction(service_name, client_address, f"Error handling connection: {e}")
                finally:
                    conn.close()
        except Exception as e:
            print(f"[-] Error starting TCP Honeypot '{service_name}' on {host}:{port}: {e}")
        finally:
            if 'server_socket' in locals():
                server_socket.close()
            print(f"[-] TCP Honeypot '{service_name}' on {host}:{port} stopped.")

    def _handle_udp_honeypot(self, service_name, host, port):
        try:
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            server_socket.bind((host, port))
            print(f"[+] UDP Honeypot '{service_name}' listening on {host}:{port}")

            while self.running_honeypots.get(service_name, False):
                try:
                    server_socket.settimeout(1) # Short timeout to check running status
                    data, addr = server_socket.recvfrom(1024)
                    client_address = f"{addr[0]}:{addr[1]}"
                    decoded_data = data.decode('utf-8', errors='ignore').strip()
                    self._log_interaction(service_name, client_address, decoded_data)
                    # Simulate a response
                    server_socket.sendto(f"ACK: {decoded_data}\n".encode(), addr)
                except socket.timeout:
                    pass # No data received, continue loop
                except Exception as e:
                    self._log_interaction(service_name, client_address, f"Error handling UDP packet: {e}")
        except Exception as e:
            print(f"[-] Error starting UDP Honeypot '{service_name}' on {host}:{port}: {e}")
        finally:
            if 'server_socket' in locals():
                server_socket.close()
            print(f"[-] UDP Honeypot '{service_name}' on {host}:{port} stopped.")

    def deploy_honeypot(self, service_name, protocol, host, port):
        if service_name in self.running_honeypots and self.running_honeypots[service_name]:
            print(f"[-] Honeypot '{service_name}' is already running.")
            return

        self.running_honeypots[service_name] = True
        if protocol.lower() == "tcp":
            thread = threading.Thread(target=self._handle_tcp_honeypot, args=(service_name, host, port))
        elif protocol.lower() == "udp":
            thread = threading.Thread(target=self._handle_udp_honeypot, args=(service_name, host, port))
        else:
            print(f"[-] Unsupported protocol: {protocol}. Only TCP and UDP are supported.")
            self.running_honeypots[service_name] = False
            return
        
        thread.daemon = True
        thread.start()
        print(f"[+] Deployed {protocol.upper()} honeypot '{service_name}' on {host}:{port}")

    def stop_honeypot(self, service_name):
        if service_name in self.running_honeypots and self.running_honeypots[service_name]:
            self.running_honeypots[service_name] = False
            print(f"[+] Stopping honeypot '{service_name}'...")
        else:
            print(f"[-] Honeypot '{service_name}' is not running.")

    def list_honeypots(self):
        print("\n--- Currently Deployed Honeypots ---")
        if not self.running_honeypots:
            print("No honeypots currently deployed.")
            return
        for name, status in self.running_honeypots.items():
            print(f"  - {name}: {'Running' if status else 'Stopped'}")
        print("------------------------------------")


if __name__ == "__main__":
    # Legal Warning
    print("--------------------------------------------------------------------")
    print("WARNING: This tool is for educational and ethical hacking purposes ONLY.")
    print("Deploying honeypots and collecting data may have legal implications depending on your jurisdiction")
    print("and the nature of the data collected. Ensure you comply with all applicable laws and regulations.")
    print("Unauthorized access to or manipulation of systems is illegal and harmful. Do not deploy or use")
    print("this code on any system without explicit permission. The developer is not")
    print("responsible for any misuse or damage caused by this software.")
    print("--------------------------------------------------------------------\n")

    parser = argparse.ArgumentParser(description="Conceptual Honeypot Deployment Tool.")
    subparsers = parser.add_subparsers(dest="action", help="Action to perform.")

    # Deploy Honeypot subcommand
    deploy_parser = subparsers.add_parser("deploy", help="Deploy a honeypot service.")
    deploy_parser.add_argument("--name", required=True, help="Name for this honeypot instance.")
    deploy_parser.add_argument("--protocol", required=True, choices=["tcp", "udp"], help="Protocol for the honeypot (tcp or udp).")
    deploy_parser.add_argument("--host", default="0.0.0.0", help="Host IP to bind the honeypot to.")
    deploy_parser.add_argument("--port", type=int, required=True, help="Port to listen on.")
    deploy_parser.add_argument("--log_file", default="honeypot.log", help="File to log honeypot interactions.")

    # Stop Honeypot subcommand
    stop_parser = subparsers.add_parser("stop", help="Stop a running honeypot service.")
    stop_parser.add_argument("--name", required=True, help="Name of the honeypot instance to stop.")

    # List Honeypots subcommand
    list_parser = subparsers.add_parser("list", help="List currently deployed honeypots.")

    args = parser.parse_args()

    tool = HoneypotDeploymentTool(log_file=args.log_file if hasattr(args, 'log_file') else "honeypot.log")

    if args.action == "deploy":
        tool.deploy_honeypot(args.name, args.protocol, args.host, args.port)
        # Keep the main thread alive to allow honeypots to run in background threads
        try:
            while any(tool.running_honeypots.values()):
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n[*] Stopping all honeypots...")
            for name in list(tool.running_honeypots.keys()):
                tool.stop_honeypot(name)
    elif args.action == "stop":
        tool.stop_honeypot(args.name)
    elif args.action == "list":
        tool.list_honeypots()
    else:
        parser.print_help()