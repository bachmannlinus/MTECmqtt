"""MQTT connection and Home Assistant discovery.
(c) 2024 by Christian Rödel
"""
import logging
from threading import Event, Timer

import paho.mqtt.client as paho

if __package__:
  from .config import cfg
else:
  from config import cfg


class MQTTBridge:
  def __init__(self, hass=None):
    self.hass = hass
    self.status_topic = cfg["HASS_BASE_TOPIC"] + "/status"
    self.refresh = Event()
    self.timer = None
    self.client = None

  def start(self):
    if cfg["MQTT_DISABLE"]:
      return
    client = self.client = paho.Client(paho.CallbackAPIVersion.VERSION2)
    if cfg["MQTT_LOGIN"]:
      client.username_pw_set(cfg["MQTT_LOGIN"], cfg["MQTT_PASSWORD"])
    client.on_connect = self.on_connect
    client.on_connect_fail = self.on_connect_fail
    client.on_disconnect = self.on_disconnect
    client.on_message = self.on_message
    client.reconnect_delay_set(min_delay=1, max_delay=60)
    client.connect_async(cfg["MQTT_SERVER"], cfg["MQTT_PORT"], keepalive=60)
    client.loop_start()

  def on_connect_fail(self, client, userdata):
    logging.warning("MQTT broker unavailable, retrying")

  def on_connect(self, client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
      logging.warning("MQTT connection refused (%s)", reason_code)
      return
    logging.info("Connected to MQTT broker")
    if self.hass:
      client.subscribe(self.status_topic)
    self.announce()

  def announce(self):
    if self.client and self.client.is_connected():
      if self.hass:
        self.hass.send_discovery_info(self.publish)
      # Republish even slow-changing measurements after a broker or HA restart.
      self.refresh.set()

  def cancel_timer(self):
    if self.timer:
      self.timer.cancel()
      self.timer = None

  def on_disconnect(self, client, userdata, flags, reason_code, properties):
    self.cancel_timer()
    if reason_code.is_failure:
      logging.warning("Lost MQTT connection, retrying")

  def on_message(self, client, userdata, message):
    if not self.hass or message.topic != self.status_topic:
      return
    self.cancel_timer()
    if message.payload == b"online":
      delay = cfg["HASS_BIRTH_GRACETIME"]
      logging.info("Home Assistant online, announcing in %d s", delay)
      self.timer = Timer(delay, self.announce)
      self.timer.daemon = True
      self.timer.start()

  def publish(self, topic, payload):
    if not self.client:
      logging.info("%s: %s", topic, payload)
    elif self.client.is_connected():
      result = self.client.publish(topic, payload)
      if result.rc != paho.MQTT_ERR_SUCCESS:
        logging.warning("MQTT publish failed (%s)", result.rc)

  def stop(self):
    if self.client:
      self.client.disconnect()
      self.client.loop_stop()
    self.cancel_timer()
