#!/bin/bash

# deploy_chaos.sh - The Master Orchestrator of Digital Mayhem
# WARNING: This script is for educational and research purposes only.
# Unauthorized use of these tools is illegal and unethical.
# The creator is not responsible for any misuse.

echo "\n[+] Initializing Chaos Deployment Sequence..."

# --- 1. Ensure Python and pip are installed ---
echo "\n[*] Checking for Python 3 and pip..."
if ! command -v python3 &> /dev/null
then
    echo "[-] Python 3 not found. Please install Python 3 to proceed."
    echo "    (e.g., sudo apt-get install python3 python3-pip on Linux, or download from python.org)"
    exit 1
fi

if ! command -v pip3 &> /dev/null
then
    echo "[-] pip3 not found. Installing pip3..."
    python3 -m ensurepip --default-pip
    if [ $? -ne 0 ]; then
        echo "[-] Failed to install pip3. Please install it manually."
        exit 1
    fi
fi
echo "[+] Python 3 and pip3 are installed."

# --- 2. Install Python Dependencies for all tools ---
echo "\n[*] Installing Python dependencies..."
pip3 install pynput requests cryptography
if [ $? -ne 0 ]; then
    echo "[-] Failed to install Python dependencies. Check your internet connection or permissions."
    exit 1
fi
echo "[+] All Python dependencies installed."

# --- 3. Setup Instructions for Specific Tools ---
echo "\n[+] Deployment Notes and Setup Instructions:"

echo "\n--- remote_access_trojan.py & reverse_shell.py ---"
echo "  These tools require a listener on your attacking machine."
echo "  For remote_access_trojan.py (port 1337) and reverse_shell.py (port 4444), use netcat or a custom listener:"
echo "  Example (netcat listener): nc -lvnp 1337"
echo "  Remember to update the HOST and PORT variables within the scripts to your attacking machine's IP and chosen port."

echo "\n--- phishing_kit.py ---"
echo "  This script serves a fake login page and logs credentials."
echo "  Before running, ensure PHISHING_SITE_DIR and REDIRECT_URL are configured."
echo "  Run: python3 phishing_kit.py"
echo "  Captured credentials will be saved to stolen_credentials.txt."

echo "\n--- keylogger.py ---"
echo "  Captures keystrokes. Requires root/admin privileges on some systems."
echo "  Run: python3 keylogger.py"
echo "  Captured keystrokes will be saved to keystrokes.log."

echo "\n--- ransomware.py ---"
echo "  Encrypts files. EXTREMELY DANGEROUS. USE WITH CAUTION AND ONLY ON ISOLATED SYSTEMS."
echo "  Run: python3 ransomware.py"
echo "  A key.key file will be generated, and a RANSOM_NOTE.txt will be created."

echo "\n--- ddos_tool.py ---"
echo "  Launches a Denial of Service attack. Configure TARGET_IP and TARGET_PORT."
echo "  Run: python3 ddos_tool.py"

echo "\n--- port_scanner_new.py ---"
echo "  Scans for open ports. Configure target IP and port range."
echo "  Run: python3 port_scanner_new.py"

echo "\n--- credential_harvester.py ---"
echo "  Simulates harvesting credentials and sending them to a webhook."
echo "  Update WEBHOOK_URL in the script before running."
echo "  Run: python3 credential_harvester.py"

echo "\n--- android_adb_exploit.py ---"
echo "  Requires ADB to be installed and configured on your system."
echo "  Use 'adb devices' to list connected devices."
echo "  Run: python3 android_adb_exploit.py"

echo "\n--- auth_bypass_header_manipulation.py ---"
echo "  Attempts authentication bypass via header manipulation."
echo "  Update target_url and expected_admin_response in the script."
echo "  Run: python3 auth_bypass_header_manipulation.py"

echo "\n--- password_bruteforcer.py ---"
echo "  Brute-forces MD5 hashes. Configure target_hash, charset, and max_length."
echo "  Run: python3 password_bruteforcer.py"

echo "\n--- sql_injection_tool.py ---"
echo "  Basic SQL Injection demonstration. Update target_url, payload, and expected_string."
echo "  Run: python3 sql_injection_tool.py"

echo "\n--- email_spoofer.py ---"
echo "  Sends spoofed emails. Configure SMTP server details and credentials."
echo "  Run: python3 email_spoofer.py"

echo "\n--- universal_downloader.py ---"
echo "  Downloads files from URLs. Configure URL and destination."
echo "  Run: python3 universal_downloader.py"

echo "\n--- credit_card_validator_generator.py ---"
echo "  Generates and validates fake credit card numbers (Luhn algorithm).
  Run: python3 credit_card_validator_generator.py"

echo "\n--- web_vulnerability_scanner.py ---"
echo "  Performs basic web vulnerability scans (SQLi, XSS).
  Update the target URL in the script.
  Run: python3 web_vulnerability_scanner.py"

echo "\n[+] Chaos Deployment Sequence Complete. Proceed with extreme caution."