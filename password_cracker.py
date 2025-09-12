import hashlib
import threading
import time
import argparse
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
import re
import bcrypt
import scrypt
import logging

logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')

class PasswordCracker:
    def __init__(self, wordlist_path, max_threads=4):
        self.wordlist_path = wordlist_path
        self.max_threads = max_threads
        self.found_password = None
        self.lock = threading.Lock()
        self.attempts = 0
        self.start_time = None
        
    def detect_hash_type(self, hash_string):
        """Detect hash type based on length and character pattern."""
        hash_string = hash_string.strip()
        
        # Common prefixes for crypt() hashes
        if hash_string.startswith('$2a$') or hash_string.startswith('$2b$') or hash_string.startswith('$2y$'):
            return 'bcrypt'
        elif hash_string.startswith('$6$'):
            return 'sha512_crypt'
        elif hash_string.startswith('$5$'):
            return 'sha256_crypt'
        elif hash_string.startswith('$1$'):
            return 'md5_crypt'
        elif hash_string.startswith('$s0$'): # Scrypt hash from macOS /etc/shadow
            return 'scrypt'
        elif hash_string.startswith('$argon2id$'):
            return 'argon2id'
        
        # Length-based detection for common hashes
        if len(hash_string) == 32 and re.match(r'^[a-f0-9]+$', hash_string):
            return 'md5'
        elif len(hash_string) == 40 and re.match(r'^[a-f0-9]+$', hash_string):
            return 'sha1'
        elif len(hash_string) == 64 and re.match(r'^[a-f0-9]+$', hash_string):
            return 'sha256'
        elif len(hash_string) == 128 and re.match(r'^[a-f0-9]+$', hash_string):
            return 'sha512'
        elif len(hash_string) == 56 and re.match(r'^[a-f0-9]+$', hash_string):
            return 'sha224'
        elif len(hash_string) == 96 and re.match(r'^[a-f0-9]+$', hash_string):
            return 'sha384'
        
        return 'unknown'
    
    def hash_password(self, password, hash_type, target_hash=None):
        """Hash password using specified algorithm for comparison."""
        try:
            if hash_type == 'md5':
                return hashlib.md5(password.encode()).hexdigest()
            elif hash_type == 'sha1':
                return hashlib.sha1(password.encode()).hexdigest()
            elif hash_type == 'sha224':
                return hashlib.sha224(password.encode()).hexdigest()
            elif hash_type == 'sha256':
                return hashlib.sha256(password.encode()).hexdigest()
            elif hash_type == 'sha384':
                return hashlib.sha384(password.encode()).hexdigest()
            elif hash_type == 'sha512':
                return hashlib.sha512(password.encode()).hexdigest()
            elif hash_type == 'bcrypt':
                return bcrypt.checkpw(password.encode(), target_hash.encode())
            elif hash_type == 'scrypt':
                # scrypt.verify requires the original hash (which contains salt and params)
                try:
                    return scrypt.verify(password.encode(), target_hash.encode())
                except scrypt.error:
                    return False # Invalid hash format or parameters
            elif hash_type == 'md5_crypt':
                # Requires passlib or similar for proper handling
                logging.warning("md5_crypt cracking requires a dedicated library like passlib.")
                return False
            elif hash_type == 'sha256_crypt':
                logging.warning("sha256_crypt cracking requires a dedicated library like passlib.")
                return False
            elif hash_type == 'sha512_crypt':
                logging.warning("sha512_crypt cracking requires a dedicated library like passlib.")
                return False
            elif hash_type == 'argon2id':
                logging.warning("argon2id cracking requires a dedicated library like argon2-cffi.")
                return False
            else:
                logging.warning(f"Unsupported hash type for comparison: {hash_type}")
                return False
        except Exception as e:
            logging.error(f"[!] Error during password hashing/comparison for {hash_type}: {e}")
            return False
    
    def crack_batch(self, passwords, target_hash, hash_type):
        """Crack a batch of passwords."""
        for password in passwords:
            if self.found_password:
                return None
                
            with self.lock:
                self.attempts += 1
                if self.attempts % 10000 == 0:
                    elapsed = time.time() - self.start_time
                    rate = self.attempts / elapsed if elapsed > 0 else 0
                    logging.info(f"[*] Attempted {self.attempts} passwords ({rate:.0f} p/s)")
            
            # For bcrypt and scrypt, target_hash is the full hash string containing salt
            # For others, target_hash is just the hash value
            if self.hash_password(password, hash_type, target_hash=target_hash):
                with self.lock:
                    self.found_password = password
                return password
        
        return None
    
    def crack_password(self, target_hash, hash_type=None):
        """Main password cracking function with threading support."""
        if hash_type is None:
            hash_type = self.detect_hash_type(target_hash)
        
        logging.info(f"[*] Detected hash type: {hash_type}")
        logging.info(f"[*] Target hash: {target_hash}")
        logging.info(f"[*] Using {self.max_threads} threads")
        
        if not os.path.exists(self.wordlist_path):
            logging.error(f"[!] Wordlist not found: {self.wordlist_path}")
            return None
        
        # Get wordlist size for progress tracking
        with open(self.wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
            total_lines = sum(1 for _ in f)
        
        logging.info(f"[*] Wordlist contains {total_lines} passwords")
        
        self.start_time = time.time()
        
        # Read all passwords into memory for threading
        passwords = []
        with open(self.wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                password = line.strip()
                if password:
                    passwords.append(password)
        
        # Split passwords into chunks for threading
        chunk_size = (len(passwords) + self.max_threads - 1) // self.max_threads # Ensure all passwords are covered
        password_chunks = [passwords[i:i + chunk_size] for i in range(0, len(passwords), chunk_size)]
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = [
                executor.submit(self.crack_batch, chunk, target_hash, hash_type)
                for chunk in password_chunks
            ]
            
            for future in as_completed(futures):
                result = future.result()
                if result:
                    elapsed = time.time() - self.start_time
                    logging.info(f"\n[+] Password found: {result}")
                    logging.info(f"[*] Time taken: {elapsed:.2f} seconds")
                    logging.info(f"[*] Total attempts: {self.attempts}")
                    return result
        
        elapsed = time.time() - self.start_time
        logging.info(f"\n[-] Password not found in wordlist")
        logging.info(f"[*] Time taken: {elapsed:.2f} seconds")
        logging.info(f"[*] Total attempts: {self.attempts}")
        return None
    
    def generate_wordlist_variations(self, base_wordlist, output_file):
        """Generate variations of passwords (common mutations)."""
        logging.info(f"[*] Generating password variations...")
        
        variations = set()
        
        with open(base_wordlist, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                password = line.strip()
                if not password:
                    continue
                
                variations.add(password)
                variations.add(password.lower())
                variations.add(password.upper())
                variations.add(password.capitalize())
                
                # Add common substitutions (LeetSpeak)
                substitutions = {
                    'a': ['@', '4'], 'e': ['3'], 'i': ['1', '!'], 'o': ['0'], 's': ['$', '5'],
                    't': ['7'], 'l': ['1'], 'g': ['9'], 'b': ['8']
                }
                
                def apply_substitutions(word):
                    if not word:
                        yield ""
                        return
                    
                    first_char = word[0]
                    rest_of_word = word[1:]
                    
                    for sub in substitutions.get(first_char.lower(), [first_char]):
                        for suffix in apply_substitutions(rest_of_word):
                            yield sub + suffix
                
                for sub_variation in apply_substitutions(password):
                    variations.add(sub_variation)
                
                # Add numbers
                for i in range(10):
                    variations.add(password + str(i))
                    variations.add(str(i) + password)
                
                # Add common suffixes
                for suffix in ['123', '!', '?', '2023', '2024', '@123', '!', '!!', '!!!']:
                    variations.add(password + suffix)
                
                # Add common prefixes
                for prefix in ['pass', 'Pass', 'P@ss']:
                    variations.add(prefix + password)

                # Capitalize first letter and add numbers/suffixes
                if len(password) > 0:
                    cap_password = password[0].upper() + password[1:]
                    for i in range(10):
                        variations.add(cap_password + str(i))
                    for suffix in ['123', '!', '?']:
                        variations.add(cap_password + suffix)

        with open(output_file, 'w', encoding='utf-8') as f:
            for variation in sorted(list(variations)):
                f.write(variation + '\n')
        
        logging.info(f"[*] Generated {len(variations)} password variations")
        return len(variations)

def main():
    parser = argparse.ArgumentParser(description="Enhanced Password Cracker")
    parser.add_argument("hash", help="Hash to crack")
    parser.add_argument("-w", "--wordlist", required=True, help="Path to wordlist file")
    parser.add_argument("-t", "--threads", type=int, default=4, help="Number of threads")
    parser.add_argument("-T", "--type", help="Hash type (auto-detect if not specified)")
    parser.add_argument("--generate-variations", help="Generate variations of wordlist and save to a new file")
    
    args = parser.parse_args()
    
    cracker = PasswordCracker(args.wordlist, args.threads)
    
    if args.generate_variations:
        cracker.generate_wordlist_variations(args.wordlist, args.generate_variations)
        return
    
    result = cracker.crack_password(args.hash, args.type)
    
    if result:
        logging.info(f"\n[SUCCESS] Password cracked: {result}")
    else:
        logging.info(f"\n[FAILED] Password not found in wordlist")

if __name__ == "__main__":
    main()