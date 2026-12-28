---
name: Startup or missing readings
about: Trace a restart problem from the inverter to the MQTT subscriber
title: "[Startup] "
---

## What happened?

Describe what restarted and which readings stopped updating. Did the bridge
recover on its own? Include the approximate time and time zone.

## Deployment

- Installation method and host platform
- Image tag or digest
- Container status, exit code and restart policy
- Consumer (IP-Symcon, Home Assistant, evcc or other)
- Configuration mounted at /app/config.yaml or entire /app directory

## Last confirmed stage

- [ ] The bridge process is running.
- [ ] The inverter serial was read successfully.
- [ ] The broker connection succeeded.
- [ ] The timestamp on `MTEC/+/now-base/api_date` changes.
- [ ] The receiving application shows fresh readings.

For Home Assistant only, indicate whether the broker received the `online`
birth message and subsequent discovery messages.

## Evidence

Include only a few relevant, redacted log lines. Remove credentials, tokens,
serial numbers and private host details. Do not paste a full configuration,
environment dump or Docker inspection.
