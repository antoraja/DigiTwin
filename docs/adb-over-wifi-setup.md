# ADB-over-wifi setup (headset ↔ two laptops)

Goal: keep the Quest 3 tethered over Wi-Fi ADB so the capture laptop can push
builds/logs and a second laptop can pull frame data in near-real-time while a
session is being recorded.

## One-time device setup

1. Enable Developer Mode on the headset via the Meta Horizon mobile app
   (Settings → your device → Developer Mode).
2. Enable USB debugging when prompted after the first USB connection; accept
   "Always allow from this computer" on the in-headset dialog.
3. Confirm both laptops and the headset are on the **same Wi-Fi network** — wireless
   ADB does not route across subnets/guest networks.

## Capture laptop: switch to wireless ADB

1. Plug the headset in via USB.
2. Run:
   ```
   ./tools/adb/connect-wifi-adb.sh
   ```
   This waits for the device, reads its Wi-Fi IP, switches it to `adb tcpip 5555`, and
   connects. It prints the IP address to use on the second machine.
3. Unplug the USB cable — the headset stays reachable over Wi-Fi until it reboots or
   you run `adb usb` to force it back to USB mode.

## Second (monitoring/processing) laptop

1. Install `platform-tools` (same `adb` version family as the capture laptop, ideally).
2. Run:
   ```
   adb connect <headset-ip>:5555
   ```
   using the IP printed by `connect-wifi-adb.sh`.
3. Start pulling frames as they land during a session:
   ```
   ./tools/adb/pull-capture-session.sh <your.app.package.name> ./captures 10
   ```
   This polls the on-device `CaptureSessions/` folder every 10 seconds (adjust as
   needed) and mirrors it locally, printing the running local frame count so you can
   watch capture progress without touching the headset.

`<your.app.package.name>` is the `applicationId` you set in Unity's Player Settings for
this project — it isn't fixed by this repo, since the Unity project isn't checked in as
a built package yet (see `unity/BodyTwinCapture/README.md`).

## Troubleshooting

- **`adb connect` refuses / times out** — re-run `connect-wifi-adb.sh` (the headset may
  have dropped out of tcpip mode after sleep or a reboot).
- **`adb pull` permission denied** — the build likely isn't a debuggable/development
  build. Either build with "Development Build" checked in Unity, or fall back to the
  `run-as` workaround printed by `pull-capture-session.sh`.
- **Two ADB server instances fighting each other** — if both laptops also have a phone
  or emulator connected via the same `adb` install, disambiguate with
  `adb -s <headset-ip>:5555 <command>`.
- **IP address changes between sessions** — Wi-Fi DHCP lease renewal can change the
  headset's IP; if `pull-capture-session.sh` suddenly can't find the device, re-run
  `connect-wifi-adb.sh` on the capture laptop to get the current IP.
