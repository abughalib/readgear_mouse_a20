import hid
import time
import sys

VENDOR_ID = 0x18f8
PRODUCT_ID = 0x0fc0

# --- PAYLOADS ---
# 1. Map DPI+ (0x06) to Middle Click (0x02)
CMD_ACTIVATE = [0x07, 0x10, 0x08, 0x02, 0x00, 0x00, 0x00, 0x00]

# 2. Reset DPI+ (0x06) to Default DPI Loop (0x06)
CMD_RESET    = [0x07, 0x10, 0x08, 0x06, 0x00, 0x00, 0x00, 0x00]

def send_command(name, payload):
    """Helper to open device, send one command, and close."""
    target_path = None
    # Find Interface 1
    for d in hid.enumerate(VENDOR_ID, PRODUCT_ID):
        if d['interface_number'] == 1:
            target_path = d['path']
            break
            
    if not target_path:
        print(f"Error: Device not found while trying to {name}. (Sudo?)")
        return

    try:
        h = hid.device()
        h.open_path(target_path)
        h.send_feature_report(payload)
        h.close()
        print(f"[{name}] -> Command Sent.")
    except Exception as e:
        print(f"Error sending {name}: {e}")

# --- MAIN LOOP ---
if __name__ == "__main__":
    print("--- RedGear Mouse Interceptor ---")
    
    # 1. RUN ON START
    send_command("ACTIVATE (DPI+ -> Middle)", CMD_ACTIVATE)
    
    print("\n>>> Mapping is ACTIVE.")
    print(">>> Press CTRL+C to Reset and Exit.\n")

    try:
        # 2. WAIT FOREVER
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        # 3. RUN ON EXIT
        print("\n\nSignal received. Cleaning up...")
        send_command("RESET (DPI+ -> Default)", CMD_RESET)
        print("Done. Bye!")
        sys.exit(0)
