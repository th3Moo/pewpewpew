// Disclaimer: This code is for educational purposes only.
// Unauthorized access or damage to computer systems is illegal and unethical.

const net = require('net');

function scanPort(host, port, timeout = 1000) {
    return new Promise((resolve) => {
        const socket = new net.Socket();
        socket.setTimeout(timeout);

        socket.on('connect', () => {
            socket.destroy();
            resolve({ port, status: 'Open' });
        });

        socket.on('timeout', () => {
            socket.destroy();
            resolve({ port, status: 'Closed/Filtered (Timeout)' });
        });

        socket.on('error', (err) => {
            if (err.code === 'ECONNREFUSED') {
                resolve({ port, status: 'Closed/Filtered (Connection Refused)' });
            } else {
                resolve({ port, status: `Error: ${err.message}` });
            }
        });

        socket.connect(port, host);
    });
}

async function main() {
    const targetHost = process.argv[2] || 'localhost';
    const portsToScan = Array.from({ length: 1024 }, (_, i) => i + 1); // Scan ports 1-1024

    console.log(`[*] Scanning ports on ${targetHost}...`);

    for (const port of portsToScan) {
        const result = await scanPort(targetHost, port);
        if (result.status === 'Open') {
            console.log(`Port ${result.port}: ${result.status}`);
        }
    }
    console.log('[*] Scan complete.');
}

if (require.main === module) {
    main();
}