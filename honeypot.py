import asyncio
import logging
from datetime import datetime
import json
import argparse

# Configure logging to write to both a file and the console
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("honeypot.log"),
        logging.StreamHandler()
    ]
)

class HoneypotProtocol(asyncio.Protocol):
    def __init__(self, port, name):
        self.port = port
        self.name = name
        self.transport = None
        self.client_ip = None
        self.client_port = None

    def connection_made(self, transport):
        self.transport = transport
        peername = transport.get_extra_info('peername')
        if peername:
            self.client_ip, self.client_port = peername
            logging.warning(f"[{self.name}] CONNECTION ESTABLISHED - {self.client_ip}:{self.client_port} on port {self.port}")
            
            # Send a fake banner depending on the service to simulate a real server
            if self.port in (22, 2222):
                self.transport.write(b"SSH-2.0-OpenSSH_8.2p1 Ubuntu-4ubuntu0.1\r\n")
            elif self.port in (21, 2121):
                self.transport.write(b"220 (vsFTPd 3.0.3)\r\n")
            elif self.port in (23, 2323):
                self.transport.write(b"Ubuntu 20.04 LTS\r\nlogin: ")

    def data_received(self, data):
        # Log the received payload (useful for threat intelligence)
        try:
            decoded_data = data.decode('utf-8', errors='replace').strip()
        except:
            decoded_data = str(data)
            
        logging.critical(f"[{self.name}] DATA RECEIVED - {self.client_ip}:{self.client_port} - Payload: {repr(decoded_data)}")
        
        # Fake responses to interact with the attacker
        if self.port in (22, 2222):
            self.transport.write(b"Protocol mismatch.\n")
            self.transport.close()
            
        elif self.port in (21, 2121):
            if b"USER" in data.upper():
                self.transport.write(b"331 Please specify the password.\r\n")
            elif b"PASS" in data.upper():
                self.transport.write(b"530 Login incorrect.\r\n")
                self.transport.close()
            else:
                self.transport.write(b"500 Unknown command.\r\n")
                
        elif self.port in (23, 2323):
            # Simple telnet fake prompt
            if b"\r\n" in data or b"\n" in data:
                if b"admin" in data.lower() or b"root" in data.lower():
                    self.transport.write(b"Password: ")
                else:
                    self.transport.write(b"Login incorrect\r\nlogin: ")
                    
        elif self.port in (80, 8080):
            # Fake HTTP response
            response = b"HTTP/1.1 200 OK\r\nServer: Apache/2.4.41 (Ubuntu)\r\nContent-Length: 45\r\n\r\n<html><body><h1>It works!</h1></body></html>"
            self.transport.write(response)
            self.transport.close()

    def connection_lost(self, exc):
        logging.info(f"[{self.name}] CONNECTION CLOSED - {self.client_ip}:{self.client_port}")


async def start_honeypot_server(host, port, name):
    loop = asyncio.get_running_loop()
    try:
        server = await loop.create_server(
            lambda: HoneypotProtocol(port, name),
            host, port
        )
        logging.info(f"Started {name} honeypot on {host}:{port}")
        async with server:
            await server.serve_forever()
    except PermissionError:
        logging.error(f"Permission denied to bind to {port}. (Try running as Administrator, or use ports > 1024)")
    except OSError as e:
        if e.errno == 98 or e.errno == 10048: # Address already in use
            logging.error(f"Port {port} is already in use. Cannot start {name} honeypot.")
        else:
            logging.error(f"Failed to start {name} on port {port}: {e}")
    except Exception as e:
        logging.error(f"Failed to start {name} on port {port}: {e}")

async def main(host):
    # We use non-privileged ports (>1024) by default to avoid requiring Administrator privileges on Windows.
    # If you run this as Administrator, you can change these to 21, 22, 23, 80 respectively.
    services = [
        {"port": 2121, "name": "FTP"},
        {"port": 2222, "name": "SSH"},
        {"port": 2323, "name": "Telnet"},
        {"port": 8080, "name": "HTTP"}
    ]
    
    tasks = []
    for service in services:
        tasks.append(start_honeypot_server(host, service["port"], service["name"]))
        
    await asyncio.gather(*tasks)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Python Custom Honeypot")
    parser.add_argument("--host", default="0.0.0.0", help="IP address to bind the honeypot to. (Default: 0.0.0.0)")
    args = parser.parse_args()

    try:
        logging.info("Starting Python Honeypot...")
        asyncio.run(main(args.host))
    except KeyboardInterrupt:
        logging.info("Honeypot stopped by user.")
