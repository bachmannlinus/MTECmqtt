"""Integration probe. Run via tests/broker_check.sh in an isolated network."""
import threading
import time
from pathlib import Path

import paho.mqtt.client as paho
from hass_int import HassIntegration
from mqtt import MQTTBridge


def wait_for(predicate, description):
    deadline = time.monotonic() + 22
    while not predicate():
        if time.monotonic() >= deadline:
            raise TimeoutError(description)
        time.sleep(0.1)


def check_birth():
    received = set()
    expected = {topic for topic, payload in hass.devices_array}
    ready = threading.Event()
    observer = paho.Client(paho.CallbackAPIVersion.VERSION2)
    observer.on_subscribe = lambda *_: ready.set()

    def collect(client, userdata, message):
        if message.payload:
            received.add(message.topic)

    observer.on_message = collect
    observer.connect("127.0.0.1")
    observer.loop_start()
    try:
        observer.subscribe("homeassistant/+/+/config")
        wait_for(ready.is_set, "observer subscription")
        observer.publish("homeassistant/status", "online")
        wait_for(lambda: expected <= received, "missing discovery after HA birth")
        print("HA online received all", len(received), "topics", flush=True)
    finally:
        observer.disconnect()
        observer.loop_stop()


hass = HassIntegration()
hass.initialize("TEST")
bridge = MQTTBridge(hass)
bridge.start()
try:
    time.sleep(1)
    assert not bridge.client.is_connected()
    Path("/sync/start").touch()
    for attempt in range(2):
        wait_for(bridge.refresh.is_set, "initial discovery on MQTT connect")
        check_birth()
        if attempt == 0:
            Path("/sync/stop").touch()
            wait_for(lambda: not bridge.client.is_connected(), "broker disconnect")
            bridge.refresh.clear()
            Path("/sync/restart").touch()
finally:
    bridge.stop()
