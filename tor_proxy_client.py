import requests

def make_tor_request(url):
    """
    Makes an HTTP GET request through the Tor network.
    Requires Tor to be running and accessible on localhost:9050 (SocksPort).
    """
    session = requests.session()
    session.proxies = {
        'http': 'socks5h://localhost:9050',
        'https': 'socks5h://localhost:9050'
    }
    try:
        response = session.get(url)
        print(f"[+] Request to {url} successful via Tor.")
        print(f"[+] Status Code: {response.status_code}")
        print(f"[+] Response Length: {len(response.text)} bytes")
        # print(f"[+] Response Content (first 200 chars):\n{response.text[:200]}...")
    except requests.exceptions.RequestException as e:
        print(f"[-] Error making request through Tor: {e}")
        print("[*] Ensure Tor is running and accessible on localhost:9050.")

if __name__ == "__main__":
    print("----------------------------------------------------")
    print("  TOR PROXY CLIENT - FOR EDUCATIONAL USE ONLY     ")
    print("----------------------------------------------------")
    print("Disclaimer: This tool is intended for ethical hacking and security testing purposes only.")
    print("Unauthorized use against any system is illegal and punishable by law.")
    print("The developer is not responsible for any misuse or damage caused by this software.")
    print("----------------------------------------------------\n")

    target_url = input("Enter target URL (e.g., http://httpbin.org/ip to check your IP): ")
    if target_url:
        make_tor_request(target_url)
    else:
        print("[-] No URL provided. Exiting.")

    print("\n----------------------------------------------------")
    print("  OPERATION COMPLETE. PROCEED WITH CAUTION.       ")
    print("----------------------------------------------------")