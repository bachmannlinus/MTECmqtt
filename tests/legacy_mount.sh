#!/bin/sh
# A stale script under /app must not override the packaged entry point.
set -eu
image=${1:-mtecmqtt:2.0.2-test}
fixture=$(mktemp -d)
container=
cleanup() {
  if [ -n "$container" ]; then
    docker rm -f "$container" >/dev/null 2>&1 || true
  fi
  rm -f "$fixture/mtec_mqtt.py" "$fixture/config.yaml"
  rmdir "$fixture"
}
trap cleanup EXIT
echo 'raise SystemExit(42)' > "$fixture/mtec_mqtt.py"
echo 'MODBUS_IP: 127.0.0.1' > "$fixture/config.yaml"
container=$(docker run -d --network none --read-only --log-driver local \
  -v "$fixture:/app:ro" "$image")
for i in 1 2 3 4 5; do
  if docker logs "$container" 2>&1 | grep -q 'Waiting for inverter configuration'; then
    break
  fi
  sleep 1
done
docker logs "$container" 2>&1 | grep -q '127.0.0.1'
docker logs "$container" 2>&1 | grep -q 'Waiting for inverter configuration'
docker stop -t 4 "$container" >/dev/null
test "$(docker inspect -f '{{.State.ExitCode}}' "$container")" = 0
echo "Legacy mount, read-only YAML and SIGTERM OK"
