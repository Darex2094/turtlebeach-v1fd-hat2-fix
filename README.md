# Turtle Beach VelocityOne Flight Deck HAT2 Fix for Linux Systems

## Prerequisites

| Distribution        | Package Installation                |
| ------------------- | ----------------------------------- |
| Fedora              | `sudo dnf install pyton3-evdev`     |
| Ubuntu / Debian     | `sudo apt install python3-evdev`    |
| Arch Linux          | `sudo pacman -S python-evdev`       |
| openSUSE Tumbleweed | `sudo zypper install python3-evdev` |
| Gentoo              | `sudo emerge -av dev-python/evdev`  |

## Installation Instructions

1) After cloning the repository, copy tb_hat_fix.py to /opt/tb_hat_fix.

```bash
sudo cp tb_hat_fix.py /opt/tb_hat_fix/tb_hat_fix.py
chmod +x /opt/tb_hat_fix/tb_hat_fix.py
```

2. Copy the udev rule and activate the new rule.

```bash
sudo cp 99-turtlebeach-hat.rules /etc/udev/rules.d/99-turtlebeach-hat.rules
sudo udevadm control --reload-rules
sudo udevadm trigger
```

3. Copy the systemd service unit and activate it.

```bash
sudo cp turtlebeach-hat.service /etc/systemd/system/turtlebeach-hat.service
sudo systemctl daemon-reload
sudo systemctl enable --now turtlebeach-hat.service
```

## Historical and Testing

Prior to activating this Python virtual device driver, running `evtest` will reveal something like this:

```
/dev/input/event21:    Turtle Beach Flightdeck Throttle
/dev/input/event22:    Turtle Beach Flightdeck Throttle
/dev/input/event23:    Turtle Beach Flightdeck Stick
/dev/input/event24:    Turtle Beach Flightdeck Stick 
```

In this specific example above, `event21` is the joystick itself with all of the buttons and axes, while `event22` is specifically the touchpad button (FIRE | B1) when the switch beside it is thrown into mouse mode. By starting the test on `event21`, pressing anything on HAT 2 will produce no events, while pressing anything else or actuating the stick in any direction will.

To make sure that the device is indeed sending input to the kernel, we can further test the functionality of the HAT switch using `xxd` to read the raw packet data from the HID device. Unplug the joystick and plug it back in, then check `dmesg` to see what `/dev/hidraw` device node number it was assigned. In my case during testing it was assigned `/dev/hidraw13`.

```bash
sudo cat /dev/hidraw13 | xxd -c 32
```

HAT 2 presented the following raw packets when pressing any of the four directions on it:

```
00000000: 01ff 7fff 7fff 7fff 7fff 7f00 00ff 7f00 0000 0300 0000 8001 0000 0000 0000 0000  ................................	# HAT 2 Right Press
00000020: 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0001 ff7f ff7f ff7f ff7f  ................................	# HAT 2 Right Release
00000040: ff7f 0000 ff7f 0000 0000 0000 0080 0100 0000 0000 0000 0000 0000 0000 0000 0000  ................................
```

```
00000000: 01ff 7fff 7fff 7fff 7fff 7f00 00ff 7f00 0000 0700 0000 8001 0000 0000 0000 0000  ................................	# HAT 2 Left Press
00000020: 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0001 ff7f ff7f ff7f ff7f  ................................	# HAT 2 Left Release
00000040: ff7f 0000 ff7f 0000 0000 0000 0080 0100 0000 0000 0000 0000 0000 0000 0000 0000  ................................
```

```
00000000: 01ff 7fff 7fff 7fff 7fff 7f00 00ff 7f00 0000 0100 0000 8001 0000 0000 0000 0000  ................................	# HAT 2 Up Press
00000020: 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0001 ff7f ff7f ff7f ff7f  ................................	# HAT 2 Up Release
00000040: ff7f 0000 ff7f 0000 0000 0000 0080 0100 0000 0000 0000 0000 0000 0000 0000 0000  ................................
```

```
00000000: 01ff 7fff 7fff 7fff 7fff 7f00 00ff 7f00 0000 0500 0000 8001 0000 0000 0000 0000  ................................	# HAT 2 Down Press
00000020: 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0001 ff7f ff7f ff7f ff7f  ................................	# HAT 2 Down ReleaseS
00000040: ff7f 0000 ff7f 0000 0000 0000 0080 0100 0000 0000 0000 0000 0000 0000 0000 0000  ................................
```

```
00000000: 01ff 7fff 7fff 7fff 7fff 7f00 00ff 7f00 0000 0100 0000 8001 0000 0000 0000 0000  ................................	# HAT 2 Up-Right Press
00000020: 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0001 ff7f ff7f ff7f ff7f  ................................	# HAT 2 Up-Right Release
00000040: ff7f 0000 ff7f 0000 0000 0000 0080 0100 0000 0000 0000 0000 0000 0000 0000 0000  ................................
```

```
00000000: 01ff 7fff 7fff 7fff 7fff 7f00 00ff 7f00 0000 0500 0000 8001 0000 0000 0000 0000  ................................	# HAT 2 Down-Right Press
00000020: 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0001 ff7f ff7f ff7f ff7f  ................................	# HAT 2 Down-Right Release
00000040: ff7f 0000 ff7f 0000 0000 0000 0080 0100 0000 0000 0000 0000 0000 0000 0000 0000  ................................
```

```
00000000: 01ff 7fff 7fff 7fff 7fff 7f00 00ff 7f00 0000 0500 0000 8001 0000 0000 0000 0000  ................................	# HAT 2 Down-Left Press
00000020: 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0001 ff7f ff7f ff7f ff7f  ................................	# HAT 2 Down-Left Release
00000040: ff7f 0000 ff7f 0000 0000 0000 0080 0100 0000 0000 0000 0000 0000 0000 0000 0000  ................................
```

```
00000000: 01ff 7fff 7fff 7fff 7fff 7f00 00ff 7f00 0000 0700 0000 8001 0000 0000 0000 0000  ................................	# HAT 2 Up-Left Press
00000020: 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0000 0001 ff7f ff7f ff7f ff7f  ................................	# HAT 2 Up-Left Release
00000040: ff7f 0000 ff7f 0000 0000 0000 0080 0100 0000 0000 0000 0000 0000 0000 0000 0000  ................................
```

What we can see from this is that byte index 18 indicates the specific button that's being pushed: 01 for up, 03 for right, 05 for down, and 07 for left. We also see that this is a native 4-button switch as pressing a diagonal only sends the event for the first switch that is pressed and detected, evidenced by the bytes in the diagonal input tests.

This is how we know that this is most likely a malformed HID descriptor.

To get around this issue without recompiling our kernels with a patch, we can create a virtual input device, read the raw input packets ourselves, and forward the events to a separate virtual HAT switch. `evtest` will then show the proper events when reading the respective device, which shows up like this:

```
/dev/input/event23:	Turtle Beach Flightdeck Stick
/dev/input/event24:	Turtle Beach Flightdeck Stick
/dev/input/event25:	TB Flightdeck Virtual HAT 2
```

```
Testing ... (interrupt to exit)
Event: time 1781106764.985601, type 3 (EV_ABS), code 16 (ABS_HAT0X), value 1
Event: time 1781106764.985601, -------------- SYN_REPORT ------------
Event: time 1781106765.111542, type 3 (EV_ABS), code 16 (ABS_HAT0X), value 0
Event: time 1781106765.111542, -------------- SYN_REPORT ------------
Event: time 1781106769.427577, type 3 (EV_ABS), code 17 (ABS_HAT0Y), value -1
Event: time 1781106769.427577, -------------- SYN_REPORT ------------
Event: time 1781106769.429570, type 3 (EV_ABS), code 17 (ABS_HAT0Y), value 0
Event: time 1781106769.429570, -------------- SYN_REPORT ------------
Event: time 1781106769.433564, type 3 (EV_ABS), code 17 (ABS_HAT0Y), value -1
Event: time 1781106769.433564, -------------- SYN_REPORT ------------
Event: time 1781106769.435570, type 3 (EV_ABS), code 17 (ABS_HAT0Y), value 0
Event: time 1781106769.435570, -------------- SYN_REPORT ------------
Event: time 1781106773.175635, type 3 (EV_ABS), code 17 (ABS_HAT0Y), value -1
Event: time 1781106773.175635, -------------- SYN_REPORT ------------
Event: time 1781106773.351632, type 3 (EV_ABS), code 17 (ABS_HAT0Y), value 0
Event: time 1781106773.351632, -------------- SYN_REPORT ------------
```

## Future Plans

I have no plans to produce a kernel patch to send upstream as this is easily fixed in userspace and I have no experience writing or submitting PRs for the kernel (though I hear it's a relatively stressful process). As there seems to be no discernable input delay created by using Python for this, which I chose as it's in my opinion the most humanly readable programming language, I have no intentions to rewrite this in something like Rust, either. If there ends up being a good reason to, or if there ends up being a compelling reason to write a HID-BPF descriptor patch and submitting a kernel PR, I'll revisit this at that time.
