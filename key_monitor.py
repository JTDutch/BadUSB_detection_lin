import time
import threading
from collections import deque
from actions import trigger_alert

KEYSTROKE_WINDOW = 5
TIME_THRESHOLD = 0.15  # seconds - impossible for humans
MONITOR_DURATION = 60  # seconds

class KeystrokeMonitor:
    def __init__(self, device_info, device_path):
        self.device_info = device_info
        self.device_path = device_path
        self.keystroke_times = deque(maxlen=KEYSTROKE_WINDOW)
        self.keystroke_log = []
        self.triggered = False
        self.active = True

        threading.Timer(MONITOR_DURATION, self.stop).start()
        print(f"[MONITOR] Started 60 second monitoring for: {device_info} ({device_path})")

        # Start reading events in background thread
        threading.Thread(target=self._read_events, daemon=True).start()

    def _read_events(self):
        try:
            import evdev
            device = evdev.InputDevice(self.device_path)
            print(f"[MONITOR] Listening on {self.device_path}")

            for event in device.read_loop():
                if not self.active:
                    break
                if event.type == evdev.ecodes.EV_KEY:
                    key_event = evdev.categorize(event)
                    # Only on key down
                    if key_event.keystate == evdev.events.KeyEvent.key_down:
                        self._on_keystroke(key_event.keycode)

        except Exception as e:
            print(f"[MONITOR] Error reading device: {e}")

    def _on_keystroke(self, key=None):
        if not self.active or self.triggered:
            return

        now = time.time()
        self.keystroke_times.append(now)

        if key:
            self.keystroke_log.append(str(key))

        if len(self.keystroke_times) == KEYSTROKE_WINDOW:
            window = self.keystroke_times[-1] - self.keystroke_times[0]
            keys_per_sec = KEYSTROKE_WINDOW / window if window > 0 else 9999

            if window < TIME_THRESHOLD:
                self.triggered = True
                print(f"[ALERT] SUSPICIOUS! {KEYSTROKE_WINDOW} keystrokes in {window:.3f}s ({keys_per_sec:.1f} keys/sec)")
                # Wait 2 seconds to collect more keystrokes before locking
                threading.Timer(2.0, self._do_alert, args=[keys_per_sec]).start()

    def _do_alert(self, keys_per_sec):
        typed = ' '.join(self.keystroke_log)
        trigger_alert(self.device_info, keys_per_sec, typed)
        self.stop()

    def stop(self):
        if self.active:
            self.active = False
            print(f"[MONITOR] Stopped monitoring for: {self.device_info}")
