import os

try:
    # Forces the MediaTek bluetooth subsystem node to wake up
    with open("/sys/class/bluetooth/hci0/device/power/control", "w") as f:
        f.write("on")
    print("Sent wake signal to hci0 power subsystem.")
except Exception as e:
    print(f"Failed: {e}\nMake sure to run this script using sudo.")
