import os
import argparse
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64

class FileEncryptionTool:
    """
    A conceptual example of a File Encryption Tool.
    This tool demonstrates basic functionalities for encrypting and decrypting files
    using AES encryption with a user-provided password.

    WARNING: This tool is for educational and ethical hacking purposes ONLY.
    Unauthorized access to or manipulation of data is illegal and harmful. Do not deploy or use
    this code on any system without explicit permission. The developer is not
    responsible for any misuse or damage caused by this software.
    """

    def __init__(self):
        pass

    def _derive_key(self, password, salt):
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key

    def generate_key(self, password, key_file):
        salt = os.urandom(16)
        key = self._derive_key(password, salt)
        with open(key_file, "wb") as f:
            f.write(salt + key)
        print(f"[+] Encryption key generated and saved to {key_file}")

    def load_key(self, key_file, password):
        with open(key_file, "rb") as f:
            data = f.read()
        salt = data[:16]
        stored_key = data[16:]
        derived_key = self._derive_key(password, salt)
        if derived_key == stored_key:
            print("[+] Key loaded successfully.")
            return Fernet(derived_key)
        else:
            print("[-] Incorrect password or corrupted key file.")
            return None

    def encrypt_file(self, input_file, output_file, fernet_instance):
        try:
            with open(input_file, "rb") as f:
                plaintext = f.read()
            ciphertext = fernet_instance.encrypt(plaintext)
            with open(output_file, "wb") as f:
                f.write(ciphertext)
            print(f"[+] File '{input_file}' encrypted to '{output_file}' successfully.")
        except Exception as e:
            print(f"[-] Error encrypting file: {e}")

    def decrypt_file(self, input_file, output_file, fernet_instance):
        try:
            with open(input_file, "rb") as f:
                ciphertext = f.read()
            plaintext = fernet_instance.decrypt(ciphertext)
            with open(output_file, "wb") as f:
                f.write(plaintext)
            print(f"[+] File '{input_file}' decrypted to '{output_file}' successfully.")
        except Exception as e:
            print(f"[-] Error decrypting file: {e}")


if __name__ == "__main__":
    # Legal Warning
    print("--------------------------------------------------------------------")
    print("WARNING: This tool is for educational and ethical hacking purposes ONLY.")
    print("Unauthorized access to or manipulation of data is illegal and harmful. Do not deploy or use")
    print("this code on any system without explicit permission. The developer is not")
    print("responsible for any misuse or damage caused by this software.")
    print("--------------------------------------------------------------------\n")

    parser = argparse.ArgumentParser(description="File Encryption Tool.")
    subparsers = parser.add_subparsers(dest="action", help="Action to perform.")

    # Generate Key subcommand
    gen_key_parser = subparsers.add_parser("genkey", help="Generate an encryption key.")
    gen_key_parser.add_argument("--password", required=True, help="Password to derive the key from.")
    gen_key_parser.add_argument("--key_file", required=True, help="File to save the generated key.")

    # Encrypt subcommand
    encrypt_parser = subparsers.add_parser("encrypt", help="Encrypt a file.")
    encrypt_parser.add_argument("--input_file", required=True, help="Path to the input file.")
    encrypt_parser.add_argument("--output_file", required=True, help="Path for the encrypted output file.")
    encrypt_parser.add_argument("--key_file", required=True, help="Path to the encryption key file.")
    encrypt_parser.add_argument("--password", required=True, help="Password used to derive the key.")

    # Decrypt subcommand
    decrypt_parser = subparsers.add_parser("decrypt", help="Decrypt a file.")
    decrypt_parser.add_argument("--input_file", required=True, help="Path to the encrypted input file.")
    decrypt_parser.add_argument("--output_file", required=True, help="Path for the decrypted output file.")
    decrypt_parser.add_argument("--key_file", required=True, help="Path to the encryption key file.")
    decrypt_parser.add_argument("--password", required=True, help="Password used to derive the key.")

    args = parser.parse_args()
    tool = FileEncryptionTool()

    if args.action == "genkey":
        tool.generate_key(args.password, args.key_file)
    elif args.action == "encrypt":
        fernet_instance = tool.load_key(args.key_file, args.password)
        if fernet_instance:
            tool.encrypt_file(args.input_file, args.output_file, fernet_instance)
    elif args.action == "decrypt":
        fernet_instance = tool.load_key(args.key_file, args.password)
        if fernet_instance:
            tool.decrypt_file(args.input_file, args.output_file, fernet_instance)
    else:
        parser.print_help()