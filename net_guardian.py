import os
import sys
import time
import datetime
import threading
import logging
import argparse
import random

# Attempt to import Netmiko, but handle failure gracefully for the Demo
try:
    from netmiko import ConnectHandler
    NETMIKO_AVAILABLE = True
except ImportError:
    NETMIKO_AVAILABLE = False

# --- CONFIGURATION ---
BACKUP_DIR = "backups"
LOG_DIR = "logs"

# Ensure directories exist
os.makedirs(BACKUP_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# --- LOGGING SETUP ---
logging.basicConfig(
    filename=os.path.join(LOG_DIR, f"automation_{datetime.date.today()}.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
console = logging.StreamHandler()
console.setLevel(logging.INFO)
logging.getLogger().addHandler(console)


class MockConnectHandler:
    """
    Simulates a Netmiko connection for demonstration/testing purposes.
    This allows the script to run without real hardware.
    """
    def __init__(self, **device_params):
        self.host = device_params.get('host')
        self.hostname = f"Router-{self.host.split('.')[-1]}"
        self.is_compliant = random.choice([True, False])

    def send_command(self, command):
        time.sleep(1) # Simulate network latency
        if "show run" in command:
            # Simulate a Cisco IOS configuration
            config = f"""
!
version 16.6
service timestamps debug datetime msec
service timestamps log datetime msec
hostname {self.hostname}
!
interface GigabitEthernet0/0
 ip address 192.168.1.{random.randint(10, 200)} 255.255.255.0
 duplex auto
 speed auto
!
"""
            # Randomly inject security flaw (Telnet enabled)
            if not self.is_compliant:
                config += "line vty 0 4\n transport input telnet\n"
            else:
                config += "line vty 0 4\n transport input ssh\n"
            
            return config
        return ""

    def disconnect(self):
        return

def get_inventory(is_demo=False):
    """
    Returns a list of devices to manage.
    In a real app, this would read from a CSV or Database.
    """
    if is_demo:
        return [
            {'device_type': 'cisco_ios', 'host': '192.168.1.10', 'username': 'admin', 'password': 'password'},
            {'device_type': 'cisco_ios', 'host': '192.168.1.11', 'username': 'admin', 'password': 'password'},
            {'device_type': 'cisco_ios', 'host': '192.168.1.12', 'username': 'admin', 'password': 'password'},
            {'device_type': 'cisco_ios', 'host': '192.168.1.13', 'username': 'admin', 'password': 'password'},
        ]
    else:
        # TODO: Implement CSV reading here for real deployment
        logging.error("Real inventory source not implemented in this snippet. Use --demo")
        return []

def process_device(device, is_demo=False):
    """
    Connects to a single device, backs up config, and audits security.
    """
    ip = device['host']
    logging.info(f"[{ip}] Starting processing...")

    try:
        # Select Driver
        if is_demo:
            net_connect = MockConnectHandler(**device)
        else:
            if not NETMIKO_AVAILABLE:
                raise ImportError("Netmiko library not found. Install it or use --demo.")
            net_connect = ConnectHandler(**device)

        # 1. Backup Configuration
        logging.info(f"[{ip}] Fetching running configuration...")
        output = net_connect.send_command("show running-config")
        
        # Save to file
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"{BACKUP_DIR}/{ip}_{timestamp}.cfg"
        
        with open(filename, "w") as f:
            f.write(output)
        
        logging.info(f"[{ip}] Backup saved to {filename}")

        # 2. Security Audit
        audit_device(ip, output)

        net_connect.disconnect()
        logging.info(f"[{ip}] Finished successfully.")

    except Exception as e:
        logging.error(f"[{ip}] Failed: {str(e)}")

def audit_device(ip, config_text):
    """
    Analyzes configuration text for security risks.
    """
    issues = []
    
    # Check 1: Transport Input
    if "transport input telnet" in config_text:
        issues.append("CRITICAL: Telnet is enabled on VTY lines.")
    
    # Check 2: Password Encryption (Mock check)
    if "service password-encryption" not in config_text:
        issues.append("WARNING: Password encryption service not found.")

    if issues:
        logging.warning(f"[{ip}] SECURITY AUDIT FAILED:")
        for issue in issues:
            logging.warning(f"[{ip}]  - {issue}")
    else:
        logging.info(f"[{ip}] Security Audit Passed.")

def main():
    parser = argparse.ArgumentParser(description="NetGuardian Automation Tool")
    parser.add_argument("--demo", action="store_true", help="Run in demo mode with mock devices")
    args = parser.parse_args()

    logging.info("--- Starting NetGuardian-Auto ---")
    
    devices = get_inventory(is_demo=args.demo)
    
    if not devices:
        logging.warning("No devices found in inventory.")
        return

    # Threading for performance
    threads = []
    for device in devices:
        th = threading.Thread(target=process_device, args=(device, args.demo))
        threads.append(th)
        th.start()
    
    for th in threads:
        th.join()

    logging.info("--- Automation Complete ---")

if __name__ == "__main__":
    main()
