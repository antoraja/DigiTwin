#!/usr/bin/env bash
# Switches an already USB-connected Quest 3 to ADB-over-wifi and prints the IP to
# connect a second machine to. Run this on the capture laptop with the headset plugged
# in via USB and "Always allow from this computer" already accepted on-device.
set -euo pipefail

echo "Checking for a USB-connected device..."
adb wait-for-device
DEVICE_SERIAL=$(adb get-serialno)
echo "Found device: ${DEVICE_SERIAL}"

echo "Reading headset Wi-Fi IP address..."
IP_ADDR=$(adb shell ip -f inet addr show wlan0 2>/dev/null | grep -oE 'inet [0-9.]+' | awk '{print $2}' | head -n1)

if [ -z "${IP_ADDR}" ]; then
  echo "ERROR: could not determine headset IP address on wlan0. Is it connected to Wi-Fi?" >&2
  exit 1
fi
echo "Headset IP: ${IP_ADDR}"

echo "Switching adb to TCP/IP mode on port 5555..."
adb tcpip 5555
sleep 2

echo "Connecting over Wi-Fi..."
adb connect "${IP_ADDR}:5555"
adb devices

cat <<EOF

Done — you can unplug the USB cable now.

On the SECOND machine (same Wi-Fi network as the headset), run:
  adb connect ${IP_ADDR}:5555

If the connection ever drops, re-run "adb connect ${IP_ADDR}:5555" on either
machine — no need to redo the USB step unless the headset rebooted or left the
5555 tcpip mode (e.g. after "adb usb" or a reboot).
EOF
