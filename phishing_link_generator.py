import urllib.parse

def generate_phishing_link(base_url, legitimate_url, parameters=None):
    """Generates a deceptive phishing link."""
    # Encode the legitimate URL to be embedded as a parameter
    encoded_legitimate_url = urllib.parse.quote_plus(legitimate_url)

    # Construct the deceptive part of the URL
    # This often involves using a legitimate-looking domain with a long subdomain
    # or path that contains the real URL, hoping the user only sees the beginning.
    deceptive_path = f"/redirect?url={encoded_legitimate_url}"

    # Combine base URL with deceptive path
    phishing_link = f"{base_url}{deceptive_path}"

    # Add additional parameters if provided
    if parameters:
        query_string = urllib.parse.urlencode(parameters)
        phishing_link = f"{phishing_link}&{query_string}"

    return phishing_link

if __name__ == "__main__":
    print("\n--- Phishing Link Generator ---")
    print("WARNING: This tool generates deceptive links for demonstration purposes only.")
    print("Do NOT use this for any illegal or unethical activities.")
    print("-------------------------------")

    # Example Usage:
    # A common technique is to use a legitimate-looking domain (e.g., google.com.malicious.com)
    # or to embed the real URL deep within the path.

    base_url_example = "http://login.paypal.com.malicious-site.com" # Deceptive domain
    legitimate_url_example = "https://www.paypal.com/signin"

    # Another example: using a legitimate domain with a deceptive path
    # base_url_example = "https://www.legitimate-site.com"
    # legitimate_url_example = "https://www.bankofamerica.com/onlinebanking/sign-in.html"

    # Parameters to make the link more convincing (e.g., pre-filled username)
    params = {"username": "victim@example.com", "session_id": "12345"}

    generated_link = generate_phishing_link(
        base_url=base_url_example,
        legitimate_url=legitimate_url_example,
        parameters=params
    )

    print(f"Generated Phishing Link: {generated_link}")
    print("\nHow it works: The link appears to be from 'login.paypal.com' but the actual domain is 'malicious-site.com'.")
    print("The legitimate PayPal URL is embedded as a parameter, which might be overlooked by the victim.")