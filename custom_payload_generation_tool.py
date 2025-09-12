import argparse
import base64
import zlib
import random
import string

class CustomPayloadGenerator:
    def __init__(self):
        self.supported_formats = {
            "shellcode": {"description": "Raw shellcode", "extensions": []},
            "executable": {"description": "Executable file (e.g., .exe, .elf)", "extensions": [".exe", ".elf"]},
            "script": {"description": "Script file (e.g., .py, .ps1, .sh)", "extensions": [".py", ".ps1", ".sh"]},
            "powershell": {"description": "PowerShell script", "extensions": [".ps1"]},
            "python": {"description": "Python script", "extensions": [".py"]},
            "javascript": {"description": "JavaScript code", "extensions": [".js"]},
            "html": {"description": "HTML content", "extensions": [".html"]},
            "vba": {"description": "VBA macro", "extensions": [".vba", ".txt"]}
        }
        self.supported_encodings = {
            "base64": base64.b64encode,
            "hex": lambda x: x.hex().encode(),
            "rot13": self._rot13_encode,
            "gzip": self._gzip_encode,
            "url": self._url_encode,
            "none": lambda x: x
        }
        self.supported_obfuscations = {
            "none": self._no_obfuscation,
            "variable_rename": self._variable_rename_obfuscation,
            "string_concat": self._string_concat_obfuscation,
            "dead_code": self._dead_code_obfuscation,
            "xor": self._xor_obfuscation,
            "base64_multi": self._base64_multi_obfuscation,
            "unicode": self._unicode_obfuscation
        }
        self.supported_os = [
            "windows",
            "linux",
            "macos",
            "all"
        ]

    def _rot13_encode(self, data):
        return data.decode('utf-8').encode('rot13')

    def _gzip_encode(self, data):
        return zlib.compress(data)

    def _url_encode(self, data):
        import urllib.parse
        return urllib.parse.quote_plus(data).encode('utf-8')

    def _no_obfuscation(self, code):
        return code

    def _variable_rename_obfuscation(self, code):
        # Simple variable renaming for demonstration
        # In a real scenario, this would require AST parsing
        new_code = code
        for _ in range(random.randint(1, 5)):
            old_var = ''.join(random.choices(string.ascii_lowercase, k=random.randint(3, 7)))
            new_var = ''.join(random.choices(string.ascii_lowercase, k=random.randint(8, 12)))
            new_code = new_code.replace(old_var, new_var)
        return new_code

    def _string_concat_obfuscation(self, code):
        # Simple string concatenation for demonstration
        # In a real scenario, this would require more sophisticated parsing
        new_code = code
        if "\"" in new_code:
            parts = new_code.split("\"")
            new_parts = []
            for i, part in enumerate(parts):
                if i % 2 == 1: # Inside a string literal
                    if len(part) > 5:
                        split_point = random.randint(1, len(part) - 1)
                        new_parts.append(f'\"' + part[:split_point] + '" + \"' + part[split_point:] + '\"' )
                    else:
                        new_parts.append(f'\"' + part + '\"' )
                else:
                    new_parts.append(part)
            new_code = ''.join(new_parts)
        return new_code

    def _dead_code_obfuscation(self, code):
        # Adds random dead code lines
        lines = code.splitlines()
        for _ in range(random.randint(1, 5)):
            insert_line = random.randint(0, len(lines))
            dead_code_line = f"# Dead code: {random.randint(10000, 99999)}"
            lines.insert(insert_line, dead_code_line)
        return "\n".join(lines)

    def _xor_obfuscation(self, data, key=None):
        if not key:
            key = random.randint(1, 255)
        return bytes([b ^ key for b in data]), key

    def _base64_multi_obfuscation(self, data, iterations=3):
        encoded_data = data
        for _ in range(iterations):
            encoded_data = base64.b64encode(encoded_data)
        return encoded_data

    def _unicode_obfuscation(self, code):
        # Simple unicode obfuscation for demonstration
        # Replaces some characters with their unicode escape sequences
        new_code = code
        for char in ['a', 'e', 'i', 'o', 'u', ' ']:
            if char in new_code:
                new_code = new_code.replace(char, f'\\u{ord(char):04x}')
        return new_code

    def generate_payload(
        self,
        payload_content: str,
        payload_format: str,
        target_os: str,
        encoding_method: str = "none",
        obfuscation_level: str = "none",
        output_filename: str = "payload"
    ):
        if payload_format not in self.supported_formats:
            print(f"Error: Unsupported payload format '{payload_format}'. Supported formats: {list(self.supported_formats.keys())}")
            return None
        if encoding_method not in self.supported_encodings:
            print(f"Error: Unsupported encoding method '{encoding_method}'. Supported encodings: {list(self.supported_encodings.keys())}")
            return None
        if obfuscation_level not in self.supported_obfuscations:
            print(f"Error: Unsupported obfuscation level '{obfuscation_level}'. Supported obfuscations: {list(self.supported_obfuscations.keys())}")
            return None
        if target_os.lower() not in self.supported_os:
            print(f"Error: Unsupported target OS '{target_os}'. Supported OS: {self.supported_os}")
            return None

        print(f"\n--- Generating Custom Payload ---")
        print(f"Content length: {len(payload_content)} bytes")
        print(f"Format: {payload_format}")
        print(f"Target OS: {target_os}")
        print(f"Encoding: {encoding_method}")
        print(f"Obfuscation: {obfuscation_level}")

        processed_content = payload_content.encode('utf-8')

        # Apply obfuscation
        obfuscation_func = self.supported_obfuscations[obfuscation_level]
        if obfuscation_level == "xor":
            processed_content, xor_key = obfuscation_func(processed_content)
            print(f"XOR Key: {xor_key}")
        elif obfuscation_level == "base64_multi":
            processed_content = obfuscation_func(processed_content)
        elif obfuscation_level == "unicode":
            processed_content = obfuscation_func(processed_content.decode('utf-8')).encode('utf-8')
        else:
            processed_content = obfuscation_func(processed_content.decode('utf-8')).encode('utf-8')

        # Apply encoding
        encoding_func = self.supported_encodings[encoding_method]
        final_payload = encoding_func(processed_content)

        # Determine file extension
        ext = ""
        if payload_format in self.supported_formats:
            if target_os.lower() == "windows":
                if payload_format == "executable":
                    ext = ".exe"
                elif payload_format == "script":
                    ext = ".sh"
                elif payload_format == "powershell":
                    ext = ".ps1"
                elif payload_format == "python":
                    ext = ".py"
                elif payload_format == "javascript":
                    ext = ".js"
                elif payload_format == "html":
                    ext = ".html"
                elif payload_format == "vba":
                    ext = ".vba"
            elif target_os.lower() == "linux" or target_os.lower() == "macos":
                if payload_format == "executable":
                    ext = ".elf"
                elif payload_format == "script":
                    ext = ".sh"
                elif payload_format == "python":
                    ext = ".py"
                elif payload_format == "javascript":
                    ext = ".js"
                elif payload_format == "html":
                    ext = ".html"
                elif payload_format == "vba":
                    ext = ".vba"
            elif target_os.lower() == "all":
                if payload_format == "python":
                    ext = ".py"
                elif payload_format == "javascript":
                    ext = ".js"
                elif payload_format == "html":
                    ext = ".html"
                elif payload_format == "vba":
                    ext = ".vba"

        full_output_filename = f"{output_filename}{ext}"

        try:
            with open(full_output_filename, 'wb') as f:
                f.write(final_payload)
            print(f"Payload successfully generated and saved to {full_output_filename}")
            return full_output_filename
        except Exception as e:
            print(f"Error saving payload: {e}")
            return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Custom Payload Generation Tool.")
    parser.add_argument("--content", required=True, help="The raw content of the payload (e.g., shellcode, script code).")
    parser.add_argument("--format", required=True, choices=list(CustomPayloadGenerator().supported_formats.keys()), help="Format of the payload.")
    parser.add_argument("--os", required=True, choices=CustomPayloadGenerator().supported_os, help="Target operating system.")
    parser.add_argument("--encoding", default="none", choices=list(CustomPayloadGenerator().supported_encodings.keys()), help="Encoding method for the payload.")
    parser.add_argument("--obfuscation", default="none", choices=list(CustomPayloadGenerator().supported_obfuscations.keys()), help="Obfuscation level for the payload.")
    parser.add_argument("--output_filename", default="generated_payload", help="Name of the output file (without extension).")

    args = parser.parse_args()

    generator = CustomPayloadGenerator()
    generator.generate_payload(
        payload_content=args.content,
        payload_format=args.format,
        target_os=args.os,
        encoding_method=args.encoding,
        obfuscation_level=args.obfuscation,
        output_filename=args.output_filename
    )

    print("\n[LEGAL DISCLAIMER] This tool is for educational and simulated purposes only. Do not use for illegal activities.)")
