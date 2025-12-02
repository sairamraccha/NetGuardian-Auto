NetGuardian-Auto 🛡️

NetGuardian-Auto is a Python-based network automation tool designed to manage multi-vendor network environments. It handles automated configuration backups and performs security compliance audits on network devices.

 Features:

Automated Backups: Connects to devices and saves running configurations with timestamps.

Security Audit: Parses configurations to ensure security best practices (e.g., SSH enabled, Telnet disabled).

Multi-Vendor Support: Designed for Cisco IOS (extensible to Juniper/Arista).

Concurrency: Uses multi-threading to handle multiple devices simultaneously.

Demo Mode: Includes a built-in mock engine to demonstrate functionality without physical hardware.

🛠️ Installation

Clone the repository:

git clone [https://github.com/yourusername/NetGuardian-Auto.git](https://github.com/yourusername/NetGuardian-Auto.git)
cd NetGuardian-Auto


Install dependencies:

pip install netmiko colorama


💻 Usage

To run the automation in Demo Mode (simulated devices):

python net_guardian.py --demo


To run against Real Devices (requires inventory.csv):

python net_guardian.py


📂 Project Structure

net_guardian.py: Main logic, threading, and reporting.

backups/: Directory where configuration files are saved.

logs/: Execution logs for troubleshooting.

🔍 Code Highlights

The script utilizes the Factory Pattern to switch between Real and Mock network drivers, ensuring that the business logic (backups/auditing) remains consistent regardless of the underlying infrastructure.

📄 License

This project is licensed under the MIT License - see the LICENSE file for details.
