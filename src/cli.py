#!/usr/bin/env python3
"""
PewPewPew Toolkit - Unified Command Line Interface

This module provides a unified command-line interface for all the tools in the PewPewPew toolkit.
"""

import os
import sys
import argparse
import importlib
import logging
import yaml
import json
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.syntax import Syntax
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.logging import RichHandler
from rich.traceback import install as install_rich_traceback

# Install rich traceback handler
install_rich_traceback()

# Initialize rich console
console = Console()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    datefmt="[%X]",
    handlers=[RichHandler(rich_tracebacks=True)]
)

logger = logging.getLogger("pewpewpew")

# Tool categories and their modules
TOOL_CATEGORIES = {
    "network": [
        "network_scanner",
        "advanced_network_scanner",
        "packet_sniffer",
        "banner_grabber",
        "network_recon",
        "port_scanner_new",
        "dns_spoofing_tool",
    ],
    "web": [
        "web_vulnerability_scanner",
        "cross_site_scripting_tool",
        "xss_exploitation_tool",
        "sql_injection_tool",
        "subdomain_enumerator",
        "vulnerability_scanner",
        "auth_bypass_header_manipulation",
        "paywall_bypass",
    ],
    "crypto": [
        "password_cracker",
        "password_bruteforcer",
        "advanced_wordlist_generator",
        "wordlist_generator",
        "file_encryption_tool",
        "credit_card_validator_generator",
    ],
    "forensics": [
        "forensic_imaging_tool",
        "anti_forensics_tool",
        "file_integrity_monitor",
        "exif_stripper",
    ],
    "exploitation": [
        "exploit_development_tool",
        "custom_payload_generation_tool",
        "reverse_shell",
        "covert_backdoor",
        "android_adb_exploit",
        "privilege_escalation_tool",
        "botnet_c2_tool",
        "ddos_tool",
        "wifi_deauther",
        "evil_twin_attack_tool",
    ],
    "social": [
        "social_engineering_tool",
        "phishing_attack_tool",
        "phishing_kit",
        "phishing_link_generator",
        "credential_harvester",
        "email_spoofer",
        "fake_payment_page_generator",
        "fake_kyc_generator",
        "malicious_qr_code_generator",
    ],
    "ai": [
        "ai_network_analyzer",
        "ai_web_vulnerability_scanner",
        "ai_password_cracker",
        "ai_malware_analyzer",
        "ai_exploit_framework",
    ],
    "utils": [
        "universal_downloader",
        "tor_proxy_client",
        "data_exfiltrator",
    ],
}

def load_config():
    """Load configuration from config file."""
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config", "config.yaml")
    try:
        with open(config_path, "r") as f:
            return yaml.safe_load(f)
    except Exception as e:
        logger.error(f"Error loading configuration: {e}")
        return {}

def print_banner():
    """Print the PewPewPew toolkit banner."""
    banner = r"""
    ____                 ____                 ____                 
   |  _ \ _____      __ |  _ \ _____      __ |  _ \ _____      __ 
   | |_) / _ \ \ /\ / / | |_) / _ \ \ /\ / / | |_) / _ \ \ /\ / / 
   |  __/  __/\ V  V /  |  __/  __/\ V  V /  |  __/  __/\ V  V /  
   |_|   \___| \_/\_/   |_|   \___| \_/\_/   |_|   \___| \_/\_/   
                                                                  
   Advanced Cybersecurity Toolkit v2.0
   """
    console.print(Panel(banner, border_style="blue", expand=False))
    console.print("🔒 [bold blue]For educational and authorized security testing only[/bold blue] 🔒\n")

def list_tools(category=None):
    """List available tools, optionally filtered by category."""
    table = Table(title="Available Tools", show_header=True, header_style="bold magenta")
    table.add_column("Category", style="dim")
    table.add_column("Tool", style="cyan")
    table.add_column("Description", style="green")
    
    for cat, tools in TOOL_CATEGORIES.items():
        if category and cat != category:
            continue
            
        for tool in tools:
            try:
                # Try to import the module to get its description
                module_path = f"{cat}.{tool}"
                try:
                    module = importlib.import_module(module_path)
                    description = module.__doc__.strip().split('\n')[0] if module.__doc__ else "No description available"
                except (ImportError, AttributeError):
                    description = "No description available"
                    
                table.add_row(cat, tool, description)
            except Exception as e:
                table.add_row(cat, tool, f"[red]Error loading tool: {e}[/red]")
    
    console.print(table)

def run_tool(category, tool_name, args):
    """Run a specific tool with the provided arguments."""
    try:
        # Check if the tool exists in the specified category
        if tool_name not in TOOL_CATEGORIES.get(category, []):
            console.print(f"[bold red]Error:[/bold red] Tool '{tool_name}' not found in category '{category}'")
            return
        
        # Import the tool module
        module_path = f"{category}.{tool_name}"
        module = importlib.import_module(module_path)
        
        # Display tool information
        console.print(Panel(f"[bold]Running:[/bold] {tool_name}", subtitle=f"Category: {category}", border_style="green"))
        
        if hasattr(module, "main"):
            # Pass the remaining arguments to the tool
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TimeElapsedColumn(),
                console=console
            ) as progress:
                task = progress.add_task(f"Running {tool_name}...", total=None)
                result = module.main(args)
                progress.update(task, completed=True)
            
            # Display the result
            if result:
                if isinstance(result, dict):
                    console.print(Panel(json.dumps(result, indent=2), title="Result", border_style="green"))
                else:
                    console.print(Panel(str(result), title="Result", border_style="green"))
        else:
            console.print(f"[bold yellow]Warning:[/bold yellow] Tool '{tool_name}' does not have a main function")
    except Exception as e:
        console.print(f"[bold red]Error running tool:[/bold red] {e}")
        logger.exception(f"Error running tool {tool_name}")

def main():
    """Main entry point for the CLI."""
    print_banner()
    
    # Create the main parser
    parser = argparse.ArgumentParser(description="PewPewPew Cybersecurity Toolkit")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # List command
    list_parser = subparsers.add_parser("list", help="List available tools")
    list_parser.add_argument("--category", help="Filter tools by category")
    
    # Run command
    run_parser = subparsers.add_parser("run", help="Run a specific tool")
    run_parser.add_argument("category", help="Tool category")
    run_parser.add_argument("tool", help="Tool name")
    run_parser.add_argument("args", nargs=argparse.REMAINDER, help="Arguments to pass to the tool")
    
    # GUI command
    gui_parser = subparsers.add_parser("gui", help="Launch the graphical user interface")
    
    # Version command
    version_parser = subparsers.add_parser("version", help="Show version information")
    
    # Parse arguments
    args = parser.parse_args()
    
    # Load configuration
    config = load_config()
    
    # Process commands
    if args.command == "list":
        list_tools(args.category)
    elif args.command == "run":
        run_tool(args.category, args.tool, args.args)
    elif args.command == "gui":
        try:
            from gui.cybersecurity_toolkit_gui import CyberSecurityToolkit
            import tkinter as tk
            root = tk.Tk()
            app = CyberSecurityToolkit(root)
            root.mainloop()
        except ImportError:
            console.print("[bold red]Error:[/bold red] GUI module not found or dependencies missing")
    elif args.command == "version":
        console.print("PewPewPew Cybersecurity Toolkit v2.0")
        console.print(f"Python version: {sys.version}")
        console.print(f"Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()