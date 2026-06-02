import argparse
import json
from pathlib import Path

import hid

# IDs from your logs
VENDOR_ID = 0x18f8
PRODUCT_ID = 0x0fc0

# PASTE YOUR CAPTURED HEX STRING HERE (Example format)
# This should be the full DATA FRAGMENT you copied from Wireshark
# (Example: Mapping DPI buttons to F13 and F14)
CONFIG_PAYLOADS = [

    # [0x7, 0x10, 0x1, 0x0, 0x0, 0x0, 0x0, 0x0] # Disable Left Click
    # [0x7, 0x10, 0x2, 0x0, 0x0, 0x0, 0x0, 0x0] # Disable Scroll Wheel Button
    # [0x7, 0x10, 0x3, 0x0, 0x0, 0x0, 0x0, 0x0] # Disable Right Click
    # [0x7, 0x10, 0x6, 0x1, 0x0, 0x0, 0x0, 0x0] # Assign DPI- to left click
    # [0x7, 0x11, 0x1, 0x0, 0x0, 0x0, 0x0, 0x0] # Scroll Button To volume
    # [0x07, 0x10, 0x08, 0x02, 0x00, 0x00, 0x00, 0x00] # DPI+ to Wheel Middle button
    [0x07, 0x10, 0x08, 0x07, 0x01, 0x01, 0x01, 0x01]  # DPI+ to new button
    # [0x07, 0x10, 0x08, 0x06, 0x00, 0x00, 0x00, 0x00] # Reset DPI+ Button
    # [0x7, 0x14, 0x8f, 0xf, 0x3f, 0x0, 0x0, 0x0],
    # [0x7, 0x12, 0x0, 0x6, 0x0, 0x0, 0x0, 0x0] # ? Maybe Save
    # [0x7, 0x13, 0xf, 0x87, 0x0, 0x0, 0x0, 0x0] # Turn off mouse LED
    # [0x7, 0x14, 0xf, 0xf, 0x3f, 0x0, 0x0, 0x0] ?
    # Packet 2 (Example: DPI Settings?)
    # [0x7, 0x14, 0x6f, 0xf0, 0x3f, 0x0, 0x0, 0x0] # ?
    # [0x7, 0x9, 0x45, 0xed, 0x3f, 0x0, 0x0, 0x0] # DPI Set Value,
    # [0x7, 0x9, 0x45, 0xdc, 0x3f, 0x0, 0x0, 0x0]

    # Packet 3 (Example: Save/Commit to Memory)
    # [0x7, 0x12, 0x0, 0x6, 0x0, 0x0, 0x0, 0x0]
]


def parse_hex_payload(payload_str):
    cleaned = payload_str.replace(",", " ").replace("0x", "").replace("0X", "")
    parts = [p for p in cleaned.split() if p]
    return [int(part, 16) for part in parts]


def normalize_payload(payload):
    if isinstance(payload, (bytes, bytearray)):
        return list(payload)
    if isinstance(payload, str):
        return parse_hex_payload(payload)
    if isinstance(payload, (list, tuple)):
        result = []
        for item in payload:
            if isinstance(item, str):
                result.append(int(item, 0))
            else:
                result.append(int(item))
        return result
    raise ValueError("Unsupported payload format")


def load_payload_file(path):
    path = Path(path)
    raw = path.read_text().strip()
    if not raw:
        return []

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        lines = [line.strip() for line in raw.splitlines() if line.strip() and not line.lstrip().startswith("#")]
        return [parse_hex_payload(line) for line in lines]

    if isinstance(data, list):
        return [normalize_payload(item) for item in data]

    raise ValueError("Payload file must contain a JSON array or newline-delimited payloads.")


def find_mouse_path(vendor_id, product_id, interface_number):
    devices = hid.enumerate(vendor_id, product_id)
    if not devices:
        return None, []

    for device in devices:
        if device.get("interface_number") == interface_number:
            return device["path"], devices

    return None, devices


def apply_mouse_config(vendor_id, product_id, interface_number, payloads, dry_run=False):
    print(f"Scanning for device {hex(vendor_id)}:{hex(product_id)}...")
    target_path, devices = find_mouse_path(vendor_id, product_id, interface_number)

    if not devices:
        print("No matching HID device found. Is the mouse connected?")
        return

    if target_path is None:
        seen_interfaces = sorted({device.get("interface_number") for device in devices})
        print(
            f"No device with interface {interface_number} found."
            f" Available interface numbers: {seen_interfaces}"
        )
        return

    if not payloads:
        print("No payloads configured. Use --payload, --payload-file, or add default payloads in CONFIG_PAYLOADS.")
        return

    print(f"Using device path: {target_path}")
    print(f"Found {len(devices)} matching device(s). Sending {len(payloads)} payload(s)...")

    for payload in payloads:
        if not payload or not isinstance(payload, (list, tuple)):
            print("Skipping invalid payload:", payload)
            continue
        print("Payload:", [hex(byte) for byte in payload])

    if dry_run:
        print("Dry run enabled; no payloads were sent.")
        return

    h = hid.device()
    try:
        h.open_path(target_path)
        for payload in payloads:
            h.send_feature_report(payload)
        print("Configuration applied successfully!")
    except Exception as exc:
        print(f"Error while sending HID reports: {exc}")
    finally:
        try:
            h.close()
        except Exception:
            pass


def parse_args():
    parser = argparse.ArgumentParser(description="Send HID feature report payloads to a RedGear A20 mouse.")
    parser.add_argument("--vendor", type=lambda value: int(value, 0), default=VENDOR_ID, help="USB vendor ID (default: 0x18f8)")
    parser.add_argument("--product", type=lambda value: int(value, 0), default=PRODUCT_ID, help="USB product ID (default: 0x0fc0)")
    parser.add_argument("--interface", type=int, default=1, help="HID interface number to use (default: 1)")
    parser.add_argument("--payload", action="append", help="Hex payload string, e.g. '07 10 08 07 01 01 01 01'")
    parser.add_argument("--payload-file", type=Path, help="Path to a payload file with JSON or newline-delimited payloads.")
    parser.add_argument("--list-devices", action="store_true", help="List matching HID devices and exit.")
    parser.add_argument("--no-default-payloads", action="store_true", help="Do not use built-in CONFIG_PAYLOADS.")
    parser.add_argument("--dry-run", action="store_true", help="Show payloads without sending them.")
    return parser.parse_args()


def main():
    args = parse_args()

    if args.list_devices:
        devices = hid.enumerate(args.vendor, args.product)
        if not devices:
            print("No matching HID devices found.")
            return

        print(f"Found {len(devices)} matching device(s):")
        for device in devices:
            print(
                f"  path={device.get('path')} interface={device.get('interface_number')} "
                f"product={hex(device.get('product_id', 0))} vendor={hex(device.get('vendor_id', 0))}"
            )
        return

    payloads = []
    if args.payload_file:
        payloads.extend(load_payload_file(args.payload_file))

    if args.payload:
        for raw_payload in args.payload:
            payloads.append(normalize_payload(raw_payload))

    if not args.no_default_payloads:
        payloads.extend(CONFIG_PAYLOADS)

    apply_mouse_config(args.vendor, args.product, args.interface, payloads, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
