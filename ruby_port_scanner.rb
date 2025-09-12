# Disclaimer: This code is for educational purposes only.
# Unauthorized access or damage to computer systems is illegal and unethical.

require 'socket'

def scan_port(host, port, timeout = 1)
  begin
    sock = Socket.tcp(host, port, connect_timeout: timeout)
    sock.close
    return "Open"
  rescue Errno::ECONNREFUSED
    return "Closed"
  rescue Errno::ETIMEDOUT
    return "Filtered (Timeout)"
  rescue => e
    return "Error: #{e.message}"
  end
end

def main
  target_host = ARGV[0] || 'localhost'
  ports_to_scan = (1..1024).to_a # Scan common ports

  puts "[*] Scanning ports on #{target_host}..."

  ports_to_scan.each do |port|
    status = scan_port(target_host, port)
    if status == "Open"
      puts "Port #{port}: #{status}"
    end
  end
  puts "[*] Scan complete."
end

main if __FILE__ == $0