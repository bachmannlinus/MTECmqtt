[Home](README.md) · [Deutsch](README.de.md) · [Operations](docs/operations.md)

# Working on MTECmqtt

## Build the local image

Run commands from the repository root. The root Compose file builds
`mtecmqtt:2.0.2` locally. The [deployment example](examples/docker/compose.yaml)
pulls the versioned Docker Hub image instead.

```sh
docker compose config --quiet
docker compose build
```

For an actual installation, create a private `config.yaml` in the project
root. The [example](config.example.yaml) enables Home Assistant. For plain
MQTT, set `HASS_ENABLE: false`. Check the addresses before running
`docker compose up -d --no-build --pull never`. Keep a single publisher per
inverter. The isolated checks below work without a deployment.

## Before submitting changes

- Describe the symptom, steps to reproduce it and the expected measurements.
- Preserve topic names and discovery IDs where possible. Document migrations.
- Add a regression test for behavior changes. For changes to the register map,
  regenerate the catalog and check the topic count in both READMEs.
- Use synthetic readings. Keep credentials, serial numbers, private addresses,
  personal dashboards and unfiltered logs out of examples and issues.

## Topic catalog

With Python 3 and PyYAML installed, regenerate and check the Markdown table.

```sh
python3 scripts/generate_topics.py
python3 scripts/generate_topics.py --check
```

The generator reads [registers.yaml](src/mtecmqtt/registers.yaml) and writes
[docs/topics.md](docs/topics.md). It does not import the runtime configuration
or connect to an inverter.

## Linux systemd alternative

For a native Linux installation, use a dedicated virtual environment and
install from the checkout with `python3 -m pip install .`. Place `config.yaml`
in `~/.config/mtecmqtt` for the service user. The working directory is that
user's home, so check for a conflicting `~/config.yaml`. Preview the unit
from the intended non-root account before installing it.

```sh
src/install_systemd_service.sh "$VIRTUAL_ENV/bin/mtec_mqtt" --preview
sudo src/install_systemd_service.sh "$VIRTUAL_ENV/bin/mtec_mqtt"
systemctl status mtec_mqtt.service
```

The installer preserves existing units. Back them up before changing them.
Do not start this service alongside a Docker deployment for the same device.

## Isolated regression tests

~~~sh
docker build -t mtecmqtt:2.0.2-test src/mtecmqtt
docker run --rm --network none --read-only --log-driver none -w /opt/mtecmqtt -v "$PWD/tests:/tests:ro" mtecmqtt:2.0.2-test python -m unittest discover -s /tests
sh tests/broker_check.sh
sh tests/legacy_mount.sh
~~~

The integration check uses a disposable Mosquitto broker with only loopback
networking. It simulates delayed broker startup, an HA birth message, broker
loss, reconnection and a second birth. No inverter or live HA instance is needed.
