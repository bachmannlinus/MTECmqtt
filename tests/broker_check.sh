#!/bin/sh
set -eu
image=${1:-mtecmqtt:2.0.2-test}
broker=$(docker run -d --rm --network none --log-driver none -v /sync eclipse-mosquitto:2 sh -ec '
  until test -f /sync/start; do sleep 0.1; done
  mosquitto &
  pid=$!
  until test -f /sync/stop; do sleep 0.1; done
  kill "$pid"
  wait "$pid" || true
  until test -f /sync/restart; do sleep 0.1; done
  exec mosquitto
')
trap 'docker rm -f "$broker" >/dev/null 2>&1 || true' EXIT
docker run --rm --network "container:$broker" --volumes-from "$broker" \
  --log-driver none -v "$PWD/tests:/tests:ro" -e PYTHONPATH=/opt/mtecmqtt \
  -e MQTT_SERVER=127.0.0.1 -e HASS_BIRTH_GRACETIME=1 "$image" python /tests/broker_check.py
