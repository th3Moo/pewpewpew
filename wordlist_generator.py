import itertools

def generate_wordlist(names=None, dates=None, keywords=None, special_chars=None, min_len=6, max_len=12):
    """
    Generates a wordlist based on provided names, dates, keywords, and special characters.
    Combines these elements in various permutations and combinations.
    """
    wordlist = set()

    # Combine all provided elements
    elements = []
    if names: elements.extend(names)
    if dates: elements.extend(dates)
    if keywords: elements.extend(keywords)
    if special_chars: elements.extend(special_chars)

    # Generate permutations and combinations
    for i in range(1, len(elements) + 1):
        for subset in itertools.permutations(elements, i):
            word = "".join(str(s) for s in subset)
            if min_len <= len(word) <= max_len:
                wordlist.add(word)

    # Add variations (e.g., capitalize, add numbers)
    initial_words = list(wordlist)
    for word in initial_words:
        # Capitalize first letter
        if word and len(word) >= min_len:
            wordlist.add(word[0].upper() + word[1:])
        
        # Add common year suffixes
        for year in ["2023", "2024", "1990", "2000"]:
            if len(word + year) <= max_len:
                wordlist.add(word + year)

        # Add common numbers
        for num in ["123", "456", "789"]:
            if len(word + num) <= max_len:
                wordlist.add(word + num)

    return sorted(list(wordlist))

if __name__ == "__main__":
    print("----------------------------------------------------")
    print("  WORDLIST GENERATOR - FOR EDUCATIONAL USE ONLY   ")
    print("----------------------------------------------------")
    print("Disclaimer: This tool is intended for ethical hacking and security testing purposes only.")
    print("Unauthorized use against any system is illegal and punishable by law.")
    print("The developer is not responsible for any misuse or damage caused by this software.")
    print("----------------------------------------------------\n")

    # Example Usage:
    target_names = ["john", "doe", "admin"]
    target_dates = ["0101", "1225", "1990", "2000"]
    target_keywords = ["password", "secret", "company"]
    target_special_chars = ["!", "@", "#", "$"]

    print("Generating wordlist with example data...")
    generated_words = generate_wordlist(
        names=target_names,
        dates=target_dates,
        keywords=target_keywords,
        special_chars=target_special_chars,
        min_len=6,
        max_len=15
    )

    print(f"\nGenerated {len(generated_words)} words. Sample (first 20):")
    for i, word in enumerate(generated_words[:20]):
        print(f"- {word}")

    # You can save the wordlist to a file
    # with open("custom_wordlist.txt", "w") as f:
    #     for word in generated_words:
    #         f.write(word + "\n")
    # print("\nWordlist saved to custom_wordlist.txt")

    print("\n----------------------------------------------------")
    print("  GENERATION COMPLETE. PROCEED WITH CAUTION.      ")
    print("----------------------------------------------------")