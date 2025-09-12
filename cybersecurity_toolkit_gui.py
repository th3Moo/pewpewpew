import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import subprocess
import os
import sys
from datetime import datetime
import json

class CyberSecurityToolkit:
    def __init__(self, root):
        self.root = root
        self.root.title("CyberSecurity Toolkit - Professional Edition")
        self.root.geometry("1200x800")
        self.root.configure(bg='#1e1e1e')
        
        # Configure style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure('TNotebook', background='#2d2d2d', foreground='white')
        self.style.configure('TNotebook.Tab', background='#404040', foreground='white', padding=[20, 10])
        self.style.configure('TFrame', background='#2d2d2d')
        self.style.configure('TLabel', background='#2d2d2d', foreground='white')
        self.style.configure('TButton', background='#0078d4', foreground='white')
        self.style.configure('TEntry', fieldbackground='#404040', foreground='white')
        self.style.configure('TCombobox', fieldbackground='#404040', foreground='white')
        
        self.setup_ui()
        self.setup_logging()
        
    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(main_frame, text="🛡️ CyberSecurity Toolkit", 
                              font=('Arial', 24, 'bold'), 
                              bg='#2d2d2d', fg='#00ff00')
        title_label.pack(pady=(0, 20))
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Create tabs
        self.create_network_tab()
        self.create_web_tab()
        self.create_password_tab()
        self.create_subdomain_tab()
        self.create_wordlist_tab()
        self.create_banner_tab()
        self.create_logs_tab()
        
    def create_network_tab(self):
        # Network Reconnaissance Tab
        network_frame = ttk.Frame(self.notebook)
        self.notebook.add(network_frame, text="🌐 Network Recon")
        
        # Network Scanner Section
        scanner_frame = ttk.LabelFrame(network_frame, text="Network Scanner", padding=10)
        scanner_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(scanner_frame, text="Target Network:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.network_entry = ttk.Entry(scanner_frame, width=30)
        self.network_entry.insert(0, "192.168.1.0/24")
        self.network_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(scanner_frame, text="Scan Type:").grid(row=0, column=2, sticky=tk.W, padx=(20,5), pady=5)
        self.scan_type = ttk.Combobox(scanner_frame, values=["ping", "arp"], width=10)
        self.scan_type.set("ping")
        self.scan_type.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Button(scanner_frame, text="Start Scan", 
                  command=self.run_network_scan).grid(row=0, column=4, padx=10, pady=5)
        
        # Port Scanner Section
        port_frame = ttk.LabelFrame(network_frame, text="Port Scanner", padding=10)
        port_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(port_frame, text="Target IP:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.port_ip_entry = ttk.Entry(port_frame, width=20)
        self.port_ip_entry.insert(0, "127.0.0.1")
        self.port_ip_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(port_frame, text="Ports:").grid(row=0, column=2, sticky=tk.W, padx=(20,5), pady=5)
        self.ports_entry = ttk.Entry(port_frame, width=20)
        self.ports_entry.insert(0, "1-1000")
        self.ports_entry.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Button(port_frame, text="Scan Ports", 
                  command=self.run_port_scan).grid(row=0, column=4, padx=10, pady=5)
        
        # Results area
        self.network_results = scrolledtext.ScrolledText(network_frame, height=15, 
                                                        bg='#1e1e1e', fg='#00ff00',
                                                        font=('Consolas', 10))
        self.network_results.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
    def create_web_tab(self):
        # Web Vulnerability Scanner Tab
        web_frame = ttk.Frame(self.notebook)
        self.notebook.add(web_frame, text="🕷️ Web Scanner")
        
        # Target Section
        target_frame = ttk.LabelFrame(web_frame, text="Target Configuration", padding=10)
        target_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(target_frame, text="Target URL:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.web_url_entry = ttk.Entry(target_frame, width=50)
        self.web_url_entry.insert(0, "http://testphp.vulnweb.com/")
        self.web_url_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(target_frame, text="Threads:").grid(row=0, column=2, sticky=tk.W, padx=(20,5), pady=5)
        self.web_threads = ttk.Entry(target_frame, width=10)
        self.web_threads.insert(0, "5")
        self.web_threads.grid(row=0, column=3, padx=5, pady=5)
        
        # Scan Options
        options_frame = ttk.LabelFrame(web_frame, text="Scan Options", padding=10)
        options_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.xss_var = tk.BooleanVar(value=True)
        self.sql_var = tk.BooleanVar(value=True)
        self.dir_trav_var = tk.BooleanVar(value=True)
        self.cmd_inj_var = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(options_frame, text="XSS", variable=self.xss_var).grid(row=0, column=0, sticky=tk.W, padx=5)
        ttk.Checkbutton(options_frame, text="SQL Injection", variable=self.sql_var).grid(row=0, column=1, sticky=tk.W, padx=5)
        ttk.Checkbutton(options_frame, text="Directory Traversal", variable=self.dir_trav_var).grid(row=0, column=2, sticky=tk.W, padx=5)
        ttk.Checkbutton(options_frame, text="Command Injection", variable=self.cmd_inj_var).grid(row=0, column=3, sticky=tk.W, padx=5)
        
        ttk.Button(options_frame, text="Start Web Scan", 
                  command=self.run_web_scan).grid(row=1, column=0, columnspan=4, pady=10)
        
        # Results area
        self.web_results = scrolledtext.ScrolledText(web_frame, height=15, 
                                                    bg='#1e1e1e', fg='#00ff00',
                                                    font=('Consolas', 10))
        self.web_results.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
    def create_password_tab(self):
        # Password Cracker Tab
        pass_frame = ttk.Frame(self.notebook)
        self.notebook.add(pass_frame, text="🔐 Password Cracker")
        
        # Hash Input Section
        hash_frame = ttk.LabelFrame(pass_frame, text="Hash Input", padding=10)
        hash_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(hash_frame, text="Hash to Crack:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.hash_entry = ttk.Entry(hash_frame, width=50)
        self.hash_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(hash_frame, text="Wordlist:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.wordlist_entry = ttk.Entry(hash_frame, width=40)
        self.wordlist_entry.grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(hash_frame, text="Browse", 
                  command=self.browse_wordlist).grid(row=1, column=2, padx=5, pady=5)
        
        ttk.Label(hash_frame, text="Threads:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.pass_threads = ttk.Entry(hash_frame, width=10)
        self.pass_threads.insert(0, "4")
        self.pass_threads.grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Button(hash_frame, text="Start Cracking", 
                  command=self.run_password_crack).grid(row=3, column=0, columnspan=3, pady=10)
        
        # Results area
        self.pass_results = scrolledtext.ScrolledText(pass_frame, height=15, 
                                                     bg='#1e1e1e', fg='#00ff00',
                                                     font=('Consolas', 10))
        self.pass_results.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
    def create_subdomain_tab(self):
        # Subdomain Enumerator Tab
        sub_frame = ttk.Frame(self.notebook)
        self.notebook.add(sub_frame, text="🔍 Subdomain Enum")
        
        # Target Section
        sub_target_frame = ttk.LabelFrame(sub_frame, text="Target Configuration", padding=10)
        sub_target_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(sub_target_frame, text="Domain:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.domain_entry = ttk.Entry(sub_target_frame, width=30)
        self.domain_entry.insert(0, "example.com")
        self.domain_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(sub_target_frame, text="Wordlist:").grid(row=0, column=2, sticky=tk.W, padx=(20,5), pady=5)
        self.sub_wordlist_entry = ttk.Entry(sub_target_frame, width=30)
        self.sub_wordlist_entry.insert(0, "subdomains.txt")
        self.sub_wordlist_entry.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(sub_target_frame, text="Threads:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.sub_threads = ttk.Entry(sub_target_frame, width=10)
        self.sub_threads.insert(0, "50")
        self.sub_threads.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(sub_target_frame, text="Scan Type:").grid(row=1, column=2, sticky=tk.W, padx=(20,5), pady=5)
        self.sub_scan_type = ttk.Combobox(sub_target_frame, values=["http", "dns"], width=10)
        self.sub_scan_type.set("http")
        self.sub_scan_type.grid(row=1, column=3, padx=5, pady=5)
        
        ttk.Button(sub_target_frame, text="Start Enumeration", 
                  command=self.run_subdomain_enum).grid(row=2, column=0, columnspan=4, pady=10)
        
        # Results area
        self.sub_results = scrolledtext.ScrolledText(sub_frame, height=15, 
                                                    bg='#1e1e1e', fg='#00ff00',
                                                    font=('Consolas', 10))
        self.sub_results.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
    def create_wordlist_tab(self):
        # Wordlist Generator Tab
        word_frame = ttk.Frame(self.notebook)
        self.notebook.add(word_frame, text="📝 Wordlist Gen")
        
        # Generation Options
        gen_frame = ttk.LabelFrame(word_frame, text="Generation Options", padding=10)
        gen_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(gen_frame, text="Action:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.wordlist_action = ttk.Combobox(gen_frame, 
                                          values=["patterns", "comprehensive", "permutations", "combinations"], 
                                          width=15)
        self.wordlist_action.set("patterns")
        self.wordlist_action.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(gen_frame, text="Output File:").grid(row=0, column=2, sticky=tk.W, padx=(20,5), pady=5)
        self.wordlist_output = ttk.Entry(gen_frame, width=30)
        self.wordlist_output.insert(0, "generated_wordlist.txt")
        self.wordlist_output.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(gen_frame, text="Max Words:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.max_words = ttk.Entry(gen_frame, width=10)
        self.max_words.insert(0, "10000")
        self.max_words.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Button(gen_frame, text="Generate Wordlist", 
                  command=self.run_wordlist_gen).grid(row=1, column=2, columnspan=2, pady=10)
        
        # Results area
        self.wordlist_results = scrolledtext.ScrolledText(word_frame, height=15, 
                                                         bg='#1e1e1e', fg='#00ff00',
                                                         font=('Consolas', 10))
        self.wordlist_results.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
    def create_banner_tab(self):
        # Banner Grabber Tab
        banner_frame = ttk.Frame(self.notebook)
        self.notebook.add(banner_frame, text="🏷️ Banner Grab")
        
        # Target Section
        banner_target_frame = ttk.LabelFrame(banner_frame, text="Target Configuration", padding=10)
        banner_target_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(banner_target_frame, text="Target:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.banner_target = ttk.Entry(banner_target_frame, width=30)
        self.banner_target.insert(0, "127.0.0.1")
        self.banner_target.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(banner_target_frame, text="Ports:").grid(row=0, column=2, sticky=tk.W, padx=(20,5), pady=5)
        self.banner_ports = ttk.Entry(banner_target_frame, width=20)
        self.banner_ports.insert(0, "21,22,80,443")
        self.banner_ports.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(banner_target_frame, text="Timeout:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.banner_timeout = ttk.Entry(banner_target_frame, width=10)
        self.banner_timeout.insert(0, "5")
        self.banner_timeout.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Button(banner_target_frame, text="Grab Banners", 
                  command=self.run_banner_grab).grid(row=1, column=2, columnspan=2, pady=10)
        
        # Results area
        self.banner_results = scrolledtext.ScrolledText(banner_frame, height=15, 
                                                       bg='#1e1e1e', fg='#00ff00',
                                                       font=('Consolas', 10))
        self.banner_results.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
    def create_logs_tab(self):
        # Logs Tab
        logs_frame = ttk.Frame(self.notebook)
        self.notebook.add(logs_frame, text="📋 Logs")
        
        # Log controls
        controls_frame = ttk.Frame(logs_frame)
        controls_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(controls_frame, text="Clear Logs", 
                  command=self.clear_logs).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls_frame, text="Save Logs", 
                  command=self.save_logs).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls_frame, text="Export Results", 
                  command=self.export_results).pack(side=tk.LEFT, padx=5)
        
        # Logs area
        self.logs_text = scrolledtext.ScrolledText(logs_frame, height=20, 
                                                  bg='#1e1e1e', fg='#00ff00',
                                                  font=('Consolas', 10))
        self.logs_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
    def setup_logging(self):
        self.logs = []
        
    def log_message(self, message, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"
        self.logs.append(log_entry)
        
        # Update logs tab
        self.logs_text.insert(tk.END, log_entry + "\n")
        self.logs_text.see(tk.END)
        
        # Update current tab results
        current_tab = self.notebook.tab(self.notebook.select(), "text")
        if "Network" in current_tab:
            self.network_results.insert(tk.END, log_entry + "\n")
            self.network_results.see(tk.END)
        elif "Web" in current_tab:
            self.web_results.insert(tk.END, log_entry + "\n")
            self.web_results.see(tk.END)
        elif "Password" in current_tab:
            self.pass_results.insert(tk.END, log_entry + "\n")
            self.pass_results.see(tk.END)
        elif "Subdomain" in current_tab:
            self.sub_results.insert(tk.END, log_entry + "\n")
            self.sub_results.see(tk.END)
        elif "Wordlist" in current_tab:
            self.wordlist_results.insert(tk.END, log_entry + "\n")
            self.wordlist_results.see(tk.END)
        elif "Banner" in current_tab:
            self.banner_results.insert(tk.END, log_entry + "\n")
            self.banner_results.see(tk.END)
    
    def run_network_scan(self):
        def scan():
            self.log_message("Starting network scan...")
            try:
                cmd = [sys.executable, "network_recon.py", 
                       self.network_entry.get(), 
                       "--comprehensive"]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
                self.log_message("Network scan completed")
                if result.stdout:
                    self.log_message(result.stdout)
            except Exception as e:
                self.log_message(f"Network scan error: {e}", "ERROR")
        
        threading.Thread(target=scan, daemon=True).start()
    
    def run_port_scan(self):
        def scan():
            self.log_message("Starting port scan...")
            try:
                cmd = [sys.executable, "port_scanner_new.py", 
                       self.port_ip_entry.get(),
                       "-p", self.ports_entry.get()]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
                self.log_message("Port scan completed")
                if result.stdout:
                    self.log_message(result.stdout)
            except Exception as e:
                self.log_message(f"Port scan error: {e}", "ERROR")
        
        threading.Thread(target=scan, daemon=True).start()
    
    def run_web_scan(self):
        def scan():
            self.log_message("Starting web vulnerability scan...")
            try:
                cmd = [sys.executable, "web_vulnerability_scanner.py", 
                       self.web_url_entry.get(),
                       "-T", self.web_threads.get()]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
                self.log_message("Web scan completed")
                if result.stdout:
                    self.log_message(result.stdout)
            except Exception as e:
                self.log_message(f"Web scan error: {e}", "ERROR")
        
        threading.Thread(target=scan, daemon=True).start()
    
    def run_password_crack(self):
        def crack():
            self.log_message("Starting password cracking...")
            try:
                cmd = [sys.executable, "password_cracker.py", 
                       self.hash_entry.get(),
                       "-w", self.wordlist_entry.get(),
                       "-t", self.pass_threads.get()]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
                self.log_message("Password cracking completed")
                if result.stdout:
                    self.log_message(result.stdout)
            except Exception as e:
                self.log_message(f"Password cracking error: {e}", "ERROR")
        
        threading.Thread(target=crack, daemon=True).start()
    
    def run_subdomain_enum(self):
        def enum():
            self.log_message("Starting subdomain enumeration...")
            try:
                cmd = [sys.executable, "subdomain_enumerator.py", 
                       self.domain_entry.get(),
                       "-w", self.sub_wordlist_entry.get(),
                       "-t", self.sub_threads.get()]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
                self.log_message("Subdomain enumeration completed")
                if result.stdout:
                    self.log_message(result.stdout)
            except Exception as e:
                self.log_message(f"Subdomain enumeration error: {e}", "ERROR")
        
        threading.Thread(target=enum, daemon=True).start()
    
    def run_wordlist_gen(self):
        def gen():
            self.log_message("Starting wordlist generation...")
            try:
                cmd = [sys.executable, "advanced_wordlist_generator.py", 
                       "--action", self.wordlist_action.get(),
                       "--output_file", self.wordlist_output.get(),
                       "--num_words", self.max_words.get()]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
                self.log_message("Wordlist generation completed")
                if result.stdout:
                    self.log_message(result.stdout)
            except Exception as e:
                self.log_message(f"Wordlist generation error: {e}", "ERROR")
        
        threading.Thread(target=gen, daemon=True).start()
    
    def run_banner_grab(self):
        def grab():
            self.log_message("Starting banner grabbing...")
            try:
                cmd = [sys.executable, "banner_grabber.py", 
                       self.banner_target.get(),
                       "-P", self.banner_ports.get(),
                       "-t", self.banner_timeout.get()]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
                self.log_message("Banner grabbing completed")
                if result.stdout:
                    self.log_message(result.stdout)
            except Exception as e:
                self.log_message(f"Banner grabbing error: {e}", "ERROR")
        
        threading.Thread(target=grab, daemon=True).start()
    
    def browse_wordlist(self):
        filename = filedialog.askopenfilename(
            title="Select Wordlist File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            self.wordlist_entry.delete(0, tk.END)
            self.wordlist_entry.insert(0, filename)
    
    def clear_logs(self):
        self.logs_text.delete(1.0, tk.END)
        self.logs = []
    
    def save_logs(self):
        filename = filedialog.asksaveasfilename(
            title="Save Logs",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            with open(filename, 'w') as f:
                f.write('\n'.join(self.logs))
            self.log_message(f"Logs saved to {filename}")
    
    def export_results(self):
        filename = filedialog.asksaveasfilename(
            title="Export Results",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("Text files", "*.txt")]
        )
        if filename:
            results = {
                "timestamp": datetime.now().isoformat(),
                "logs": self.logs
            }
            with open(filename, 'w') as f:
                json.dump(results, f, indent=2)
            self.log_message(f"Results exported to {filename}")

def main():
    root = tk.Tk()
    app = CyberSecurityToolkit(root)
    root.mainloop()

if __name__ == "__main__":
    main()

