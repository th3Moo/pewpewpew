import argparse
import itertools
import os
import random
import string
import threading
import time
import gzip
from concurrent.futures import ThreadPoolExecutor, as_completed

class AdvancedWordlistGenerator:
    def __init__(self, max_threads=4):
        self.max_threads = max_threads
        self.generated_count = 0
        self.lock = threading.Lock()
        
        # Common patterns and data
        self.common_names = [
            "john", "jane", "mike", "sara", "chris", "alex", "emma", "david", "lisa", "matt",
            "admin", "user", "test", "guest", "root", "administrator", "support", "helpdesk"
        ]
        
        self.common_words = [
            "password", "123456", "qwerty", "abc123", "password123", "admin", "letmein",
            "welcome", "monkey", "dragon", "master", "hello", "login", "pass", "secret"
        ]
        
        self.special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        self.leet_speak = {
            'a': '@', 'e': '3', 'i': '1', 'o': '0', 's': '$', 't': '7',
            'A': '@', 'E': '3', 'I': '1', 'O': '0', 'S': '$', 'T': '7'
        }

    def generate_permutations(self, characters, min_length, max_length, max_words=None):
        """Generates wordlists based on permutations of given characters."""
        print(f"\n--- Generating Permutations (Min: {min_length}, Max: {max_length}) ---")
        count = 0
        for length in range(min_length, max_length + 1):
            for perm in itertools.product(characters, repeat=length):
                if max_words and count >= max_words:
                    return
                yield "".join(perm)
                count += 1
                if count % 10000 == 0:
                    print(f"[*] Generated {count} permutations...")

    def generate_combinations(self, characters, min_length, max_length, max_words=None):
        """Generates wordlists based on combinations of given characters."""
        print(f"\n--- Generating Combinations (Min: {min_length}, Max: {max_length}) ---")
        count = 0
        for length in range(min_length, max_length + 1):
            for comb in itertools.combinations(characters, length):
                if max_words and count >= max_words:
                    return
                yield "".join(comb)
                count += 1
                if count % 10000 == 0:
                    print(f"[*] Generated {count} combinations...")

    def generate_from_dictionary(self, dictionary_file):
        """Generates wordlists from a dictionary file."""
        if not os.path.exists(dictionary_file):
            print(f"Error: Dictionary file not found at '{dictionary_file}'.")
            return

        print(f"\n--- Generating from Dictionary: {dictionary_file} ---")
        with open(dictionary_file, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                word = line.strip()
                if word:
                    yield word

    def generate_from_patterns(self, patterns, num_words=100):
        """Generates wordlists based on common patterns."""
        print(f"\n--- Generating from Patterns (Number of words: {num_words}) ---")
        generated_count = 0
        
        while generated_count < num_words:
            for pattern in patterns:
                if generated_count >= num_words:
                    break
                    
                word = pattern
                
                # Replace placeholders
                if "<YEAR>" in word:
                    word = word.replace("<YEAR>", str(random.randint(1990, 2024)))
                if "<MONTH>" in word:
                    word = word.replace("<MONTH>", str(random.randint(1, 12)).zfill(2))
                if "<DAY>" in word:
                    word = word.replace("<DAY>", str(random.randint(1, 28)).zfill(2))
                if "<NAME>" in word:
                    word = word.replace("<NAME>", random.choice(self.common_names))
                if "<NUMBER>" in word:
                    word = word.replace("<NUMBER>", str(random.randint(0, 9999)))
                if "<WORD>" in word:
                    word = word.replace("<WORD>", random.choice(self.common_words))
                if "<SPECIAL>" in word:
                    word = word.replace("<SPECIAL>", random.choice(self.special_chars))
                
                yield word
                generated_count += 1

    def generate_leet_speak(self, base_words):
        """Generate leet speak variations of words."""
        for word in base_words:
            yield word  # Original word
            leet_word = word
            for char, replacement in self.leet_speak.items():
                leet_word = leet_word.replace(char, replacement)
            if leet_word != word:
                yield leet_word

    def generate_case_variations(self, base_words):
        """Generate case variations of words."""
        for word in base_words:
            yield word  # Original
            yield word.lower()
            yield word.upper()
            yield word.capitalize()
            yield word.title()
            yield word.swapcase()

    def generate_number_suffixes(self, base_words, max_suffix=9999):
        """Add number suffixes to words."""
        for word in base_words:
            yield word  # Original
            for i in range(0, min(100, max_suffix + 1)):
                yield f"{word}{i}"
                if i < 10:  # Add zero-padded versions
                    yield f"{word}{i:02d}"

    def generate_special_char_suffixes(self, base_words):
        """Add special character suffixes to words."""
        for word in base_words:
            yield word  # Original
            for char in self.special_chars[:10]:  # Limit to first 10 special chars
                yield f"{word}{char}"

    def generate_date_patterns(self, base_words):
        """Generate date-based variations."""
        current_year = 2024
        for word in base_words:
            yield word  # Original
            for year in range(current_year - 5, current_year + 1):
                yield f"{word}{year}"
                yield f"{word}{str(year)[2:]}"
            
            # Common date patterns
            for month in range(1, 13):
                yield f"{word}{month:02d}"
                for day in [1, 15, 28]:  # Common days
                    yield f"{word}{month:02d}{day:02d}"

    def apply_rules(self, wordlist, rules_file):
        """Applies rules to an existing wordlist."""
        if not os.path.exists(rules_file):
            print(f"Error: Rules file not found at '{rules_file}'.")
            return

        print(f"\n--- Applying Rules from: {rules_file} ---")
        with open(rules_file, 'r', encoding='utf-8', errors='ignore') as f:
            rules = [line.strip() for line in f if line.strip()]

        for word in wordlist:
            yield word  # Original word first
            
            for rule in rules:
                transformed_word = word
                
                # Basic transformations
                if rule == "capitalize":
                    transformed_word = word.capitalize()
                elif rule == "all_caps":
                    transformed_word = word.upper()
                elif rule == "lowercase":
                    transformed_word = word.lower()
                elif rule == "title_case":
                    transformed_word = word.title()
                elif rule == "swap_case":
                    transformed_word = word.swapcase()
                
                # Append operations
                elif rule == "append_digit":
                    transformed_word = word + str(random.randint(0, 9))
                elif rule == "append_digits":
                    for i in range(10):
                        yield f"{word}{i}"
                    continue
                elif rule == "append_special":
                    transformed_word = word + random.choice(self.special_chars)
                elif rule == "append_year":
                    transformed_word = word + str(random.randint(2020, 2024))
                
                # Prepend operations
                elif rule == "prepend_digit":
                    transformed_word = str(random.randint(0, 9)) + word
                elif rule == "prepend_special":
                    transformed_word = random.choice(self.special_chars) + word
                
                # Leet speak
                elif rule == "leet_speak":
                    for char, replacement in self.leet_speak.items():
                        transformed_word = transformed_word.replace(char, replacement)
                
                # Reverse
                elif rule == "reverse":
                    transformed_word = word[::-1]
                
                # Duplicate
                elif rule == "duplicate":
                    transformed_word = word + word
                
                # Remove vowels
                elif rule == "remove_vowels":
                    vowels = "aeiouAEIOU"
                    transformed_word = ''.join(c for c in word if c not in vowels)
                
                # Remove consonants
                elif rule == "remove_consonants":
                    vowels = "aeiouAEIOU"
                    transformed_word = ''.join(c for c in word if c in vowels)
                
                if transformed_word != word:
                    yield transformed_word

    def generate_comprehensive_wordlist(self, base_words, include_patterns=True):
        """Generate a comprehensive wordlist with all variations."""
        print(f"\n--- Generating Comprehensive Wordlist ---")
        
        all_words = set(base_words)
        
        if include_patterns:
            # Case variations
            print("[*] Generating case variations...")
            all_words.update(self.generate_case_variations(base_words))
            
            # Number suffixes
            print("[*] Generating number suffixes...")
            all_words.update(self.generate_number_suffixes(base_words))
            
            # Special character suffixes
            print("[*] Generating special character suffixes...")
            all_words.update(self.generate_special_char_suffixes(base_words))
            
            # Date patterns
            print("[*] Generating date patterns...")
            all_words.update(self.generate_date_patterns(base_words))
            
            # Leet speak
            print("[*] Generating leet speak variations...")
            all_words.update(self.generate_leet_speak(base_words))
        
        return all_words

    def save_wordlist_stream(self, words_iter, output_file, max_words=None, gzip_output=False):
        """Stream wordlist to file (optionally .gz) with progress tracking and low memory use."""
        print(f"\n--- Saving Wordlist to {output_file}{' (gzip)' if gzip_output else ''} ---")

        count = 0
        if gzip_output:
            with gzip.open(output_file, 'wt', encoding='utf-8') as f:
                for word in words_iter:
                    f.write(f"{word}\n")
                    count += 1
                    if max_words and count >= max_words:
                        break
                    if count % 10000 == 0:
                        print(f"[*] Saved {count} words...")
        else:
            with open(output_file, 'w', encoding='utf-8') as f:
                for word in words_iter:
                    f.write(f"{word}\n")
                    count += 1
                    if max_words and count >= max_words:
                        break
                    if count % 10000 == 0:
                        print(f"[*] Saved {count} words...")

        print(f"[+] Wordlist saved: {count} words in {output_file}")
        return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Advanced Wordlist Generator: A versatile tool for creating highly customizable wordlists for various purposes, including security testing and data analysis. Supports permutations, combinations, dictionary-based generation, pattern-based generation, rule application, and comprehensive wordlist creation.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--action", required=True,
                        choices=["permutations", "combinations", "dictionary", "patterns", "rules", "comprehensive"],
                        help="Specify the action to perform:\
                        - permutations: Generate wordlists by permuting characters.\
                        - combinations: Generate wordlists by combining characters.\
                        - dictionary: Generate wordlists from an existing dictionary file.\
                        - patterns: Generate wordlists based on predefined or custom patterns.\
                        - rules: Apply transformation rules to an existing wordlist.\
                        - comprehensive: Generate a comprehensive wordlist with various transformations.")
    parser.add_argument("--output_file", required=True, help="Path to the output wordlist file (e.g., my_wordlist.txt).")
    parser.add_argument("--gzip", action="store_true", help="Compress the output wordlist using gzip, resulting in a .gz file.")
    parser.add_argument("--seed", type=int, help="Set a deterministic random number generator seed for reproducible output.")

    # Arguments for permutations and combinations
    parser.add_argument("--characters", default="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", 
                        help="Characters to use for permutations/combinations (e.g., 'abcABC123').\
                        Default: all alphanumeric characters.")
    parser.add_argument("--min_length", type=int, help="Minimum length of words to generate.")
    parser.add_argument("--max_length", type=int, help="Maximum length of words to generate.")
    parser.add_argument("--max_words", type=int, help="Maximum number of words to generate (stops generation once this limit is reached).")

    # Arguments for dictionary
    parser.add_argument("--dictionary_file", help="Path to the dictionary file (e.g., common_passwords.txt).")

    # Arguments for patterns
    parser.add_argument("--patterns", nargs='*', help="List of patterns to use (e.g., 'password<YEAR>', '<NAME>123').\
                                                    Placeholders: <YEAR>, <MONTH>, <DAY>, <NAME>, <NUMBER>, <WORD>, <SPECIAL>.\
                                                    If no patterns are provided, a set of default patterns will be used.")
    parser.add_argument("--num_words", type=int, default=100, help="Number of words to generate from patterns (default: 100).")

    # Arguments for rules
    parser.add_argument("--input_wordlist", help="Path to an existing wordlist file to apply rules to.")
    parser.add_argument("--rules_file", help="Path to a file containing rules (e.g., 'capitalize', 'all_caps', 'append_digit', 'append_special').\
                                            Each rule should be on a new line.")

    # Arguments for comprehensive
    parser.add_argument("--base_words", nargs='*', help="Base words for comprehensive generation. These words will be used as a foundation for various transformations.")
    parser.add_argument("--include_patterns", action="store_true", default=True, help="Include pattern variations (leet speak, case changes, etc.) in comprehensive mode (default: True).")

    # Threading
    parser.add_argument("--threads", type=int, default=4, help="Number of threads to use for parallel processing (default: 4).")

    # New arguments for prefixes and suffixes
    parser.add_argument("--prefix", type=str, help="Add a specified prefix to all generated words.")
    parser.add_argument("--suffix", type=str, help="Add a specified suffix to all generated words.")

    # New argument for custom delimiter
    parser.add_argument("--delimiter", type=str, default="", help="Custom delimiter to use when combining elements in patterns (default: no delimiter).")

    # Example usage for demonstration:
    # To run a simple permutation generation:
    # python advanced_wordlist_generator.py --action permutations --output_file example_permutations.txt --min_length 2 --max_length 3 --characters abc --max_words 10

    # To run a simple pattern-based generation:
    # python advanced_wordlist_generator.py --action patterns --output_file example_patterns.txt --patterns "<NAME><YEAR>" --num_words 5

    # To apply rules to an existing wordlist:
    # python advanced_wordlist_generator.py --action rules --input_wordlist my_base_words.txt --rules_file my_rules.txt --output_file transformed_words.txt

    # To generate a comprehensive wordlist:
    # python advanced_wordlist_generator.py --action comprehensive --base_words "password" "admin" --output_file comprehensive_list.txt

    # Remember: This tool is for authorized, non-malicious, and educational activities only.
    # Do not use it for any illegal or unethical purposes.

    args = parser.parse_args()
    if args.seed is not None:
        random.seed(args.seed)
    generator = AdvancedWordlistGenerator(args.threads)

    wordlist_iter = None
    start_time = time.time()

    try:
        if args.action == "permutations":
            if not args.min_length or not args.max_length:
                parser.error("'--min_length' and '--max_length' are required for 'permutations' action.")
            wordlist_iter = generator.generate_permutations(args.characters, args.min_length, args.max_length, args.max_words)
            
        elif args.action == "combinations":
            if not args.min_length or not args.max_length:
                parser.error("'--min_length' and '--max_length' are required for 'combinations' action.")
            wordlist_iter = generator.generate_combinations(args.characters, args.min_length, args.max_length, args.max_words)
            
        elif args.action == "dictionary":
            if not args.dictionary_file:
                parser.error("'--dictionary_file' is required for 'dictionary' action.")
            wordlist_iter = generator.generate_from_dictionary(args.dictionary_file)
            
        elif args.action == "patterns":
            if not args.patterns:
                # Use default patterns if none provided
                args.patterns = [
                    "<WORD><YEAR>", "<NAME><NUMBER>", "admin<SPECIAL>", 
                    "<WORD>123", "user<YEAR>", "test<MONTH><DAY>"
                ]
            wordlist_iter = generator.generate_from_patterns(args.patterns, args.num_words, args.delimiter)
            
        elif args.action == "rules":
            if not args.input_wordlist or not args.rules_file:
                parser.error("'--input_wordlist' and '--rules_file' are required for 'rules' action.")
            # Read the input wordlist first to apply rules
            with open(args.input_wordlist, 'r', encoding='utf-8', errors='ignore') as f:
                input_words = [line.strip() for line in f if line.strip()]
            wordlist_iter = generator.apply_rules(input_words, args.rules_file)
            
        elif args.action == "comprehensive":
            if not args.base_words:
                # Use default base words
                args.base_words = generator.common_words + generator.common_names
            wordlist_iter = generator.generate_comprehensive_wordlist(args.base_words, args.include_patterns)

        if wordlist_iter:
            # Apply prefix and suffix if provided
            if args.prefix or args.suffix:
                def apply_prefix_suffix(words):
                    for word in words:
                        yield f"{args.prefix or ''}{word}{args.suffix or ''}"
                wordlist_iter = apply_prefix_suffix(wordlist_iter)

            # Stream to disk to avoid high memory usage
            gzip_out = bool(args.gzip) or (args.output_file.endswith('.gz'))
            word_count = generator.save_wordlist_stream(wordlist_iter, args.output_file, args.max_words, gzip_output=gzip_out)
            
            end_time = time.time()
            duration = end_time - start_time
            
            print(f"\n[+] Wordlist generation completed!")
            print(f"[*] Generated: {word_count} words")
            print(f"[*] Time taken: {duration:.2f} seconds")
            print(f"[*] Rate: {word_count/duration:.0f} words/second")
        else:
            print("No action performed. Please specify a valid action.")

    except KeyboardInterrupt:
        print("\n[!] Generation interrupted by user.")
    except Exception as e:
        print(f"[!] Error during generation: {e}")
    finally:
        print("\n[LEGAL DISCLAIMER] This tool is for educational and simulated purposes only. Do not use for illegal activities.")