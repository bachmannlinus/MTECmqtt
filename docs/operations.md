[Home](../README.md) · [Deutsch](../README.de.md) · [Configuration](configuration.md) · [Integrations](integrations.md)

# Operations and troubleshooting

## Upgrade to 2.0.2

The Docker Hub image is `bachmannlinus/mtecmqtt:2.0.2`. At publication, the
multi-platform index for Linux AMD64 and ARM64 had this digest.

```text
sha256:3356dc2c541055131db7d07c2ecc48855a741fa80cb2aaa09cb62179fbebff04
```

**Before the maintenance window**

- Save the deployed definition, configuration, local scripts and register overrides outside the checkout. Include any old `src/mtecmqtt/config.yaml` or container-only settings. Keep the old image locally and record its image ID and registry digest.
- Check the current start manager, restart policy, mounts and command overrides. Record a sample timestamp and a few live values. Keep your broker, topic prefix and serial unchanged.
- Pull `bachmannlinus/mtecmqtt:2.0.2` ahead of the switch. The [registry Compose example](../examples/docker/compose.yaml) uses this image. The [root Compose file](../compose.yaml) builds from source.

**During the switch**

1. Supply gateway and broker details explicitly. Set `HASS_ENABLE` to the intended boolean. Old string overrides such as `False` now disable discovery correctly.
2. Check any mount over `/app`. The image now runs `/opt/mtecmqtt/mtec_mqtt.py` and still reads `/app/config.yaml`. Compare local modifications with the packaged code and [register map](../src/mtecmqtt/registers.yaml). Remove stale launch commands referring to scripts under `/app` when switching to the packaged entry point.
3. Prefer a single read-only mount for `/app/config.yaml`. For Synology Container Manager or Portainer, use the original management tool and ensure the bind source resolves on the Docker host. Preserve the network that reaches the gateway and broker.
4. Stop the old publisher before starting the replacement. Verify fresh `api_date` readings, power values, units and the subscriber's last update time. Allow a full rotation for extended readings.

**Rollback** — Stop the replacement. Restore the saved deployment, previous
image and any original directory mounts. Start only the previous publisher.
Confirm the original topics and fresh measurements at the broker and consumer.

## Find the failing stage

Run these commands from the Compose project directory. For a standalone
container, replace `CONTAINER` with its name in the inspect command.

```sh
docker compose ps -a
docker compose logs --tail 30 mtecmqtt
docker inspect --format '{{.State.Status}} {{.State.ExitCode}} {{.HostConfig.RestartPolicy.Name}} {{.Image}}' CONTAINER
```

| Observation | Next check |
| --- | --- |
| Container absent or exited | Check the Docker host, active deployment manager and startup policy. A deliberately stopped `unless-stopped` container stays stopped until started again. |
| `Waiting for inverter configuration` | Check the gateway, port, framing and unit. MQTT starts after a valid inverter serial. Initial reads retry after ten seconds. |
| `MQTT broker unavailable` | Verify broker name resolution and port from the container network. The reconnect delay grows to 60 seconds. |
| `MQTT connection refused` | Check the broker login and access rules. Keep credentials out of logs and issue reports. |
| Broker connected, no fresh values | Check `MQTT_DISABLE`, publication permissions and the actual `MQTT_TOPIC`. Subscribe before the next poll. |
| Only some groups arrive | Wait for the [group schedule](configuration.md#polling). Check for incomplete Modbus reads. |
| Broker values are fresh, HA entities are missing | Verify `HASS_ENABLE`, the birth message and the [discovery prefix](integrations.md#home-assistant). |

## Reproduce a restart problem

During the next planned restart, record which component restarted and when.
Compare the container state, broker connection and `MTEC/+/now-base/api_date`
before and after. For Home Assistant, also observe `homeassistant/status` and
`homeassistant/+/+/config` after the grace period.

When [reporting a startup problem](../.github/ISSUE_TEMPLATE/startup.md),
include the installation method, version or digest, restart policy, timestamps
and a short redacted log excerpt. Omit serial numbers, full environment dumps,
private addresses and credentials. A broker simulation cannot establish
the startup policy on a particular host.
