#!/usr/bin/env python3
"""
Tool Organization Script for PewPewPew Toolkit

This script organizes the existing tools into a proper directory structure
while maintaining backward compatibility.
"""

import os
import shutil
import re
import sys

# Define the mapping of tools to categories
TOOL_CATEGORIES = {
    # Network tools
    'network_scanner.py': 'network',
    'advanced_network_scanner.py': 'network',
    'network_scanner_v2.py': 'network',
    'packet_sniffer.py': 'network',
    'sniffer.py': 'network',
    'banner_grabber.py': 'network',
    'network_recon.py': 'network',
    'port_scanner_new.py': 'network',
    'go_network_sniffer.go': 'network',
    'node_port_scanner.js': 'network',
    'ruby_port_scanner.rb': 'network',
    'perl_syn_forger.pl': 'network',
    'dns_spoofing_tool.py': 'network',
    'ai_network_analyzer.py': 'ai',
    
    # Web security tools
    'web_vulnerability_scanner.py': 'web',
    'ai_web_vulnerability_scanner.py': 'web',
    'cross_site_scripting_tool.py': 'web',
    'xss_exploitation_tool.py': 'web',
    'sql_injection_tool.py': 'web',
    'subdomain_enumerator.py': 'web',
    'vulnerability_scanner.py': 'web',
    'auth_bypass_header_manipulation.py': 'web',
    'paywall_bypass.py': 'web',
    'paywall_bypass_simple.py': 'web',
    'webshell.php': 'web',
    
    # Cryptography tools
    'password_cracker.py': 'crypto',
    'ai_password_cracker.py': 'crypto',
    'password_bruteforcer.py': 'crypto',
    'advanced_wordlist_generator.py': 'crypto',
    'wordlist_generator.py': 'crypto',
    'file_encryption_tool.py': 'crypto',
    'credit_card_validator_generator.py': 'crypto',
    
    # Forensics tools
    'forensic_imaging_tool.py': 'forensics',
    'anti_forensics_tool.py': 'forensics',
    'file_integrity_monitor.py': 'forensics',
    'exif_stripper.py': 'forensics',
    'ai_malware_analyzer.py': 'ai',
    
    # Exploitation tools
    'ai_exploit_framework.py': 'ai',
    'exploit_development_tool.py': 'exploitation',
    'buffer_overflow_exploit.c': 'exploitation',
    'custom_payload_generation_tool.py': 'exploitation',
    'reverse_shell.py': 'exploitation',
    'covert_backdoor.py': 'exploitation',
    'android_adb_exploit.py': 'exploitation',
    'privilege_escalation_tool.py': 'exploitation',
    'botnet_c2_tool.py': 'exploitation',
    'ddos_tool.py': 'exploitation',
    'wifi_deauther.py': 'exploitation',
    'evil_twin_attack_tool.py': 'exploitation',
    'deploy_chaos.sh': 'exploitation',
    
    # Social engineering tools
    'social_engineering_tool.py': 'social',
    'phishing_attack_tool.py': 'social',
    'phishing_kit.py': 'social',
    'phishing_link_generator.py': 'social',
    'credential_harvester.py': 'social',
    'email_spoofer.py': 'social',
    'fake_payment_page_generator.py': 'social',
    'fake_kyc_generator.py': 'social',
    'malicious_qr_code_generator.py': 'social',
    
    # Utilities
    'universal_downloader.py': 'utils',
    'tor_proxy_client.py': 'utils',
    'data_exfiltrator.py': 'utils',
    
    # Malware (for educational purposes only)
    'malware_tool.py': 'exploitation',
    'ransomware.py': 'exploitation',
    'rootkit.py': 'exploitation',
    'rootkit_tool.py': 'exploitation',
    'keylogger.py': 'exploitation',
    'SimpleKeylogger.java': 'exploitation',
    'persistence_tool.py': 'exploitation',
    'powershell_persistence.ps1': 'exploitation',
    
    # GUI
    'cybersecurity_toolkit_gui.py': 'gui',
}

def create_directory_structure():
    """Create the directory structure if it doesn't exist."""
    directories = [
        'src/network',
        'src/web',
        'src/crypto',
        'src/forensics',
        'src/exploitation',
        'src/social',
        'src/utils',
        'src/ai',
        'src/gui',
        'tests',
        'docs',
        'examples',
        'config',
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        
    print(f"✅ Created directory structure")

def organize_tools():
    """Organize the tools into the appropriate directories."""
    root_dir = os.getcwd()
    
    # Create __init__.py files in each directory
    for category in set(TOOL_CATEGORIES.values()):
        init_file = os.path.join(root_dir, 'src', category, '__init__.py')
        with open(init_file, 'w') as f:
            f.write(f'"""\n{category.capitalize()} module for PewPewPew Toolkit\n"""\n')
    
    # Move files to their respective directories
    for filename, category in TOOL_CATEGORIES.items():
        source_path = os.path.join(root_dir, filename)
        if os.path.exists(source_path):
            dest_path = os.path.join(root_dir, 'src', category, filename)
            
            # Create a symbolic link for backward compatibility
            shutil.copy2(source_path, dest_path)
            print(f"✅ Copied {filename} to src/{category}/")
        else:
            print(f"⚠️ File not found: {filename}")
    
    print("\n✅ Tools organized successfully!")

def create_import_compatibility_layer():
    """Create compatibility layer for imports."""
    root_dir = os.getcwd()
    
    for filename, category in TOOL_CATEGORIES.items():
        if not filename.endswith('.py'):
            continue
            
        source_path = os.path.join(root_dir, filename)
        if os.path.exists(source_path):
            module_name = os.path.splitext(filename)[0]
            
            # Create a compatibility module
            with open(source_path, 'w') as f:
                f.write(f'"""\nCompatibility module for {filename}\n"""\n\n')
                f.write(f'import sys\nimport os\n\n')
                f.write(f'# Add the src directory to the path\n')
                f.write(f'sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))\n\n')
                f.write(f'# Import the actual module\n')
                f.write(f'from {category}.{module_name} import *\n\n')
                f.write(f'# Execute the main function if available\n')
                f.write(f'if __name__ == "__main__" and "main" in globals():\n')
                f.write(f'    main()\n')
            
            print(f"✅ Created compatibility module for {filename}")
    
    print("\n✅ Compatibility layer created successfully!")

def main():
    """Main function."""
    print("🔧 PewPewPew Toolkit Organization Tool 🔧\n")
    
    # Create directory structure
    create_directory_structure()
    
    # Organize tools
    organize_tools()
    
    # Create compatibility layer
    create_import_compatibility_layer()
    
    print("\n🎉 Organization complete! The toolkit is now properly structured.")
    print("You can now use the tools from their new locations while maintaining backward compatibility.")

if __name__ == "__main__":
    main()