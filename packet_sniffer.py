import socket
import struct
import binascii
import argparse
import sys
import platform
import threading
import time
import json
import logging
from collections import defaultdict

logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')

class PacketSniffer:
    def __init__(self, interface=None, filter_protocol=None, verbose=False, src_ip_filter=None, dest_ip_filter=None, src_port_filter=None, dest_port_filter=None):
        self.interface = interface
        self.filter_protocol = filter_protocol
        self.verbose = verbose
        self.packet_count = 0
        self.protocol_stats = defaultdict(int)
        self.running = False
        self.src_ip_filter = src_ip_filter
        self.dest_ip_filter = dest_ip_filter
        self.src_port_filter = src_port_filter
        self.dest_port_filter = dest_port_filter
        
    def get_available_interfaces(self):
        """Get list of available network interfaces."""
        interfaces = []
        try:
            if platform.system() == "Windows":
                import subprocess
                result = subprocess.run(['ipconfig'], capture_output=True, text=True)
                # Parse Windows interface names from ipconfig output
                lines = result.stdout.split('\n')
                for line in lines:
                    if 'adapter' in line.lower() and ':' in line:
                        interface_name = line.split(':')[0].strip()
                        interfaces.append(interface_name)
            else:
                # Linux/macOS
                import netifaces
                interfaces = netifaces.interfaces()
        except ImportError:
            logging.warning("[!] netifaces not available. Install with: pip install netifaces")
        except Exception as e:
            logging.error(f"[!] Error getting interfaces: {e}")
        
        return interfaces
    
    def format_mac_address(self, mac_bytes):
        """Format MAC address from bytes to readable format."""
        mac_str = binascii.hexlify(mac_bytes).decode('utf-8')
        return ':'.join([mac_str[i:i+2] for i in range(0, 12, 2)])
    
    def parse_ethernet_header(self, packet):
        """Parse Ethernet header from packet."""
        if len(packet) < 14:
            logging.warning("Packet too short for Ethernet header.")
            return None
        eth_header = packet[0:14]
        eth_hdr = struct.unpack("!6s6sH", eth_header)
        dest_mac = self.format_mac_address(eth_hdr[0])
        src_mac = self.format_mac_address(eth_hdr[1])
        proto = socket.ntohs(eth_hdr[2])
        
        return {
            'dest_mac': dest_mac,
            'src_mac': src_mac,
            'protocol': proto
        }
    
    def parse_ip_header(self, packet, offset=14):
        """Parse IP header from packet."""
        if len(packet) < offset + 20:
            logging.warning("Packet too short for IP header.")
            return None
        ip_header = packet[offset:offset+20]
        ip_hdr = struct.unpack("!BBHHHBBH4s4s", ip_header)
        
        version_ihl = ip_hdr[0]
        version = version_ihl >> 4
        ihl = version_ihl & 0xF
        iph_length = ihl * 4
        
        ttl = ip_hdr[5]
        protocol = ip_hdr[6]
        s_addr = socket.inet_ntoa(ip_hdr[8])
        d_addr = socket.inet_ntoa(ip_hdr[9])
        
        return {
            'version': version,
            'header_length': ihl,
            'ttl': ttl,
            'protocol': protocol,
            'src_ip': s_addr,
            'dest_ip': d_addr,
            'header_size': iph_length
        }
    
    def parse_arp_header(self, packet, offset=14):
        """Parse ARP header from packet."""
        if len(packet) < offset + 28:
            logging.warning("Packet too short for ARP header.")
            return None
        arp_header = packet[offset:offset+28]
        # H: Hardware Type, H: Protocol Type, B: Hardware Address Length, B: Protocol Address Length
        # H: Operation, 6s: Sender MAC, 4s: Sender IP, 6s: Target MAC, 4s: Target IP
        arp_hdr = struct.unpack("!HHBBH6s4s6s4s", arp_header)

        htype = arp_hdr[0]
        ptype = arp_hdr[1]
        hlen = arp_hdr[2]
        plen = arp_hdr[3]
        oper = arp_hdr[4]
        sender_mac = self.format_mac_address(arp_hdr[5])
        sender_ip = socket.inet_ntoa(arp_hdr[6])
        target_mac = self.format_mac_address(arp_hdr[7])
        target_ip = socket.inet_ntoa(arp_hdr[8])

        return {
            'htype': htype,
            'ptype': ptype,
            'hlen': hlen,
            'plen': plen,
            'operation': oper,
            'sender_mac': sender_mac,
            'sender_ip': sender_ip,
            'target_mac': target_mac,
            'target_ip': target_ip
        }

    def parse_dns_header(self, packet, offset):
        """Parse DNS header from packet (UDP payload)."""
        if len(packet) < offset + 12:
            logging.warning("Packet too short for DNS header.")
            return None
        dns_header = packet[offset:offset+12]
        # H: ID, H: Flags, H: Questions, H: Answer RRs, H: Authority RRs, H: Additional RRs
        dns_hdr = struct.unpack("!HHHHHH", dns_header)

        dns_id = dns_hdr[0]
        flags = dns_hdr[1]
        q_count = dns_hdr[2]
        ans_count = dns_hdr[3]
        auth_count = dns_hdr[4]
        add_count = dns_hdr[5]

        # Simple parsing for questions (first question only)
        questions = []
        current_offset = offset + 12
        for _ in range(q_count):
            qname = []
            while True:
                length = packet[current_offset]
                current_offset += 1
                if length == 0:
                    break
                qname.append(packet[current_offset:current_offset+length].decode('utf-8', errors='ignore'))
                current_offset += length
            qtype, qclass = struct.unpack("!HH", packet[current_offset:current_offset+4])
            current_offset += 4
            questions.append({'name': '.'.join(qname), 'type': qtype, 'class': qclass})

        return {
            'id': dns_id,
            'flags': flags,
            'questions': q_count,
            'answers': ans_count,
            'authority': auth_count,
            'additional': add_count,
            'parsed_questions': questions
        }

    def parse_tcp_header(self, packet, offset):
        """Parse TCP header from packet."""
        if len(packet) < offset + 20:
            logging.warning("Packet too short for TCP header.")
            return None
        tcp_header = packet[offset:offset+20]
        tcp_hdr = struct.unpack("!HHLLBBHHH", tcp_header)
        
        src_port = tcp_hdr[0]
        dest_port = tcp_hdr[1]
        sequence = tcp_hdr[2]
        acknowledgement = tcp_hdr[3]
        doff_reserved = tcp_hdr[4]
        tcph_length = (doff_reserved >> 4) * 4
        
        flags = tcp_hdr[5]
        window = tcp_hdr[6]
        checksum = tcp_hdr[7]
        urgent = tcp_hdr[8]
        
        return {
            'src_port': src_port,
            'dest_port': dest_port,
            'sequence': sequence,
            'acknowledgement': acknowledgement,
            'header_length': tcph_length,
            'flags': flags,
            'window': window,
            'checksum': checksum,
            'urgent': urgent
        }
    
    def parse_udp_header(self, packet, offset):
        """Parse UDP header from packet."""
        if len(packet) < offset + 8:
            logging.warning("Packet too short for UDP header.")
            return {}
        udp_header = packet[offset:offset+8]
        udp_hdr = struct.unpack("!HHHH", udp_header)
        
        src_port = udp_hdr[0]
        dest_port = udp_hdr[1]
        length = udp_hdr[2]
        checksum = udp_hdr[3]
        
        return {
            'src_port': src_port,
            'dest_port': dest_port,
            'length': length,
            'checksum': checksum
        }
    
    def parse_icmp_header(self, packet, offset):
        """Parse ICMP header from packet."""
        if len(packet) < offset + 4:
            logging.warning("Packet too short for ICMP header.")
            return {}
        icmp_header = packet[offset:offset+4]
        icmp_hdr = struct.unpack("!BBH", icmp_header)
        
        icmp_type = icmp_hdr[0]
        code = icmp_hdr[1]
        checksum = icmp_hdr[2]
        
        return {
            'type': icmp_type,
            'code': code,
            'checksum': checksum
        }
    
    def get_protocol_name(self, protocol_num):
        """Get protocol name from number."""
        protocols = {
            1: "ICMP", 6: "TCP", 17: "UDP", 41: "IPv6", 47: "GRE", 50: "ESP", 51: "AH",
            2054: "ARP" # Ethernet type for ARP
        }
        return protocols.get(protocol_num, f"Protocol-{protocol_num}")
    
    def get_service_name(self, port, protocol):
        """Get service name from port number."""
        services = {
            20: "FTP-DATA", 21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
            53: "DNS", 80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS",
            993: "IMAPS", 995: "POP3S", 3389: "RDP"
        }
        return services.get(port, f"Port-{port}")
    
    def should_filter_packet(self, eth_info, ip_info=None, transport_info=None):
        """Check if packet should be filtered out based on various criteria."""
        # Protocol filter
        if self.filter_protocol is not None:
            if ip_info:
                protocol_name = self.get_protocol_name(ip_info['protocol']).lower()
                if protocol_name != self.filter_protocol.lower():
                    return True
            elif eth_info['protocol'] == 0x0806: # ARP
                if self.filter_protocol.lower() != "arp":
                    return True
            else:
                # If no IP info and not ARP, and a protocol filter is set, filter it out
                return True

        # IP and Port filters
        if ip_info:
            if self.src_ip_filter and ip_info['src_ip'] != self.src_ip_filter:
                return True
            if self.dest_ip_filter and ip_info['dest_ip'] != self.dest_ip_filter:
                return True

            if transport_info:
                if self.src_port_filter and transport_info.get('src_port') != self.src_port_filter:
                    return True
                if self.dest_port_filter and transport_info.get('dest_port') != self.dest_port_filter:
                    return True

        return False
    
    def print_packet_info(self, eth_info, ip_info=None, transport_info=None, arp_info=None, dns_info=None):
        """Print formatted packet information."""
        self.packet_count += 1
        
        if not self.verbose:
            # Simple one-line output
            if ip_info:
                protocol_name = self.get_protocol_name(ip_info['protocol'])
                print(f"[{self.packet_count:06d}] {ip_info['src_ip']}:{transport_info.get('src_port', 'N/A')} -> "
                      f"{ip_info['dest_ip']}:{transport_info.get('dest_port', 'N/A')} [{protocol_name}]")
            elif arp_info:
                print(f"[{self.packet_count:06d}] ARP: {arp_info['sender_ip']} ({arp_info['sender_mac']}) -> {arp_info['target_ip']} ({arp_info['target_mac']})")
            else:
                print(f"[{self.packet_count:06d}] {eth_info['src_mac']} -> {eth_info['dest_mac']} [Ethernet]")
        else:
            # Detailed output
            logging.info(f"\n--- Packet #{self.packet_count} ---")
            logging.info(f"Ethernet: {eth_info['src_mac']} -> {eth_info['dest_mac']} (Type: {hex(eth_info['protocol'])})")
            
            if ip_info:
                protocol_name = self.get_protocol_name(ip_info['protocol'])
                logging.info(f"IP: {ip_info['src_ip']} -> {ip_info['dest_ip']} (Protocol: {protocol_name}, TTL: {ip_info['ttl']})")
                
                if transport_info:
                    if 'src_port' in transport_info:
                        service = self.get_service_name(transport_info['src_port'], protocol_name)
                        logging.info(f"Transport: {transport_info['src_port']} -> {transport_info['dest_port']} (Service: {service})")
                    if dns_info:
                        logging.info(f"DNS Query: ID={dns_info['id']}, Qs={dns_info['questions']}, Ans={dns_info['answers']}")
                        for q in dns_info['parsed_questions']:
                            logging.info(f"  Question: {q['name']} (Type: {q['type']}, Class: {q['class']})")
            elif arp_info:
                logging.info(f"ARP: Operation={arp_info['operation']}")
                logging.info(f"  Sender: {arp_info['sender_ip']} ({arp_info['sender_mac']})")
                logging.info(f"  Target: {arp_info['target_ip']} ({arp_info['target_mac']})")
            else:
                logging.info(f"Raw Packet Data: {binascii.hexlify(packet).decode('utf-8')}")
    
    def sniff_packets(self):
        """Main packet sniffing function."""
        try:
            # Platform-specific socket creation
            if platform.system() == "Windows":
                # Windows requires WinPcap/Npcap
                try:
                    s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_IP)
                    s.bind((self.interface or "0.0.0.0", 0))
                    s.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)
                    s.ioctl(socket.SIO_RCVALL, socket.RCVALL_ON)
                except Exception as e:
                    logging.error(f"[!] Windows raw socket error: {e}")
                    logging.error("[!] Make sure you have Npcap/WinPcap installed and run as administrator")
                    return
            else:
                # Linux/macOS
                s = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.ntohs(0x0003))
                if self.interface:
                    s.bind((self.interface, 0))
            # Set a small timeout to keep the loop responsive
            try:
                s.settimeout(1.0)
            except Exception:
                pass
        
        except socket.error as e:
            logging.error(f"[!] Error creating socket: {e}")
            if platform.system() != "Windows":
                logging.error("[!] Try running with sudo/administrator privileges")
            return
        
        logging.info(f"[*] Starting packet sniffing...")
        logging.info(f"[*] Interface: {self.interface or 'All'}")
        logging.info(f"[*] Filter: {self.filter_protocol or 'None'}")
        logging.info(f"[*] Verbose: {self.verbose}")
        logging.info("[*] Press Ctrl+C to stop\n")
        
        self.running = True
        
        try:
            while self.running:
                try:
                    packet, addr = s.recvfrom(65565)
                    
                    # Parse Ethernet header
                    eth_info = self.parse_ethernet_header(packet)
                    if not eth_info:
                        continue

                    ip_info = None
                    transport_info = None
                    arp_info = None
                    dns_info = None

                    # Check Ethernet protocol type
                    if eth_info['protocol'] == 0x0800:  # IPv4
                        ip_info = self.parse_ip_header(packet)
                        if not ip_info:
                            continue
                        
                        # Apply protocol filter
                        if self.should_filter_packet(eth_info, ip_info, transport_info):
                            continue
                        
                        self.protocol_stats[ip_info['protocol']] += 1
                        
                        transport_offset = 14 + ip_info['header_size']
                        
                        # Parse transport layer
                        if ip_info['protocol'] == 6:  # TCP
                            transport_info = self.parse_tcp_header(packet, transport_offset)
                        elif ip_info['protocol'] == 17:  # UDP
                            transport_info = self.parse_udp_header(packet, transport_offset)
                            if transport_info and (transport_info['dest_port'] == 53 or transport_info['src_port'] == 53): # DNS
                                dns_info = self.parse_dns_header(packet, transport_offset + transport_info['header_length'] if 'header_length' in transport_info else transport_offset + 8)
                        elif ip_info['protocol'] == 1:  # ICMP
                            transport_info = self.parse_icmp_header(packet, transport_offset)
                        
                        self.print_packet_info(eth_info, ip_info, transport_info, dns_info=dns_info)
                    elif eth_info['protocol'] == 0x0806: # ARP
                        arp_info = self.parse_arp_header(packet)
                        if not arp_info:
                            continue
                        # Apply protocol filter for ARP
                        if self.should_filter_packet(eth_info, arp_info=arp_info):
                            continue
                        self.protocol_stats[0x0806] += 1 # Use Ethernet type for ARP stats
                        self.print_packet_info(eth_info, arp_info=arp_info)
                    else:
                        # Apply protocol filter for other Ethernet types
                        if self.should_filter_packet(eth_info):
                            continue
                        self.print_packet_info(eth_info)
                
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        logging.error(f"[!] Error processing packet: {e}")
                    continue
        
        except KeyboardInterrupt:
            logging.info("\n[*] Stopping packet sniffing...")
        finally:
            self.running = False
            if platform.system() == "Windows":
                try:
                    s.ioctl(socket.SIO_RCVALL, socket.RCVALL_OFF)
                except:
                    pass
            s.close()
            self.print_statistics()
    
    def print_statistics(self):
        """Print sniffing statistics."""
        logging.info(f"\n--- Sniffing Statistics ---")
        logging.info(f"Total packets captured: {self.packet_count}")
        logging.info("Protocol breakdown:")
        for protocol_num, count in sorted(self.protocol_stats.items()):
            protocol_name = self.get_protocol_name(protocol_num)
            logging.info(f"  {protocol_name}: {count}")

    def save_statistics(self, filename):
        """Save sniffing statistics to a JSON file."""
        data = {
            'packets': self.packet_count,
            'protocols': {
                self.get_protocol_name(proto): count for proto, count in self.protocol_stats.items()
            },
            'timestamp': time.time(),
            'interface': self.interface,
            'filter': self.filter_protocol,
            'verbose': self.verbose
        }
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        logging.info(f"[*] Statistics saved to {filename}")

def main():
    parser = argparse.ArgumentParser(description="Enhanced Packet Sniffer")
    parser.add_argument("-i", "--interface", help="Network interface to sniff on")
    parser.add_argument("-f", "--filter", help="Filter by protocol (tcp, udp, icmp, arp, dns)")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    parser.add_argument("--list-interfaces", action="store_true", help="List available interfaces")
    parser.add_argument("--stats-json", help="Write statistics to this JSON file on exit")
    parser.add_argument("--src-ip", help="Filter by source IP address")
    parser.add_argument("--dest-ip", help="Filter by destination IP address")
    parser.add_argument("--src-port", type=int, help="Filter by source port")
    parser.add_argument("--dest-port", type=int, help="Filter by destination port")
    
    args = parser.parse_args()
    
    sniffer = PacketSniffer(args.interface, args.filter, args.verbose, args.src_ip, args.dest_ip, args.src_port, args.dest_port)
    
    if args.list_interfaces:
        interfaces = sniffer.get_available_interfaces()
        logging.info("Available interfaces:")
        for i, interface in enumerate(interfaces, 1):
            logging.info(f"  {i}. {interface}")
        return
    
    sniffer.sniff_packets()
    if args.stats_json:
        try:
            sniffer.save_statistics(args.stats_json)
        except Exception as e:
            logging.error(f"[!] Failed to save statistics: {e}")

if __name__ == "__main__":
    main()