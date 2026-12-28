![MTECmqtt — M-TEC Energybutler Modbus to MQTT bridge](docs/assets/energy-flow.svg)

[**Deutsch**](README.de.md) · [Docker Hub ↗](https://hub.docker.com/r/bachmannlinus/mtecmqtt/tags?name=2.0.2) · [Topic catalog](docs/topics.md) · [Configuration](docs/configuration.md) · [Troubleshooting](docs/operations.md)

# MTECmqtt

Read solar generation, grid power and battery charge from an **M-TEC Energybutler** and publish them to your MQTT broker. Connect IP-Symcon, Home Assistant or any MQTT subscriber. The bridge works independently of Home Assistant.

| Docker image | Platforms | Measurement topics | Optional HA discovery |
| --- | --- | --- | --- |
| `bachmannlinus/mtecmqtt:2.0.2` | Linux AMD64 · ARM64 | [85 across 9 groups](docs/topics.md) | 81 entities |

## Start with Docker Compose

You need a reachable Modbus gateway, a running MQTT broker and Docker Compose. The bridge opens outbound connections. The default ports are **5743** for the gateway and **1883** for MQTT. No host ports need to be published.

> [!IMPORTANT]
> **Upgrading an existing bridge?** Follow the [migration checklist](docs/operations.md#upgrade-to-202) first. The `latest` tag still points to an earlier build. Use `2.0.2` to get the restart fixes.

**1.** Save [compose.yaml](examples/docker/compose.yaml) in a new directory. Beside it, create a private `config.yaml` with your gateway and broker addresses. Replace both example hosts.

```yaml
MODBUS_IP: inverter.example.invalid
MQTT_SERVER: broker.example.invalid
HASS_ENABLE: false
```

If the broker requires authentication, add `MQTT_LOGIN` and `MQTT_PASSWORD` to the local file. Keep credentials out of Git. Use a broker address reachable from the container. Inside the container, `localhost` refers to the bridge itself.

**2.** Run these commands from that directory.

```sh
docker compose config --quiet
docker compose pull
docker compose up -d
docker compose logs --tail 25 mtecmqtt
```

**3.** Look for `Connected to MQTT broker`. Subscribe to `MTEC/+/now-base/pv` with your MQTT client and wait for the next polling cycle. A reading of `0` is valid at night. Check `MTEC/+/now-base/api_date` to confirm that samples are fresh.

## Follow one reading

A subscription to `MTEC/+/now-base/#` covers the most frequently updated values. The `+` matches the inverter serial number. Each topic carries a single value.

| Example topic | Example payload | Meaning |
| --- | ---: | --- |
| `MTEC/DEMO/now-base/pv` | `3280` | PV power in watts |
| `MTEC/DEMO/now-base/battery_soc` | `76` | Battery charge in percent |
| `MTEC/DEMO/now-base/consumption` | `1140` | Calculated household load in watts |

## Choose your setup

| Goal | Start here |
| --- | --- |
| Display measurements in IP-Symcon | [Broker, topics and value types](docs/integrations.md#ip-symcon) |
| Discover sensors in Home Assistant | [MQTT discovery and dashboards](docs/integrations.md#home-assistant) |
| Feed energy meters into evcc | [Example meter configuration](docs/integrations.md#evcc) |
| Change polling intervals or use environment variables | [All runtime settings](docs/configuration.md) |
| Recover after a reboot or migrate a legacy mount | [Operations guide](docs/operations.md) |
| Build locally, use systemd or contribute a change | [Development and tests](CONTRIBUTING.md) |

## Credits

Based on [Christian Rödel’s MTECmqtt](https://github.com/croedel/MTECmqtt). This repository packages the bridge for Docker and adds startup recovery, MQTT reconnection and deployment examples.

## Contribute

[Report a startup problem](.github/ISSUE_TEMPLATE/startup.md) or follow the
[contribution guide](CONTRIBUTING.md) to submit a fix. Use examples with
synthetic data and leave private configurations out of public issues.

See the [upstream license](LICENSE), [GPL text](COPYING) and
[attribution and changes](NOTICE.md).
