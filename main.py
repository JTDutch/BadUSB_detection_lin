import time
import sys
import os
from usb_monitor import start_usb_monitor

def print_banner():
    print("=" * 60)
    print("  HID THREAT DETECTION TOOL - LINUX")
    print("  Monitors for malicious USB keyboard devices")
    print("=" * 60)
    print()
    print("[*] Detection rules:")
    print("    - Monitors all newly connected HID keyboards")
    print("    - 60 second monitoring window per device")
    print("    - Triggers if 5 keystrokes occur in under 0.15 seconds")
    print()
    print("[*] On detection:")
    print("    - Computer will be locked")
    print("    - Alert printed to terminal")
    print("    - Event logged to logs/detections.log")
    print()
    print("[*] Starting monitor... (Press Ctrl+C to stop)")
    print("=" * 60)
    print()

def main():
    # Check for root
    if os.geteuid() != 0:
        print("[ERROR] This tool requires root privileges!")
        print("        Please run with: sudo python3 main.py")
        sys.exit(1)

    print_banner()
    start_usb_monitor()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[*] Detection tool stopped.")
        sys.exit(0)

if __name__ == "__main__":
    main()
