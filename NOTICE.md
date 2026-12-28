# Attribution and changes

This community edition is based on [MTECmqtt by Christian Rödel](https://github.com/croedel/MTECmqtt).
The upstream project supplies the Modbus implementation, register map,
MQTT and Home Assistant integration, command-line tools, dashboard artwork
and integration templates. Original copyright notices are retained.

The upstream [GNU Lesser General Public License, version 3](LICENSE)
incorporates the [GNU General Public License, version 3](COPYING).
The source code for the modified bridge is included in this repository.

## Changes in this distribution · 2026-12-28

- Package the bridge as a Docker image and provide Compose examples.
- Load typed configuration before startup and keep runtime files read-only.
- Retry inverter initialization and restore MQTT subscriptions and discovery
  after reconnects. Keep the existing inverter topic layout.
- Update the installer, package imports, dependencies, tests and guides.
- Use site-independent dashboard image paths and omit personal contact
  details from package metadata.
