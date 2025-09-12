import hashlib
import itertools
import string

def generate_md5_hash(password):
    """Generates an MD5 hash for a given password."""
    return hashlib.md5(password.encode()).hexdigest()

def brute_force_md5(target_hash, charset=string.ascii_lowercase + string.digits, max_length=4):
    """
    Attempts to brute-force an MD5 hash.
    This function is for educational purposes only to demonstrate the concept of brute-forcing.
    It is NOT intended for illegal or unethical activities.
    """
    print(f"[*] Attempting to brute-force hash: {target_hash}")
    for length in range(1, max_length + 1):
        for attempt in itertools.product(charset, repeat=length):
            password_attempt = "".join(attempt)
            if generate_md5_hash(password_attempt) == target_hash:
                print(f"[+] Hash cracked! Password: {password_attempt}")
                return password_attempt
            # print(f"[-] Trying: {password_attempt}") # Uncomment for verbose output
    print("[-] Password not found within the specified charset and max length.")
    return None

if __name__ == "__main__":
    # Example Usage (for demonstration only)
    known_password = "test"
    known_hash = generate_md5_hash(known_password)
    print(f"[*] Known password: {known_password}, MD5 hash: {known_hash}")

    # Try to crack the known hash
    brute_force_md5(known_hash, max_length=5)

    # Example of a hash that might take a long time or not be found
    # brute_force_md5("5d41402abc4b2a76b9719d911017c592", max_length=6) # Hash for 'hello'

    print("\nWARNING: This script is for educational and demonstration purposes ONLY.")
    print("Brute-forcing passwords without explicit permission is illegal and unethical.")