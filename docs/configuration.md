[Home](../README.md) · [Deutsch](../README.de.md) · [Topics](topics.md) · [Troubleshooting](operations.md)

# Configuration

The bridge reads settings at process startup. A missing key falls back to the
[packaged defaults](../src/mtecmqtt/defaults.yaml). The bridge does not write
back to the configuration file.

## Which setting wins?

1. An environment variable with the exact key, such as `REFRESH_DAY`.
2. A supported legacy environment variable, such as `REFRESH_DAY_M`.
3. The first matching `config.yaml`. Search starts in the working directory (`/app` in Docker), then the `mtecmqtt` directory under `XDG_CONFIG_HOME` or `APPDATA`, then `~/.config/mtecmqtt`.
4. The built-in default.

Only the first file is loaded. Environment variables override it on the first
run. Recreate the container after changing its environment. In Compose, use
`docker compose up -d --force-recreate` during a planned restart.

## Gateway

| Setting | Default | Purpose |
| --- | --- | --- |
| `MODBUS_IP` | `espressif` | Gateway hostname or address |
| `MODBUS_PORT` | `5743` | Gateway TCP port |
| `MODBUS_FRAMER` | `rtu` | Framing used by the gateway over TCP |
| `MODBUS_SLAVE` | `252` | Modbus unit address |
| `MODBUS_TIMEOUT` | `5` | Request timeout in seconds |
| `MODBUS_RETRIES` | `3` | Request retries, zero allowed |

Match the gateway's framing and unit address. The bridge reads the inverter
serial number before starting MQTT. A reachable TCP port alone does not
confirm that registers can be decoded.

## MQTT and diagnostics

| Setting | Default | Purpose |
| --- | --- | --- |
| `MQTT_SERVER` | `localhost` | Broker address as seen by the bridge |
| `MQTT_PORT` | `1883` | MQTT port |
| `MQTT_LOGIN` | Empty | Username, if required |
| `MQTT_PASSWORD` | Empty | Password for the configured username |
| `MQTT_TOPIC` | `MTEC` | Prefix of measurement topics |
| `MQTT_FLOAT_FORMAT` | `{:.3f}` | Python format string for floating point values |
| `MQTT_DISABLE` | `false` | Log readings locally instead of connecting to MQTT |
| `DEBUG` | `false` | Enable detailed diagnostics |

Use a reachable address for the broker. The included client uses plain MQTT.
Changing the port alone does not enable TLS. Keep configuration files private.
Diagnostic output may contain serial numbers, addresses or measurements.

## Home Assistant

| Setting | Default | Purpose |
| --- | --- | --- |
| `HASS_ENABLE` | `false` | Publish discovery messages and subscribe to HA status |
| `HASS_BASE_TOPIC` | `homeassistant` | Discovery prefix and base of the status topic |
| `HASS_BIRTH_GRACETIME` | `15` | Seconds to wait after `online`, zero allowed |

The [example for HA](../config.example.yaml) explicitly enables discovery.
For a broker-only setup, use the [minimal example](../README.md#start-with-docker-compose).
Use `true` or `false` for switches. Quoted environment strings such as `"False"`
are interpreted as booleans. Quote credentials in YAML to preserve their text.

## Polling

| Setting | Default in seconds | Legacy environment key |
| --- | ---: | --- |
| `REFRESH_NOW` | 10 | `REFRESH_NOW_S` in seconds |
| `REFRESH_DAY` | 300 | `REFRESH_DAY_M` in minutes |
| `REFRESH_TOTAL` | 310 | `REFRESH_TOTAL_M` in minutes |
| `REFRESH_CONFIG` | 3605 | `REFRESH_CONFIG_M` in minutes |

Intervals are positive integers. Each poll reads `now-base` and one of
`now-grid`, `now-inverter`, `now-backup`, `now-battery` and `now-pv` in turn.
One pass takes about 50 seconds at the defaults, plus read time. Other groups
run on the first eligible poll. `REFRESH_NOWEXT_S` and `ENABLE_*` are unsupported.

For example, adding this block under `services.mtecmqtt` changes the base
interval to 15 seconds and the full rotation to about 75 seconds.

```yaml
environment:
  REFRESH_NOW: "15"
  REFRESH_DAY: "300"
```
