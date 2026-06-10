#!/usr/bin/env python3
import os
import glob
import sys
from evdev import UInput, ecodes as e, AbsInfo

# Thes hex values were captured using xxd. HAT 2 is natively a 4-way HAT with no event translation for diagonal presses, which simply read as a single button press (Up-Right reads as Up or Right depending on which switch was triggered first)
HAT_MAP = {
    0x00: (0, 0),    # Release
    0x01: (0, -1),   # Up
    0x03: (1, 0),    # Right
    0x05: (0, 1),    # Down
    0x07: (-1, 0),   # Left
}

def find_flightdeck_stick():
    for path in glob.glob('/sys/class/hidraw/hidraw*'):
        try:
            # Check the uevent file for the correct Vendor ID (10F5) and Product ID (7084)
            uevent_path = os.path.join(path, 'device/uevent')
            with open(uevent_path, 'r') as f:
                uevent = f.read()
            
            if 'HID_ID=0003:000010F5:00007084' in uevent:
                # Move up one level in the sysfs tree to check the USB interface configuration
                iface_path = os.path.join(path, 'device/../bInterfaceNumber')
                if os.path.exists(iface_path):
                    with open(iface_path, 'r') as f:
                        iface_num = f.read().strip()
                    
                    # '00' is the primary Joystick interface. '01' is the Trackpad Mouse interface.
                    if iface_num == '00':
                        return f"/dev/{os.path.basename(path)}"
        except (PermissionError, FileNotFoundError):
            continue
    return None

def main():
    hidraw_path = find_flightdeck_stick()
    if not hidraw_path:
        print("Error: Turtle Beach Velocity One Flightdeck Stick (Joystick Interface) not found.")
        return

    # Create the virtual device for HAT 2
    cap = {
        e.EV_ABS: [
            (e.ABS_HAT0X, AbsInfo(value=0, min=-1, max=1, fuzz=0, flat=0, resolution=0)),
            (e.ABS_HAT0Y, AbsInfo(value=0, min=-1, max=1, fuzz=0, flat=0, resolution=0))
        ]
    }

    print(f"Successfully connected to hardware node: {hidraw_path}")
    print("Spawning virtual input device 'TB Flightdeck Virtual HAT 2'...")
    
    try:
        with UInput(events=cap, name="TB Flightdeck Virtual HAT 2") as ui:
            fd = os.open(hidraw_path, os.O_RDONLY)
            try:
                while True:
                    data = os.read(fd, 64)  # Read the raw packet data from HAT 2
                    if data and len(data) >= 19:
                        hat_val = data[18]  # Extract byte index 18
                        
                        if hat_val in HAT_MAP:
                            x, y = HAT_MAP[hat_val]
                            ui.write(e.EV_ABS, e.ABS_HAT0X, x)
                            ui.write(e.EV_ABS, e.ABS_HAT0Y, y)
                            ui.syn()  # Push the input frame to the kernel
            finally:
                os.close(fd) # Ensure the file descriptor closes if the loop breaks
    except PermissionError:
        print("Error: Insufficient privileges to read hidraw or write to uinput. Ensure udev rules are applied.", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nDriver safely terminated.")

if __name__ == "__main__":
    main()