import random

class SocialEngineeringTool:
    def __init__(self):
        self.scenarios = {
            "pretexting": [
                "Hello, I'm calling from your bank's fraud department. We've detected a suspicious transaction on your account. Can you please verify your account details?",
                "Hi, this is IT support. We're performing an urgent system upgrade and need your login credentials to ensure your access isn't interrupted.",
                "Good morning, I'm conducting a quick survey for [Company Name] about customer satisfaction. Could you spare a few minutes to answer some questions, starting with your full name and date of birth?"
            ],
            "baiting": [
                "Found a USB drive labeled 'Confidential Company Data - Q4 Report' in the parking lot. Wonder what's on it?",
                "Free Wi-Fi available! Connect to 'Free_Public_WiFi' for unlimited internet access. No password needed!",
                "Click here to claim your free gift card worth $500! Limited time offer!"
            ],
            "phishing_voice": [
                "This is an automated call from the IRS. We have filed a lawsuit against you. To avoid immediate arrest, please press 1 to speak with a representative.",
                "Your Amazon account has been compromised. To secure your account, please call our support line at 1-800-XXX-XXXX and provide your account details.",
                "Congratulations! You've won a free vacation. To claim your prize, please provide your credit card information for a small processing fee."
            ]
        }

    def generate_scenario(self, scenario_type):
        if scenario_type in self.scenarios:
            return random.choice(self.scenarios[scenario_type])
        else:
            return "Invalid scenario type. Choose from: pretexting, baiting, phishing_voice."

    def print_all_scenarios(self):
        for scenario_type, scenarios_list in self.scenarios.items():
            print(f"\n--- {scenario_type.replace('_', ' ').title()} Scenarios ---")
            for i, scenario in enumerate(scenarios_list):
                print(f"{i+1}. {scenario}")

if __name__ == "__main__":
    tool = SocialEngineeringTool()

    print("\n--- Generating a random pretexting scenario ---")
    print(tool.generate_scenario("pretexting"))

    print("\n--- Generating a random baiting scenario ---")
    print(tool.generate_scenario("baiting"))

    print("\n--- Generating a random phishing voice scenario ---")
    print(tool.generate_scenario("phishing_voice"))

    print("\n--- All available scenarios ---")
    tool.print_all_scenarios()