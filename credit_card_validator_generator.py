import random

def luhn_checksum(card_number):
    """Calculates the Luhn checksum for a given card number."""
    digits = [int(d) for d in card_number if d.isdigit()]
    total = 0
    num_digits = len(digits)
    for i, digit in enumerate(digits):
        if (num_digits - i) % 2 == 0:  # Double every second digit from the right
            doubled_digit = digit * 2
            total += doubled_digit if doubled_digit < 10 else doubled_digit - 9
        else:
            total += digit
    return total % 10

def is_valid_luhn(card_number):
    """Checks if a card number is valid according to the Luhn algorithm."""
    return luhn_checksum(card_number) == 0

def get_card_type(card_number):
    """Identifies the credit card type based on its prefix."""
    if not card_number or not card_number.isdigit():
        return "Unknown"

    # Major Industry Identifier (MII) and Issuer Identification Number (IIN) ranges
    # This is a simplified list, real-world BIN databases are extensive.
    if card_number.startswith('4'):
        return "Visa"
    elif card_number.startswith('51') or card_number.startswith('52') or \
         card_number.startswith('53') or card_number.startswith('54') or \
         card_number.startswith('55'):
        return "Mastercard"
    elif card_number.startswith('34') or card_number.startswith('37'):
        return "American Express"
    elif card_number.startswith('6011') or card_number.startswith('65') or \
         card_number.startswith('644') or card_number.startswith('645') or \
         card_number.startswith('646'):
        return "Discover"
    elif card_number.startswith('3528') or card_number.startswith('3589'):
        return "JCB"
    elif card_number.startswith('30') or card_number.startswith('36') or \
         card_number.startswith('38') or card_number.startswith('39'):
        return "Diners Club"
    else:
        return "Unknown"

def generate_credit_card(prefix, length):
    """Generates a credit card number with a given prefix and length."""
    if not all(d.isdigit() for d in prefix):
        raise ValueError("Prefix must contain only digits.")
    if not (13 <= length <= 19):
        raise ValueError("Card length must be between 13 and 19 digits.")

    while True:
        generated_number = prefix
        for _ in range(length - len(prefix) - 1):
            generated_number += str(random.randint(0, 9))

        # Calculate the last digit (checksum) using the Luhn algorithm
        # We need to append a placeholder (0) and then calculate the correct checksum
        temp_number = generated_number + '0'
        checksum = luhn_checksum(temp_number)
        last_digit = (10 - checksum) % 10
        final_card_number = generated_number + str(last_digit)

        if is_valid_luhn(final_card_number):
            return final_card_number

def generate_bulk_credit_cards(prefix, length, count):
    """Generates a specified count of valid credit card numbers."""
    if not isinstance(count, int) or count <= 0:
        raise ValueError("Count must be a positive integer.")

    print(f"\n[*] Generating {count} credit card numbers with prefix '{prefix}' and length {length}...")
    generated_cards = []
    for i in range(count):
        card = generate_credit_card(prefix, length)
        generated_cards.append(card)
        if (i + 1) % 100 == 0: # Print progress every 100 cards
            print(f"    - Generated {i + 1}/{count} cards...")
    print("[+] Generation complete.")
    return generated_cards

if __name__ == "__main__":
    print("--- Credit Card Validator & Generator ---")

    while True:
        print("\nSelect an option:")
        print("1. Validate a credit card number")
        print("2. Generate a single credit card number")
        print("3. Generate multiple credit card numbers")
        print("4. Exit")

        choice = input("Enter your choice (1-4): ")

        if choice == '1':
            test_card = input("Enter a credit card number to validate: ").replace(" ", "")
            if test_card.isdigit():
                if is_valid_luhn(test_card):
                    card_type = get_card_type(test_card)
                    print(f"[*] {test_card} is a valid Luhn number. Type: {card_type}")
                else:
                    print(f"[-] {test_card} is NOT a valid Luhn number.")
            else:
                print("[-] Invalid input. Please enter digits only.")

        elif choice == '2':
            try:
                gen_prefix = input("Enter card prefix (e.g., '4' for Visa, '5' for Mastercard): ")
                gen_length = int(input("Enter desired card length (13-19): "))
                generated_card = generate_credit_card(gen_prefix, gen_length)
                card_type = get_card_type(generated_card)
                print(f"[*] Generated Card: {generated_card} (Type: {card_type})")
            except ValueError as e:
                print(f"[-] Error: {e}")

        elif choice == '3':
            try:
                gen_prefix = input("Enter card prefix (e.g., '4' for Visa, '5'): ")
                gen_length = int(input("Enter desired card length (13-19): "))
                num_to_generate = int(input("Enter number of cards to generate: "))
                bulk_cards = generate_bulk_credit_cards(gen_prefix, gen_length, num_to_generate)
                for i, card in enumerate(bulk_cards):
                    card_type = get_card_type(card)
                    print(f"    {i+1}. {card} (Type: {card_type})")
            except ValueError as e:
                print(f"[-] Error: {e}")

        elif choice == '4':
            print("Exiting.")
            break

        else:
            print("Invalid choice. Please enter a number between 1 and 4.")

# WARNING: This script is for educational and ethical hacking purposes only. 
# Misuse of this tool for illegal activities, such as fraud or identity theft, is strictly prohibited and may result in severe legal consequences.
# The developer is not responsible for any misuse or damage caused by this script.