import random
import string
from datetime import datetime, timedelta

def generate_fake_kyc_data(country="US"):
    """
    Generates fake data that could be used to simulate KYC/KYB bypass attempts.
    This is a conceptual tool for demonstrating the *idea* of data generation for bypass.

    WARNING: This tool is intended for ethical hacking and educational purposes only.
    Using fake identities for illegal activities is strictly prohibited and unlawful.
    """

    data = {
        "name": {
            "first": "",
            "last": ""
        },
        "dob": "",
        "address": {
            "street": "",
            "city": "",
            "state": "",
            "zip": "",
            "country": country
        },
        "id_number": "",
        "issue_date": "",
        "expiry_date": "",
        "email": "",
        "phone": "",
        "ssn": "", # For US
        "company_name": "", # For KYB
        "company_reg_number": "" # For KYB
    }

    # Generate Name
    first_names = ["John", "Jane", "Alex", "Sarah", "Michael", "Emily"]
    last_names = ["Doe", "Smith", "Johnson", "Williams", "Brown", "Jones"]
    data["name"]["first"] = random.choice(first_names)
    data["name"]["last"] = random.choice(last_names)

    # Generate DOB (18-65 years old)
    today = datetime.now()
    min_dob = today - timedelta(days=365 * 65)
    max_dob = today - timedelta(days=365 * 18)
    random_dob = min_dob + (max_dob - min_dob) * random.random()
    data["dob"] = random_dob.strftime("%Y-%m-%d")

    # Generate Address
    street_names = ["Main St", "Oak Ave", "Pine Ln", "Elm Rd", "Maple Dr"]
    cities = ["Springfield", "Fairview", "Rivertown", "Lakeside", "Centerville"]
    states = ["CA", "NY", "TX", "FL", "IL"]
    zip_codes = ["90210", "10001", "75001", "33101", "60601"]

    data["address"]["street"] = f"{random.randint(100, 999)} {random.choice(street_names)}"
    data["address"]["city"] = random.choice(cities)
    data["address"]["state"] = random.choice(states)
    data["address"]["zip"] = random.choice(zip_codes)

    # Generate ID Number (e.g., driver's license or passport-like)
    data["id_number"] = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))

    # Generate Issue and Expiry Dates
    issue_date = today - timedelta(days=random.randint(365, 365*5)) # 1-5 years ago
    expiry_date = issue_date + timedelta(days=365 * random.randint(5, 10)) # Valid for 5-10 years
    data["issue_date"] = issue_date.strftime("%Y-%m-%d")
    data["expiry_date"] = expiry_date.strftime("%Y-%m-%d")

    # Generate Email and Phone
    data["email"] = f"{data['name']['first'].lower()}.{data['name']['last'].lower()}@{random.choice(['example.com', 'mail.net', 'proton.me'])}"
    data["phone"] = f"+1-{random.randint(200,999)}-{random.randint(200,999)}-{random.randint(1000,9999)}"

    # Generate SSN (US format)
    if country == "US":
        data["ssn"] = f"{random.randint(100,999)}-{random.randint(10,99)}-{random.randint(1000,9999)}"

    # Generate Company Data for KYB
    company_suffixes = ["Corp", "Inc", "LLC", "Ltd"]
    data["company_name"] = f"{data['name']['last']} {random.choice(company_suffixes)}"
    data["company_reg_number"] = ''.join(random.choices(string.digits, k=8))

    return data

if __name__ == "__main__":
    print("\n--- Generating Fake KYC Data (US) ---")
    fake_kyc = generate_fake_kyc_data()
    for key, value in fake_kyc.items():
        if isinstance(value, dict):
            print(f"{key.replace('_', ' ').title()}:")
            for sub_key, sub_value in value.items():
                print(f"  {sub_key.replace('_', ' ').title()}: {sub_value}")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")

    print("\n--- Generating Another Fake KYC Data (US) ---")
    fake_kyc_2 = generate_fake_kyc_data()
    for key, value in fake_kyc_2.items():
        if isinstance(value, dict):
            print(f"{key.replace('_', ' ').title()}:")
            for sub_key, sub_value in value.items():
                print(f"  {sub_key.replace('_', ' ').title()}: {sub_value}")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")