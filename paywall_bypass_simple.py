import requests
from bs4 import BeautifulSoup

def bypass_simple_paywall(url, user_agent=None, referer=None):
    """
    Attempts to bypass simple paywalls by modifying HTTP headers.
    Some websites check the User-Agent or Referer headers to restrict content.

    WARNING: This tool is intended for ethical hacking and educational purposes only.
    Bypassing paywalls without authorization may be illegal and unethical.
    """
    headers = {
        'User-Agent': user_agent if user_agent else 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }

    if referer:
        headers['Referer'] = referer

    try:
        print(f"Attempting to bypass paywall for: {url}")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # Raise an exception for HTTP errors

        soup = BeautifulSoup(response.text, 'html.parser')
        # This is a very basic attempt. Real paywalls are more complex.
        # You might need to look for specific div IDs, classes, or JavaScript manipulations.
        # For demonstration, we'll just print the title and a snippet of the body.
        title = soup.title.string if soup.title else "No Title Found"
        body_snippet = soup.find('body').get_text(separator=' ', strip=True)[:500] + "..." if soup.find('body') else "No body content found."

        print(f"\n--- Content from {url} ---")
        print(f"Title: {title}")
        print(f"Body Snippet: {body_snippet}")
        print("-------------------------")

    except requests.exceptions.RequestException as e:
        print(f"Error accessing {url}: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # Example usage: Try to access a hypothetical paywalled article
    # This will likely NOT work on real, robust paywalls, but demonstrates the concept.
    print("\n--- Attempting with default headers ---")
    bypass_simple_paywall("http://example.com/premium-article")

    # Example with a common bypass User-Agent (Googlebot)
    print("\n--- Attempting with Googlebot User-Agent ---")
    bypass_simple_paywall("http://example.com/premium-article", user_agent="Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)")

    # Example with a specific Referer header (e.g., from a search engine)
    print("\n--- Attempting with Google Referer ---")
    bypass_simple_paywall("http://example.com/premium-article", referer="https://www.google.com/")

    # Example with a combination
    print("\n--- Attempting with combined headers ---")
    bypass_simple_paywall("http://example.com/premium-article", user_agent="Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)", referer="https://t.co/")