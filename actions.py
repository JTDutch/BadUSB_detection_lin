import logging
import os
import subprocess
from datetime import datetime

# Setup logging
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/detections.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def log_event(device_info, keystrokes_per_second, typed=""):
    message = (
        f"SUSPICIOUS HID DETECTED | "
        f"Device: {device_info} | "
        f"Speed: {keystrokes_per_second:.1f} keys/sec | "
        f"Typed: {typed}"
    )
    logging.warning(message)
    print(f"[LOG] {message}")

def lock_computer():
    print("[ACTION] Locking computer...")
    try:
        subprocess.run(["loginctl", "lock-session"], check=True)
    except Exception:
        # Fallback options
        try:
            subprocess.run(["xdg-screensaver", "lock"])
        except Exception:
            subprocess.run(["xlock"])

def trigger_alert(device_info, keystrokes_per_second, typed=""):
    print(f"\n{'='*60}")
    print(f"[ALERT] ⚠️  SUSPICIOUS USB HID DEVICE DETECTED!")
    print(f"[ALERT] Device:  {device_info}")
    print(f"[ALERT] Speed:   {keystrokes_per_second:.1f} keys/sec")
    print(f"[ALERT] Typed:   {typed}")
    print(f"[ALERT] Time:    {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")
    log_event(device_info, keystrokes_per_second, typed)
    lock_computer()
