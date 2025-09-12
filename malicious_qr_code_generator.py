import qrcode

def generate_malicious_qr_code(data, filename="malicious_qr.png"):
    """
    Generates a QR code that, when scanned, directs users to a specified malicious URL
    or triggers a specific action (e.g., downloading malware).

    WARNING: This tool is intended for ethical hacking and educational purposes only.
    Using it for illegal activities is strictly prohibited and may result in severe legal consequences.
    """
    try:
        img = qrcode.make(data)
        img.save(filename)
        print(f"Malicious QR code generated and saved as {filename}")
    except Exception as e:
        print(f"Error generating QR code: {e}")

if __name__ == "__main__":
    # Example of a malicious data payload (e.g., a phishing URL)
    malicious_url = "https://evil-phishing-site.com/login?session_id=12345"
    generate_malicious_qr_code(malicious_url)

    # Another example: a link to download a fake update (could be malware)
    malware_download_link = "https://malware-server.net/update.exe"
    generate_malicious_qr_code(malware_download_link, "fake_update_qr.png")

    # Example of a social engineering trick: pre-filled SMS
    # This could be used to send a message to a premium rate number or a phishing number
    sms_payload = "SMSTO:+1234567890:URGENT: Your account has been compromised. Click here to verify: http://tinyurl.com/fakebank"
    generate_malicious_qr_code(sms_payload, "sms_scam_qr.png")

    # Example of a Wi-Fi credential theft (for open Wi-Fi networks)
    # This could be used to trick users into connecting to a rogue access point
    wifi_payload = "WIFI:S:FreePublicWiFi;T:WPA;P:password123;;"
    generate_malicious_qr_code(wifi_payload, "wifi_theft_qr.png")