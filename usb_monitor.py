import threading
import time
import subprocess
import os
import glob

known_devices = set()
active_monitors = {}

def get_input_devices():
    """Get all keyboard input devices from /dev/input"""
    devices = {}
    try:
        import evdev
        for path in evdev.list_devices():
            try:
                device = evdev.InputDevice(path)
                caps = device.capabilities()
                # Check if device has keyboard capabilities (EV_KEY with letter keys)
                if evdev.ecodes.EV_KEY in caps:
                    keys = caps[evdev.ecodes.EV_KEY]
                    # Must have standard letter keys to be a keyboard
                    if evdev.ecodes.KEY_A in keys and evdev.ecodes.KEY_Z in keys:
                        devices[path] = device.name
            except Exception:
                pass
    except Exception as e:
        print(f"[USB] Error listing devices: {e}")
    return devices

def start_monitoring_device(device_path, device_name):
    from key_monitor import KeystrokeMonitor
    print(f"[USB] New keyboard detected: {device_name} ({device_path})")
    monitor = KeystrokeMonitor(device_name, device_path)
    active_monitors[device_path] = monitor

def poll_for_new_devices():
    global known_devices

    print("[USB] Initializing known devices...")
    time.sleep(2)
    current = get_input_devices()
    known_devices = set(current.keys())
    print(f"[USB] Found {len(known_devices)} existing keyboard(s) - these are trusted:")
    for path, name in current.items():
        print(f"       - {name} ({path})")
    print("[USB] Waiting for new devices...")

    while True:
        time.sleep(1)
        current = get_input_devices()
        current_paths = set(current.keys())

        new_devices = current_paths - known_devices
        for device_path in new_devices:
            device_name = current.get(device_path, "Unknown Device")
            known_devices.add(device_path)
            threading.Thread(
                target=start_monitoring_device,
                args=(device_path, device_name),
                daemon=True
            ).start()

def start_usb_monitor():
    thread = threading.Thread(target=poll_for_new_devices, daemon=True)
    thread.start()
    return thread
