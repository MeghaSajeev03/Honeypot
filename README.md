# Custom Python Honeypot

This is a lightweight, customizable Python honeypot designed to attract and log malicious traffic. It is a great educational tool for learning about threat intelligence, malware capture, and cybersecurity monitoring.

## Features
- **Multi-protocol support**: Simulates SSH, FTP, Telnet, and HTTP services.
- **Asynchronous**: Built using Python's `asyncio` to handle multiple connections efficiently.
- **Detailed Logging**: Logs connection attempts (IP, Port) and the payload data sent by attackers to `honeypot.log`.
- **Fake Interaction**: Provides simple banner grabbing responses and fake interactive prompts (e.g., asking for a password) to keep automated scanners and attackers engaged.

## Requirements
- Python 3.7+ (built-in standard libraries are used, no third-party dependencies required).

## Usage

1. Open your terminal or Command Prompt.
2. Navigate to the project directory:
   ```cmd
   cd C:\Users\ACER\.gemini\antigravity\scratch\honeypot
   ```
3. Run the honeypot:
   ```cmd
   python honeypot.py
   ```

### Command Line Arguments
- `--host`: Specify the IP address to bind to (Default: `0.0.0.0` - all interfaces).

Example:
```cmd
python honeypot.py --host 127.0.0.1
```

## How to Test It

While the honeypot is running, you can test it by connecting to its ports from another terminal window (or another machine).

**Test HTTP (Port 8080)**
Open a browser and navigate to `http://localhost:8080` or use `curl`:
```cmd
curl http://localhost:8080
```

**Test FTP (Port 2121)**
Use the Windows built-in `ftp` client:
```cmd
ftp localhost 2121
```

**Test SSH (Port 2222)**
If you have an SSH client installed:
```cmd
ssh root@localhost -p 2222
```

**Test Telnet (Port 2323)**
If you have telnet enabled:
```cmd
telnet localhost 2323
```

## Analyzing the Logs
All interactions are recorded in `honeypot.log`. You can review this file to see:
- When a connection was made.
- The IP address of the attacker.
- The commands or payloads they attempted to send.

## Next Steps / Extending the Honeypot
- **Low Ports**: To run on standard ports (21, 22, 23, 80), you will need to edit `honeypot.py` and change the port numbers in the `services` array. Note: Running on ports < 1024 requires Administrator privileges on Windows.
- **Advanced Emulation**: You can enhance the `data_received` function to provide more realistic fake file systems or complex responses for specific exploits.
- **Alerting**: Add logic to send an email or a webbook (e.g., Slack/Discord) when a new connection is detected.
