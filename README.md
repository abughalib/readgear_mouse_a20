# RedGear Mouse A20 Keymapping on Linux

This repository contains a simple Python script to send HID feature reports to the RedGear A20 mouse and remap button behavior on Linux.

## What `test_mouse.py` does

- Detects the RedGear mouse using its USB vendor and product IDs.
- Selects the control interface exposed by the device.
- Sends one or more HID feature reports to the mouse.
- Applies custom button remapping or configuration payloads captured from USB traffic.

## How it works

1. `hid.enumerate(VENDOR_ID, PRODUCT_ID)` lists all connected devices matching the mouse IDs.
2. The script looks for `interface_number == 1`, which is usually the control interface used for feature reports.
3. It opens the device path with `hid.device().open_path(target_path)`.
4. It sends each payload in `CONFIG_PAYLOADS` with `h.send_feature_report(payload)`.
5. It closes the device when finished.

## File structure

- `test_mouse.py` - main script to send HID report payloads to the mouse.
- `pyproject.toml` - project metadata and dependencies.
- `dpi_middle.py` - additional experimentation or DPI-related code.
- `fix_bt.py` - Bluetooth-related helper script.
- `main.py` - optional entry point or experiments.

## How to use

1. Install `hidapi` and the Python HID wrapper, for example:

```bash
pip install hidapi
```

2. Update `VENDOR_ID` and `PRODUCT_ID` in `test_mouse.py` if your mouse differs from the defaults, or override them on the command line.

3. Modify `CONFIG_PAYLOADS` with the HID report payloads you want to send, or provide payloads via command-line options.
   - Each payload is an 8-byte array.
   - The first byte is often the Report ID used by the mouse.
   - Later bytes define the command or remapping payload.

4. Run the script with root privileges if required:

```bash
sudo python3 test_mouse.py
```

### Command-line usage

```bash
python3 test_mouse.py --vendor 0x18f8 --product 0x0fc0 --interface 1 --payload "07 10 08 07 01 01 01 01"
```

### Using a payload file

Create a JSON file containing an array of payload arrays, or a plain text file with one payload per line:

```json
[
  [7, 16, 8, 7, 1, 1, 1, 1]
]
```

Then run:

```bash
python3 test_mouse.py --payload-file payloads.json
```

### Helpful flags

- `--list-devices` — show matching HID devices and paths.
- `--no-default-payloads` — ignore the built-in `CONFIG_PAYLOADS` values.
- `--dry-run` — print payloads without sending them.

## Example payloads

Inside `test_mouse.py`, example payloads are provided with comments:

- `0x07, 0x10, 0x08, 0x07, 0x01, 0x01, 0x01, 0x01` — example of assigning a new button action to DPI+.
- There are commented examples for disabling buttons, assigning volume controls, or saving settings.

## Notes

- If the script cannot find `Interface 1`, make sure the mouse is connected and accessible.
- On Linux, HID devices often require root access or proper udev rules to open directly.
- This script does not automatically verify whether the mouse accepted the payload, so test carefully.

## Troubleshooting

- `Could not find Interface 1! Run with sudo?` means the script did not find the expected interface on the device.
- If `send_feature_report` fails, try running as root and verify `hidapi` is installed.
- If the mouse still does not apply the mapping, the payload may need to be adjusted based on captured USB traffic.
