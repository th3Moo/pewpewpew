package main

import (
	"fmt"
	"log"
	"time"

	"github.com/google/gopacket"
	"github.com/google/gopacket/pcap"
)

// Disclaimer: This code is for educational purposes only.
// Unauthorized access or damage to computer systems is illegal and unethical.

func main() {
	// Find all devices
	devices, err := pcap.FindAllDevs()
	if err != nil {
		log.Fatal(err)
	}

	// Print device information
	fmt.Println("Devices found:")
	for _, device := range devices {
		fmt.Println("Name: ", device.Name)
		fmt.Println("Description: ", device.Description)
		fmt.Println("Devices addresses:")
		for _, address := range device.Addresses {
			fmt.Println("- IP address: ", address.IP)
			fmt.Println("- Subnet mask: ", address.Netmask)
		}
		fmt.Println("")
	}

	// Open the device for capturing
	// You might need to change "\Device\NPF_{...}" to your actual device name
	// on Windows, or "eth0" / "en0" on Linux/macOS.
	// For simplicity, we'll try to open the first device found.
	if len(devices) == 0 {
		log.Fatal("No network devices found.")
	}
	
	handle, err := pcap.OpenLive(devices[0].Name, 1600, true, 30*time.Second)
	if err != nil {
		log.Fatal(err)
	}
	defer handle.Close()

	// Use the handle as a packet source to process all packets
	packetSource := gopacket.NewPacketSource(handle, handle.LinkType())
	fmt.Println("[*] Starting packet capture on", devices[0].Name)
	fmt.Println("[*] Press Ctrl+C to stop.")

	for packet := range packetSource.Packets() {
		// Process packet here
		fmt.Println(packet)
	}
}