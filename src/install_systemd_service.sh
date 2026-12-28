#!/bin/sh
set -eu

# Use the installed console script, including its virtualenv interpreter.
user=${SUDO_USER:-$(id -un)}
binary=${1:-$(dirname "$(readlink -f "$0")")/mtec_mqtt}
case "$binary" in
  /*) ;;
  *) echo "Pass the absolute path of the installed mtec_mqtt executable." >&2; exit 1 ;;
esac
case "$binary" in
  *[!A-Za-z0-9_./-]*) echo "Use a simple executable path without spaces." >&2; exit 1 ;;
esac
if [ ! -x "$binary" ] || [ ! -f "$binary" ]; then
  echo "Install the Python package first and pass its mtec_mqtt path." >&2
  exit 1
fi
if [ "$(id -u "$user")" = 0 ]; then
  echo "Run via sudo from the intended non-root service account." >&2
  exit 1
fi
unit() {
  cat <<EOF
[Unit]
Description=M-TEC MQTT service
Wants=network-online.target
After=network-online.target

[Service]
Type=simple
User=$user
WorkingDirectory=~
ExecStart=$binary
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
}

if [ "${2:-}" = --preview ]; then
  unit
  exit 0
fi
if [ "$(id -u)" != 0 ]; then
  echo "Run via sudo to install, or pass --preview as the second argument." >&2
  exit 1
fi
target=/etc/systemd/system/mtec_mqtt.service
if [ -e "$target" ] || [ -L "$target" ]; then
  echo "Existing unit preserved. Compare --preview and back up before updating." >&2
  exit 1
fi
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
unit > "$tmp"
install -m 0644 "$tmp" "$target"
systemctl daemon-reload
systemctl enable --now mtec_mqtt.service
