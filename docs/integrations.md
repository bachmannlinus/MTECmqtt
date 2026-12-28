[Home](../README.md) · [Deutsch](../README.de.md) · [Topic catalog](topics.md) · [Configuration](configuration.md)

# Connect an MQTT consumer

The bridge reads Modbus registers and publishes measurements to one broker.
Subscribers receive individual values. You can connect multiple consumers
without adding another Modbus polling process.

```mermaid
flowchart LR
    A["Energybutler"] -->|Modbus readings| B["MTECmqtt"]
    B -->|Measurements| C["MQTT broker"]
    C --> S["IP-Symcon"]
    C --> H["Home Assistant"]
    C --> E["evcc"]
```

If IP-Symcon hosts the broker, the broker and IP-Symcon boxes represent
two roles on the same system.

## IP-Symcon

1. Set `MQTT_SERVER` to the broker hostname or address. If you use an external broker, connect IP-Symcon to that same broker. Leave `HASS_ENABLE: false` for an MQTT-only setup.
2. Use an MQTT client to subscribe to `MTEC/+/now-base/#`. Wait for one poll and note the serial between `MTEC/` and `/now-base/`.
3. For each variable, use an exact topic from the table below. Replace `DEMO` with the serial. Values are scalar payloads, so no JSON extraction is needed.
4. Compare the timestamp and measurements with the inverter display. Confirm the sign of grid and battery power on your system before using them in automation rules.

| Topic | Suggested value type | Unit |
| --- | --- | --- |
| `MTEC/DEMO/now-base/api_date` | String | Bridge timestamp |
| `MTEC/DEMO/now-base/pv` | Number | W |
| `MTEC/DEMO/now-base/grid_power` | Signed number | W |
| `MTEC/DEMO/now-base/battery` | Signed number | W |
| `MTEC/DEMO/now-base/battery_soc` | Number | % |
| `MTEC/DEMO/day/consumption_day` | Decimal | kWh |

To diagnose missing readings, check for changing `api_date` values on the broker
first. If they arrive, compare the prefix, serial, group and key with the
configured IP-Symcon variable. Topic names are case-sensitive.

## Home Assistant

Enable `HASS_ENABLE: true` and point the bridge and Home Assistant MQTT
integration at the same broker. The bridge runs as a standalone service.
It has no Supervisor app manifest.

| Event | Bridge behavior |
| --- | --- |
| MQTT connection succeeds | Subscribe to `homeassistant/status`, announce discovery and schedule a measurement refresh |
| HA sends `online` | Wait `HASS_BIRTH_GRACETIME` seconds, then announce again and refresh on the next poll |
| Broker returns after an outage | Reconnect, subscribe again and repeat discovery |

The table assumes `HASS_BASE_TOPIC: homeassistant`. If you change the prefix,
match the birth topic to `<prefix>/status`. The bridge expects the exact
payload `online`. The MQTT account needs permission to subscribe to status and
publish both discovery and measurements.

The bundled map has 85 measurement topics. Four metadata values stay MQTT-only
(`api_date`, `inverter_date`, `serial_no` and `firmware_version`). The remaining
81 have discovery entries. Discovery identifiers omit the inverter serial.
Avoid multiple discovery publishers with the same IDs in one HA instance.

### Dashboard templates

| Theme | Dashboard YAML | Background |
| --- | --- | --- |
| Standard | [View template](../templates/hass-dashboard.yaml) | [PV background](../templates/PV_background.png) |
| Blue | [View template](../templates/hass-dashboard-blue.yaml) | [Blue PV background](../templates/PV_background-blue.png) |

Copy a template into a separate test dashboard. The templates use
`/local/PV_background.png` and `/local/PV_background-blue.png`. Place the
matching image in your Home Assistant www directory or adjust the path.
Adapt entity IDs to your instance before using it. Existing dashboard names and layouts
are installation-specific.

## evcc

The [evcc meter snippet](../templates/evcc.yaml) references grid power, solar
power, battery power and battery charge. Copy only the relevant meter sections.
Replace the serial placeholder, match your MQTT prefix and verify the direction
of power flow against live readings. Keep your existing broker configuration.
