# Network Tools

The PewPewPew Toolkit provides a comprehensive set of network tools for reconnaissance, scanning, analysis, and exploitation. These tools are designed to help security professionals identify and assess network vulnerabilities.

## 🔍 Available Tools

### Network Scanner

**File:** `src/network/network_scanner.py`

**Description:** A versatile network scanner for identifying hosts and open ports on a network.

**Features:**
- Host discovery using ICMP, ARP, and TCP methods
- Port scanning with customizable port ranges
- Service version detection
- OS fingerprinting
- Output in multiple formats (JSON, CSV, TXT)

**Usage:**
```bash
# Basic usage
python src/cli.py run network network_scanner --target 192.168.1.0/24

# Specify port range
python src/cli.py run network network_scanner --target 192.168.1.0/24 --ports 1-1024

# Specify scan type
python src/cli.py run network network_scanner --target 192.168.1.0/24 --scan-type tcp

# Save output to file
python src/cli.py run network network_scanner --target 192.168.1.0/24 --output scan_results.json
```

**Parameters:**
- `--target`: Target IP address or network range (e.g., 192.168.1.1, 192.168.1.0/24)
- `--ports`: Ports to scan (e.g., 80, 1-1024, 22,80,443)
- `--scan-type`: Scan type (tcp, udp, icmp, arp)
- `--timeout`: Timeout in seconds for each connection attempt
- `--threads`: Number of threads to use for scanning
- `--output`: Output file path
- `--format`: Output format (json, csv, txt)

**Example Output:**
```json
{
  "scan_info": {
    "target": "192.168.1.0/24",
    "start_time": "2023-09-13T14:30:45",
    "end_time": "2023-09-13T14:31:15",
    "scan_type": "tcp",
    "ports": "1-1024"
  },
  "hosts": [
    {
      "ip": "192.168.1.1",
      "hostname": "router.local",
      "status": "up",
      "os": "Linux",
      "ports": [
        {
          "port": 22,
          "protocol": "tcp",
          "state": "open",
          "service": "SSH",
          "version": "OpenSSH 8.2p1"
        },
        {
          "port": 80,
          "protocol": "tcp",
          "state": "open",
          "service": "HTTP",
          "version": "nginx 1.18.0"
        }
      ]
    },
    {
      "ip": "192.168.1.5",
      "hostname": "desktop.local",
      "status": "up",
      "os": "Windows",
      "ports": [
        {
          "port": 445,
          "protocol": "tcp",
          "state": "open",
          "service": "SMB",
          "version": "Windows 10 SMB"
        }
      ]
    }
  ]
}
```

### Advanced Network Scanner

**File:** `src/network/advanced_network_scanner.py`

**Description:** An advanced network scanner with additional features for comprehensive network reconnaissance.

**Features:**
- All features of the basic network scanner
- Stealth scanning options
- Evasion techniques
- Advanced OS fingerprinting
- Service vulnerability detection
- Network topology mapping
- Automated reporting

**Usage:**
```bash
# Basic usage
python src/cli.py run network advanced_network_scanner --target 192.168.1.0/24

# Enable stealth mode
python src/cli.py run network advanced_network_scanner --target 192.168.1.0/24 --stealth

# Enable evasion techniques
python src/cli.py run network advanced_network_scanner --target 192.168.1.0/24 --evasion

# Generate a report
python src/cli.py run network advanced_network_scanner --target 192.168.1.0/24 --report report.pdf
```

**Parameters:**
- All parameters from the basic network scanner
- `--stealth`: Enable stealth scanning
- `--evasion`: Enable evasion techniques
- `--vuln-scan`: Enable vulnerability scanning
- `--topology`: Generate network topology map
- `--report`: Generate a report in the specified format (pdf, html, docx)

### Packet Sniffer

**File:** `src/network/packet_sniffer.py`

**Description:** A tool for capturing and analyzing network packets.

**Features:**
- Capture packets on specified interfaces
- Filter packets by protocol, port, or IP
- Decode packet contents
- Extract credentials and sensitive information
- Save packet captures to PCAP files
- Real-time traffic analysis

**Usage:**
```bash
# Basic usage
python src/cli.py run network packet_sniffer --interface eth0

# Filter by protocol
python src/cli.py run network packet_sniffer --interface eth0 --filter "tcp"

# Filter by port
python src/cli.py run network packet_sniffer --interface eth0 --filter "port 80"

# Save to PCAP file
python src/cli.py run network packet_sniffer --interface eth0 --output capture.pcap
```

**Parameters:**
- `--interface`: Network interface to capture packets on
- `--filter`: BPF filter string
- `--count`: Number of packets to capture (0 for unlimited)
- `--timeout`: Capture timeout in seconds
- `--output`: Output PCAP file
- `--extract`: Extract credentials and sensitive information
- `--decode`: Decode packet contents

### Banner Grabber

**File:** `src/network/banner_grabber.py`

**Description:** A tool for grabbing service banners from network hosts.

**Features:**
- Connect to services and retrieve banners
- Identify service versions
- Detect vulnerabilities based on version information
- Support for multiple protocols (HTTP, FTP, SSH, SMTP, etc.)
- Custom timeout and retry options

**Usage:**
```bash
# Basic usage
python src/cli.py run network banner_grabber --target 192.168.1.1 --port 22,80,443

# Specify protocol
python src/cli.py run network banner_grabber --target 192.168.1.1 --port 80 --protocol http

# Save output to file
python src/cli.py run network banner_grabber --target 192.168.1.1 --port 22,80,443 --output banners.json
```

**Parameters:**
- `--target`: Target IP address or hostname
- `--port`: Ports to grab banners from
- `--protocol`: Protocol to use (auto, http, ftp, ssh, smtp, etc.)
- `--timeout`: Connection timeout in seconds
- `--retries`: Number of connection retries
- `--output`: Output file path
- `--format`: Output format (json, csv, txt)

### DNS Spoofing Tool

**File:** `src/network/dns_spoofing_tool.py`

**Description:** A tool for performing DNS spoofing attacks.

**Features:**
- Intercept DNS queries
- Respond with fake DNS responses
- Redirect traffic to specified IP addresses
- Support for wildcard domains
- Customizable TTL values

**Usage:**
```bash
# Basic usage
python src/cli.py run network dns_spoofing_tool --interface eth0 --target-domain example.com --redirect-ip 192.168.1.100

# Specify multiple domains
python src/cli.py run network dns_spoofing_tool --interface eth0 --target-domain example.com,google.com --redirect-ip 192.168.1.100

# Use a configuration file
python src/cli.py run network dns_spoofing_tool --interface eth0 --config dns_spoof_config.json
```

**Parameters:**
- `--interface`: Network interface to listen on
- `--target-domain`: Domain(s) to spoof
- `--redirect-ip`: IP address to redirect traffic to
- `--ttl`: TTL value for DNS responses
- `--config`: Configuration file path

## 🔧 Common Tasks

### Network Reconnaissance

1. **Scan a network for hosts:**
   ```bash
   python src/cli.py run network network_scanner --target 192.168.1.0/24 --scan-type arp
   ```

2. **Scan a host for open ports:**
   ```bash
   python src/cli.py run network network_scanner --target 192.168.1.1 --ports 1-65535
   ```

3. **Identify services running on a host:**
   ```bash
   python src/cli.py run network banner_grabber --target 192.168.1.1 --port 22,80,443,3306,5432
   ```

### Traffic Analysis

1. **Capture HTTP traffic:**
   ```bash
   python src/cli.py run network packet_sniffer --interface eth0 --filter "tcp port 80" --output http_traffic.pcap
   ```

2. **Extract credentials from network traffic:**
   ```bash
   python src/cli.py run network packet_sniffer --interface eth0 --extract --output credentials.txt
   ```

### Network Mapping

1. **Generate a network topology map:**
   ```bash
   python src/cli.py run network advanced_network_scanner --target 192.168.1.0/24 --topology --output network_map.png
   ```

2. **Identify vulnerable services:**
   ```bash
   python src/cli.py run network advanced_network_scanner --target 192.168.1.0/24 --vuln-scan --output vulnerabilities.json
   ```

## 📚 Advanced Usage

### Custom Scanning Profiles

You can create custom scanning profiles by creating a JSON configuration file:

```json
{
  "scan_name": "Comprehensive Network Scan",
  "targets": ["192.168.1.0/24", "10.0.0.0/24"],
  "ports": "1-1024,3306,3389,5432,8080-8090",
  "scan_type": "tcp",
  "timeout": 5,
  "threads": 50,
  "stealth": true,
  "evasion_techniques": ["fragment", "decoy", "timing"],
  "vuln_scan": true,
  "output": "comprehensive_scan_results.json"
}
```

Then run the scan using the configuration file:

```bash
python src/cli.py run network advanced_network_scanner --config scan_profile.json
```

### Scheduled Scans

You can schedule regular scans using cron jobs or the built-in scheduler:

```bash
# Schedule a daily scan at 2:00 AM
python src/cli.py schedule --tool network/network_scanner --target 192.168.1.0/24 --time "0 2 * * *" --output "daily_scan_$(date +%Y%m%d).json"
```

### Integration with Other Tools

The network tools can be integrated with other tools in the toolkit:

```bash
# Scan a network and then perform vulnerability scanning on discovered hosts
python src/cli.py run network network_scanner --target 192.168.1.0/24 --output hosts.json
python src/cli.py run web web_vulnerability_scanner --input hosts.json --output vulnerabilities.json
```

## 🔒 Security Considerations

- Always obtain proper authorization before scanning networks or systems
- Be aware that active scanning may trigger intrusion detection systems
- Use stealth options when appropriate to minimize detection
- Consider the impact of scanning on network performance
- Respect rate limits and timeouts to avoid denial of service

## 📝 References

- [Nmap Documentation](https://nmap.org/docs.html)
- [Wireshark User's Guide](https://www.wireshark.org/docs/)
- [TCP/IP Illustrated](https://en.wikipedia.org/wiki/TCP/IP_Illustrated)
- [Network Security Assessment](https://www.oreilly.com/library/view/network-security-assessment/9781491911044/)