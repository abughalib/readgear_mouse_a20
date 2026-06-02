import hid
import time

# YOUR MOUSE ID
VENDOR_ID = 0x18f8
PRODUCT_ID = 0x0fc0

def set_mouse_color(color_index):
    try:
        # Open the device
        h = hid.device()
        h.open(VENDOR_ID, PRODUCT_ID)

        # Manufacturer/Product check (Optional, just to be sure)
        print(f"Connected to: {h.get_manufacturer_string()} {h.get_product_string()}")

        # Construct the Command
        # Format: [ReportID, Cmd, Index, Index, Padding...]
        # We repeat the index because that's what the Windows driver did.
        report = [0x07, 0x10, color_index, color_index, 0x00, 0x00, 0x00, 0x00]

        # Send Feature Report
        # The first byte (0x07) tells the OS to use Report ID 7
        h.send_feature_report(report)

        print(f"Sent Color Index: {color_index}")
        h.close()

    except IOError as ex:
        print(f"Error: {ex}")
        print("Ensure you are running as sudo or have udev rules set up.")

# --- MAIN ---
if __name__ == "__main__":
    # Let's try to cycle through a few indexes to see what happens!
    # We know 0x02 is Blue and 0x05 is Red.

    print("Setting to BLUE (Index 0x02)...")
    set_mouse_color(0x02)
    time.sleep(2)

    print("Setting to RED (Index 0x05)...")
    set_mouse_color(0x05)
    time.sleep(2)

    print("Trying Index 0x01 (Green/Purple?)...")
    set_mouse_color(0x01)
