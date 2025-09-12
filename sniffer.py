import socket
import struct
import binascii
import argparse
import sys
import platform
import logging

logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')

class PacketSniffer:
    def __init__(self, interface=None, protocol=None, src_ip=None, dest_ip=None, src_port=None, dest_port=None):
        self.interface = interface
        self.protocol = protocol
        self.src_ip = src_ip
        self.dest_ip = dest_ip
        self.src_port = src_port
        self.dest_port = dest_port
        self.sock = None

    def _create_socket(self):
        try:
            if platform.system() == "Windows":
                # On Windows, we need to use SIO_RCVALL to capture all packets
                # This requires administrative privileges
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_IP)
                self.sock.bind(("0.0.0.0", 0)) # Bind to all interfaces
                self.sock.ioctl(socket.SIO_RCVALL, socket.RCVALL_ON)
            else:
                # On Linux/macOS, we can use AF_PACKET for true promiscuous mode
                self.sock = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.ntohs(0x0003)) # ETH_P_ALL
                if self.interface:
                    # Try to set promiscuous mode if an interface is specified
                    try:
                        # This part is conceptual as setting promiscuous mode directly via Python socket is complex
                        # and often requires external tools or specific C bindings.
                        # For a real implementation, consider using libraries like scapy or raw C sockets.
                        logging.warning("Setting promiscuous mode for Linux/macOS is conceptual and may require root privileges or external tools.")
                    except Exception as e:
                        logging.warning(f"Could not set promiscuous mode on interface {self.interface}: {e}")

            logging.info("Socket created successfully.")
        except socket.error as e:
            logging.error(f"Socket creation failed: {e}. Run as administrator/root.")
            sys.exit(1)

    def _parse_ethernet_header(self, raw_data):
        dest_mac, src_mac, proto = struct.unpack('!6s6sH', raw_data[:14])
        return {
            "Destination MAC": binascii.hexlify(dest_mac).decode('utf-8'),
            "Source MAC": binascii.hexlify(src_mac).decode('utf-8'),
            "Protocol": socket.htons(proto)
        }

    def _parse_ip_header(self, raw_data):
        # IP header is 20 bytes long, but options can extend it
        version_ihl, tos, total_length, identification, fragment_offset, ttl, protocol, header_checksum, src_ip, dest_ip = struct.unpack('!BBHHHBBH4s4s', raw_data[:20])
        version = version_ihl >> 4
        ihl = version_ihl & 0xF
        header_length = ihl * 4

        return {
            "Version": version,
            "Header Length": header_length,
            "TTL": ttl,
            "Protocol": protocol,
            "Source IP": socket.inet_ntoa(src_ip),
            "Destination IP": socket.inet_ntoa(dest_ip)
        }

    def _parse_tcp_header(self, raw_data):
        (src_port, dest_port, sequence, acknowledgement, offset_reserved_flags) = struct.unpack('!HHLLH', raw_data[:14])
        offset = (offset_reserved_flags >> 12) * 4
        flags = offset_reserved_flags & 0x1FF

        return {
            "Source Port": src_port,
            "Destination Port": dest_port,
            "Sequence Number": sequence,
            "Acknowledgement": acknowledgement,
            "Header Length": offset,
            "Flags": flags
        }

    def _parse_udp_header(self, raw_data):
        src_port, dest_port, length, checksum = struct.unpack('!HHHH', raw_data[:8])
        return {
            "Source Port": src_port,
            "Destination Port": dest_port,
            "Length": length,
            "Checksum": checksum
        }

    def start_sniffing(self):
        self._create_socket()
        logging.info("Starting packet sniffing...")

        try:
            while True:
                raw_data, addr = self.sock.recvfrom(65535) # Buffer size
                eth_header = self._parse_ethernet_header(raw_data)

                # Apply protocol filter if specified
                if self.protocol:
                    if self.protocol.lower() == "ethernet":
                        logging.info(f"\n[+] Ethernet Frame: {eth_header}")
                    else:
                        # For IP-level protocols, we need to parse IP header first
                        pass # Handled below
                else:
                    logging.info(f"\n[+] Ethernet Frame: {eth_header}")

                # Check for IP protocol (0x0800)
                if eth_header["Protocol"] == 2048:
                    ip_header = self._parse_ip_header(raw_data[14:])

                    # Apply IP filters
                    if self.src_ip and ip_header["Source IP"] != self.src_ip:
                        continue
                    if self.dest_ip and ip_header["Destination IP"] != self.dest_ip:
                        continue

                    if self.protocol and self.protocol.lower() == "ip":
                        logging.info(f"  [+] IP Packet: {ip_header}")

                    # Check for TCP (6) or UDP (17) protocols
                    if ip_header["Protocol"] == 6: # TCP
                        tcp_header = self._parse_tcp_header(raw_data[14 + ip_header["Header Length"]:])

                        # Apply port filters
                        if self.src_port and tcp_header["Source Port"] != self.src_port:
                            continue
                        if self.dest_port and tcp_header["Destination Port"] != self.dest_port:
                            continue

                        if self.protocol and self.protocol.lower() == "tcp":
                            logging.info(f"  [+] IP Packet: {ip_header}")
                            logging.info(f"    [+] TCP Segment: {tcp_header}")
                        elif not self.protocol:
                            logging.info(f"  [+] IP Packet: {ip_header}")
                            logging.info(f"    [+] TCP Segment: {tcp_header}")

                    elif ip_header["Protocol"] == 17: # UDP
                        udp_header = self._parse_udp_header(raw_data[14 + ip_header["Header Length"]:])

                        # Apply port filters
                        if self.src_port and udp_header["Source Port"] != self.src_port:
                            continue
                        if self.dest_port and udp_header["Destination Port"] != self.dest_port:
                            continue

                        if self.protocol and self.protocol.lower() == "udp":
                            logging.info(f"  [+] IP Packet: {ip_header}")
                            logging.info(f"    [+] UDP Datagram: {udp_header}")
                        elif not self.protocol:
                            logging.info(f"  [+] IP Packet: {ip_header}")
                            logging.info(f"    [+] UDP Datagram: {udp_header}")

                    elif self.protocol and self.protocol.lower() not in ["ip", "ethernet"]:
                        continue # Skip if protocol filter is specific and not IP/TCP/UDP

                elif self.protocol and self.protocol.lower() not in ["ethernet"]:
                    continue # Skip if protocol filter is specific and not Ethernet

        except KeyboardInterrupt:
            logging.info("Sniffing stopped by user.")
        except Exception as e:
            logging.error(f"An error occurred during sniffing: {e}")
        finally:
            if self.sock:
                if platform.system() == "Windows":
                    self.sock.ioctl(socket.SIO_RCVALL, socket.RCVALL_OFF)
                self.sock.close()
                logging.info("Socket closed.")

def main():
    parser = argparse.ArgumentParser(description="Conceptual Packet Sniffer")
    parser.add_argument("-i", "--interface", help="Network interface to sniff on (e.g., eth0, Wi-Fi)")
    parser.add_argument("-p", "--protocol", choices=["tcp", "udp", "ip", "ethernet"], help="Filter by protocol")
    parser.add_argument("--src-ip", help="Filter by source IP address")
    parser.add_argument("--dest-ip", help="Filter by destination IP address")
    parser.add_argument("--src-port", type=int, help="Filter by source port")
    parser.add_argument("--dest-port", type=int, help="Filter by destination port")

    args = parser.parse_args()

    sniffer = PacketSniffer(interface=args.interface, protocol=args.protocol, src_ip=args.src_ip, dest_ip=args.dest_ip, src_port=args.src_port, dest_port=args.dest_port)
    sniffer.start_sniffing()

if __name__ == "__main__":
    print("\n[LEGAL DISCLAIMER]\nThis tool is for educational and ethical testing purposes only. Unauthorized use of this tool against any system or network is illegal and strictly prohibited. The developer is not responsible for any misuse or damage caused by this software.\n")
    main()