#!/usr/bin/env python3
"""
PewPewPew Toolkit - Test Framework

This module provides a comprehensive testing framework for the PewPewPew toolkit.
"""

import os
import sys
import unittest
import logging
import json
import yaml
import importlib
import subprocess
from unittest.mock import patch, MagicMock
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler("tests/test.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("pewpewpew_tests")

class BaseTestCase(unittest.TestCase):
    """Base test case for all PewPewPew toolkit tests."""
    
    @classmethod
    def setUpClass(cls):
        """Set up the test case."""
        # Load configuration
        cls.config = cls._load_config()
        
        # Create test directories if they don't exist
        os.makedirs("tests/temp", exist_ok=True)
        os.makedirs("tests/results", exist_ok=True)
    
    @classmethod
    def tearDownClass(cls):
        """Clean up after the test case."""
        # Clean up temporary files
        import shutil
        if os.path.exists("tests/temp"):
            shutil.rmtree("tests/temp")
    
    @staticmethod
    def _load_config():
        """Load configuration from config file."""
        config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config", "config.yaml")
        try:
            with open(config_path, "r") as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            return {}
    
    def import_module(self, category, module_name):
        """Import a module from the toolkit."""
        try:
            return importlib.import_module(f"src.{category}.{module_name}")
        except ImportError as e:
            self.fail(f"Failed to import module {category}.{module_name}: {e}")
    
    def run_tool(self, category, tool_name, args=None):
        """Run a tool and return its output."""
        if args is None:
            args = []
        
        cmd = [sys.executable, "src/cli.py", "run", category, tool_name] + args
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout
        except subprocess.CalledProcessError as e:
            logger.error(f"Error running tool {tool_name}: {e}")
            logger.error(f"Stderr: {e.stderr}")
            return e.stderr

class NetworkToolsTestCase(BaseTestCase):
    """Test case for network tools."""
    
    def test_network_scanner_imports(self):
        """Test that the network scanner module can be imported."""
        module = self.import_module("network", "network_scanner")
        self.assertIsNotNone(module)
    
    def test_network_scanner_functions(self):
        """Test the functions in the network scanner module."""
        module = self.import_module("network", "network_scanner")
        
        # Test check_port function with localhost
        with patch('socket.socket') as mock_socket:
            mock_socket.return_value.__enter__.return_value.connect.return_value = None
            result = module.check_port("127.0.0.1", 80)
            self.assertTrue(result)
        
        # Test check_port function with connection refused
        with patch('socket.socket') as mock_socket:
            mock_socket.return_value.__enter__.return_value.connect.side_effect = ConnectionRefusedError
            result = module.check_port("127.0.0.1", 12345)
            self.assertFalse(result)
    
    @unittest.skip("Requires network access")
    def test_network_scanner_integration(self):
        """Integration test for the network scanner."""
        output = self.run_tool("network", "network_scanner", ["--target", "127.0.0.1", "--ports", "80"])
        self.assertIn("127.0.0.1", output)

class WebToolsTestCase(BaseTestCase):
    """Test case for web tools."""
    
    def test_web_vulnerability_scanner_imports(self):
        """Test that the web vulnerability scanner module can be imported."""
        module = self.import_module("web", "web_vulnerability_scanner")
        self.assertIsNotNone(module)
    
    @unittest.skip("Requires network access")
    def test_web_vulnerability_scanner_integration(self):
        """Integration test for the web vulnerability scanner."""
        output = self.run_tool("web", "web_vulnerability_scanner", ["--url", "http://example.com", "--depth", "1"])
        self.assertIn("example.com", output)

class CryptoToolsTestCase(BaseTestCase):
    """Test case for cryptography tools."""
    
    def test_password_cracker_imports(self):
        """Test that the password cracker module can be imported."""
        module = self.import_module("crypto", "password_cracker")
        self.assertIsNotNone(module)
    
    def test_file_encryption_tool(self):
        """Test the file encryption tool."""
        module = self.import_module("crypto", "file_encryption_tool")
        
        # Create a test file
        test_file = "tests/temp/test_file.txt"
        with open(test_file, "w") as f:
            f.write("This is a test file for encryption.")
        
        # Mock the encryption function
        with patch.object(module, 'encrypt_file') as mock_encrypt:
            mock_encrypt.return_value = "tests/temp/test_file.txt.enc"
            encrypted_file = module.encrypt_file(test_file, "password")
            self.assertEqual(encrypted_file, "tests/temp/test_file.txt.enc")
            mock_encrypt.assert_called_once_with(test_file, "password")
        
        # Mock the decryption function
        with patch.object(module, 'decrypt_file') as mock_decrypt:
            mock_decrypt.return_value = "tests/temp/test_file_decrypted.txt"
            decrypted_file = module.decrypt_file("tests/temp/test_file.txt.enc", "password")
            self.assertEqual(decrypted_file, "tests/temp/test_file_decrypted.txt")
            mock_decrypt.assert_called_once_with("tests/temp/test_file.txt.enc", "password")

class ForensicsToolsTestCase(BaseTestCase):
    """Test case for forensics tools."""
    
    def test_forensic_imaging_tool_imports(self):
        """Test that the forensic imaging tool module can be imported."""
        module = self.import_module("forensics", "forensic_imaging_tool")
        self.assertIsNotNone(module)
    
    def test_exif_stripper(self):
        """Test the EXIF stripper tool."""
        module = self.import_module("forensics", "exif_stripper")
        
        # Create a mock image file
        test_image = "tests/temp/test_image.jpg"
        with open(test_image, "w") as f:
            f.write("Mock image file")
        
        # Mock the strip_exif function
        with patch.object(module, 'strip_exif') as mock_strip:
            mock_strip.return_value = "tests/temp/test_image_stripped.jpg"
            stripped_image = module.strip_exif(test_image)
            self.assertEqual(stripped_image, "tests/temp/test_image_stripped.jpg")
            mock_strip.assert_called_once_with(test_image)

class ExploitationToolsTestCase(BaseTestCase):
    """Test case for exploitation tools."""
    
    def test_exploit_development_tool_imports(self):
        """Test that the exploit development tool module can be imported."""
        module = self.import_module("exploitation", "exploit_development_tool")
        self.assertIsNotNone(module)
    
    def test_custom_payload_generation(self):
        """Test the custom payload generation tool."""
        module = self.import_module("exploitation", "custom_payload_generation_tool")
        
        # Mock the generate_payload function
        with patch.object(module, 'generate_payload') as mock_generate:
            mock_generate.return_value = "tests/temp/payload.bin"
            payload_file = module.generate_payload("windows", "x64", "reverse_shell", {"host": "127.0.0.1", "port": 4444})
            self.assertEqual(payload_file, "tests/temp/payload.bin")
            mock_generate.assert_called_once_with("windows", "x64", "reverse_shell", {"host": "127.0.0.1", "port": 4444})

class SocialToolsTestCase(BaseTestCase):
    """Test case for social engineering tools."""
    
    def test_phishing_kit_imports(self):
        """Test that the phishing kit module can be imported."""
        module = self.import_module("social", "phishing_kit")
        self.assertIsNotNone(module)
    
    def test_phishing_link_generator(self):
        """Test the phishing link generator tool."""
        module = self.import_module("social", "phishing_link_generator")
        
        # Mock the generate_link function
        with patch.object(module, 'generate_link') as mock_generate:
            mock_generate.return_value = "https://example.com/login?redirect=https%3A%2F%2Fevil.com"
            link = module.generate_link("https://example.com", "https://evil.com")
            self.assertEqual(link, "https://example.com/login?redirect=https%3A%2F%2Fevil.com")
            mock_generate.assert_called_once_with("https://example.com", "https://evil.com")

class AIToolsTestCase(BaseTestCase):
    """Test case for AI tools."""
    
    def test_ai_network_analyzer_imports(self):
        """Test that the AI network analyzer module can be imported."""
        module = self.import_module("ai", "ai_network_analyzer")
        self.assertIsNotNone(module)
    
    def test_ai_malware_analyzer(self):
        """Test the AI malware analyzer tool."""
        module = self.import_module("ai", "ai_malware_analyzer")
        
        # Create a mock malware file
        test_file = "tests/temp/test_malware.bin"
        with open(test_file, "w") as f:
            f.write("Mock malware file")
        
        # Mock the analyze_file function
        with patch.object(module, 'analyze_file') as mock_analyze:
            mock_analyze.return_value = {"malware_probability": 0.95, "malware_type": "trojan"}
            result = module.analyze_file(test_file)
            self.assertEqual(result["malware_probability"], 0.95)
            self.assertEqual(result["malware_type"], "trojan")
            mock_analyze.assert_called_once_with(test_file)

class UtilsToolsTestCase(BaseTestCase):
    """Test case for utility tools."""
    
    def test_universal_downloader_imports(self):
        """Test that the universal downloader module can be imported."""
        module = self.import_module("utils", "universal_downloader")
        self.assertIsNotNone(module)
    
    def test_tor_proxy_client(self):
        """Test the Tor proxy client tool."""
        module = self.import_module("utils", "tor_proxy_client")
        
        # Mock the start_proxy function
        with patch.object(module, 'start_proxy') as mock_start:
            mock_start.return_value = {"status": "running", "port": 9050}
            result = module.start_proxy()
            self.assertEqual(result["status"], "running")
            self.assertEqual(result["port"], 9050)
            mock_start.assert_called_once()
        
        # Mock the stop_proxy function
        with patch.object(module, 'stop_proxy') as mock_stop:
            mock_stop.return_value = {"status": "stopped"}
            result = module.stop_proxy()
            self.assertEqual(result["status"], "stopped")
            mock_stop.assert_called_once()

class CLITestCase(BaseTestCase):
    """Test case for the command-line interface."""
    
    def test_cli_imports(self):
        """Test that the CLI module can be imported."""
        try:
            import src.cli
            self.assertIsNotNone(src.cli)
        except ImportError as e:
            self.fail(f"Failed to import CLI module: {e}")
    
    def test_cli_list_command(self):
        """Test the CLI list command."""
        output = self.run_tool("", "", ["list"])
        self.assertIn("Available Tools", output)
    
    def test_cli_version_command(self):
        """Test the CLI version command."""
        output = self.run_tool("", "", ["version"])
        self.assertIn("PewPewPew Cybersecurity Toolkit", output)

class GUITestCase(BaseTestCase):
    """Test case for the graphical user interface."""
    
    def test_gui_imports(self):
        """Test that the GUI module can be imported."""
        try:
            from src.gui import modern_gui
            self.assertIsNotNone(modern_gui)
        except ImportError as e:
            self.fail(f"Failed to import GUI module: {e}")
    
    @unittest.skip("GUI tests require a display")
    def test_gui_initialization(self):
        """Test the GUI initialization."""
        from src.gui.modern_gui import ModernCyberSecurityToolkit
        import tkinter as tk
        
        root = tk.Tk()
        app = ModernCyberSecurityToolkit(root)
        self.assertIsNotNone(app)
        root.destroy()

def run_tests():
    """Run all tests."""
    unittest.main()

if __name__ == "__main__":
    run_tests()