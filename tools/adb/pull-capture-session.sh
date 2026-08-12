#!/usr/bin/env bash
# Periodically pulls the in-progress CaptureSessions folder off the headset onto this
# machine, so a second machine can monitor frames landing in near-real-time during a
# capture session. Run on the SECOND (processing/monitoring) machine after connecting
# via tools/adb/connect-wifi-adb.sh.
set -euo pipefail

PACKAGE_NAME="${1:?Usage: pull-capture-session.sh <package.name> [output-dir] [poll-interval-seconds]}"
OUTPUT_DIR="${2:-./captures}"
POLL_INTERVAL="${3:-10}"

# Application.persistentDataPath on Android for the built app.
DEVICE_SESSIONS_PATH="/sdcard/Android/data/${PACKAGE_NAME}/files/CaptureSessions"

mkdir -p "${OUTPUT_DIR}"

echo "Polling ${DEVICE_SESSIONS_PATH} every ${POLL_INTERVAL}s. Ctrl-C to stop."
echo "If every pull fails with a permission error, the build likely isn't debuggable;"
echo "fall back to: adb shell run-as ${PACKAGE_NAME} tar -cf - files/CaptureSessions | tar -xf - -C ${OUTPUT_DIR}"
echo ""

while true; do
  if adb shell "[ -d '${DEVICE_SESSIONS_PATH}' ]" >/dev/null 2>&1; then
    if adb pull "${DEVICE_SESSIONS_PATH}" "${OUTPUT_DIR}" >/dev/null 2>&1; then
      FRAME_COUNT=$(find "${OUTPUT_DIR}" -name '*.jpg' 2>/dev/null | wc -l | tr -d ' ')
      echo "$(date +%H:%M:%S) — synced. Local frame count: ${FRAME_COUNT}"
    else
      echo "$(date +%H:%M:%S) — adb pull failed this round (device busy writing?), will retry." >&2
    fi
  else
    echo "$(date +%H:%M:%S) — no CaptureSessions directory on device yet."
  fi
  sleep "${POLL_INTERVAL}"
done
