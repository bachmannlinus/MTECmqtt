![MTECmqtt — Messwerte vom M-TEC Energybutler über MQTT](docs/assets/energy-flow.svg)

[**English**](README.md) · [Docker Hub ↗](https://hub.docker.com/r/bachmannlinus/mtecmqtt/tags?name=2.0.2) · [Alle 85 Topics](docs/topics.md) · [Konfiguration](docs/configuration.md)

# MTECmqtt

MTECmqtt liest die Messwerte deines **M-TEC Energybutlers** über Modbus und sendet sie an deinen MQTT-Broker. Damit kannst du beispielsweise PV-Leistung, Netzleistung und Batterieladung in IP-Symcon anzeigen. Home Assistant ist optional.

| Image | Plattformen | Messwerte | Optionale HA-Erkennung |
| --- | --- | --- | --- |
| `bachmannlinus/mtecmqtt:2.0.2` | Linux AMD64 · ARM64 | 85 Topics in 9 Gruppen | 81 Entitäten |

## Installation mit Docker Compose

Voraussetzungen sind ein erreichbares Modbus-Gateway, ein MQTT-Broker und Docker Compose. Der Container verbindet sich ausgehend mit dem Gateway und dem Broker. Die Standardports sind 5743 und 1883. Am Docker-Host musst du dafür keine Ports freigeben.

> [!IMPORTANT]
> **Du betreibst bereits eine Instanz?** Lies vor dem Wechsel den [Abschnitt zum Update](#update-auf-202). Der Tag `latest` enthält noch die ältere Fassung.

**1.** Speichere die [Compose-Datei für Docker Hub](examples/docker/compose.yaml) als `compose.yaml` in einem neuen Verzeichnis.

**2.** Lege daneben eine private `config.yaml` an. Ersetze beide Beispieladressen durch die aus dem Container erreichbaren Ziele.

```yaml
MODBUS_IP: inverter.example.invalid
MQTT_SERVER: broker.example.invalid
HASS_ENABLE: false
```

Wenn dein Broker eine Anmeldung verlangt, ergänze `MQTT_LOGIN` und `MQTT_PASSWORD` als Zeichenketten in der lokalen Datei. Bewahre sie außerhalb der Versionsverwaltung auf. `localhost` bezeichnet im Container den Container selbst.

**3.** Führe im selben Verzeichnis folgende Befehle aus.

```sh
docker compose config --quiet
docker compose pull
docker compose up -d
docker compose logs --tail 25 mtecmqtt
```

**4.** Prüfe, ob `Connected to MQTT broker` im Protokoll erscheint. Abonniere mit einem MQTT-Client `MTEC/+/now-base/api_date`. Der Zeitstempel sollte sich bei der Standardeinstellung ungefähr alle zehn Sekunden ändern.

## IP-Symcon anbinden

Wenn IP-Symcon den MQTT-Server bereitstellt, trage dessen erreichbare Adresse bei `MQTT_SERVER` ein. Bei einem separaten Broker verwenden die Bridge und der MQTT-Client von IP-Symcon denselben Broker. Lass `HASS_ENABLE` auf `false`.

Ermittle die Seriennummer mit dem Filter `MTEC/+/now-base/#`. Ersetze `DEMO` in den folgenden Beispielen und ordne jedem Wert sein konkretes Topic zu. Die Nutzdaten bestehen jeweils aus einem Einzelwert.

| Topic | Anzeigename | Einheit |
| --- | --- | --- |
| `MTEC/DEMO/now-base/pv` | PV-Leistung | W |
| `MTEC/DEMO/now-base/battery_soc` | Batterieladung | % |
| `MTEC/DEMO/now-base/grid_power` | Netzleistung | W |
| `MTEC/DEMO/now-base/consumption` | Berechneter Hausverbrauch | W |
| `MTEC/DEMO/day/consumption_day` | Hausverbrauch heute | kWh |

Für die Netzleistung empfiehlt sich ein vorzeichenbehafteter Zahlentyp. Vergleiche die Richtung von Bezug und Einspeisung mit der Wechselrichteranzeige. Die [Topic-Referenz](docs/topics.md) enthält alle Gruppen, Register und Einheiten.

## Home Assistant optional nutzen

Setze `HASS_ENABLE: true` und verbinde Home Assistant mit demselben Broker. Standardmäßig reagiert die Bridge auf `online` unter `homeassistant/status` und sendet nach 15 Sekunden die Erkennungsdaten erneut. [Details und Dashboard-Vorlagen](docs/integrations.md#home-assistant)

## Update auf 2.0.2

1. Sichere Startdefinition, Konfiguration, bisheriges Image und gegebenenfalls das gesamte eingebundene Verzeichnis. Notiere den bisherigen Image-Digest.
2. Vergleiche eigene Skripte und Register mit dem neuen Stand. Der Programmcode liegt jetzt unter `/opt/mtecmqtt`. Binde bevorzugt nur die Konfiguration schreibgeschützt unter `/app/config.yaml` ein. Prüfe alte Startbefehle mit Verweisen auf `/app`.
3. Behalte Seriennummer, Topic-Präfix und Broker bei. Prüfe die Umgebungsvariablen, sie haben Vorrang vor der YAML-Datei. Stoppe vor dem Wechsel die alte Instanz, damit nur ein Dienst Messwerte sendet.
4. Vergleiche neue Zeitstempel, Werte und Einheiten mit dem vorherigen Stand. Bei Fehlern stoppe die neue Instanz und stelle die bisherige Definition samt Image und Konfiguration wieder her.

## Fehlersuche

| Beobachtung | Nächster Schritt |
| --- | --- |
| Nach dem Neustart fehlt der Container | `docker compose ps -a` ausführen. Docker-Autostart und `restart: unless-stopped` in der tatsächlich verwendeten Definition prüfen. |
| `Waiting for inverter configuration` | Adresse, Port, Modbus-Framing und Geräteadresse prüfen. Erst nach einer gültigen Seriennummer startet MQTT. |
| Container läuft, Messwerte fehlen | Brokeradresse, Anmeldung, Schreibrechte und `MQTT_DISABLE` prüfen. Danach den Zeitstempel unter `now-base/api_date` beobachten. |
| Nur einzelne Werte fehlen | Die fünf erweiterten Gruppen wechseln sich ab. Bei Standardwerten dauert eine Runde etwa 50 Sekunden. Tageswerte folgen etwa alle fünf Minuten. |

[Ausführliche Betriebsanleitung auf Englisch](docs/operations.md) · [Quellprojekt von Christian Rödel](https://github.com/croedel/MTECmqtt)

## Mitmachen

Du kannst [Startprobleme melden](.github/ISSUE_TEMPLATE/startup.md) oder mit der
[Anleitung für Beiträge](CONTRIBUTING.md) eine Verbesserung einreichen.
Bitte verwende erfundene Beispielwerte und teile keine privaten Konfigurationen.

[Lizenz des Ursprungsprojekts](LICENSE) · [GPL](COPYING) · [Herkunft und Änderungen](NOTICE.md)
