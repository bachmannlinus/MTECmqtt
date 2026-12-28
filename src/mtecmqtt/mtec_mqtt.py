#!/usr/bin/env python3
"""
MQTT server for M-TEC Energybutler reading modbus data
(c) 2024 by Christian Rödel 
"""

if __package__:
  from .config import cfg, register_map
  from .mqtt import MQTTBridge
  from .MTECmodbusAPI import MTECmodbusAPI
  from .hass_int import HassIntegration
else:
  from config import cfg, register_map
  from mqtt import MQTTBridge
  from MTECmodbusAPI import MTECmodbusAPI
  from hass_int import HassIntegration

import logging
#FORMAT = '%(asctime)s [%(levelname)s] %(message)s'
FORMAT = '[%(levelname)s] %(message)s'
logging.basicConfig(format=FORMAT, level=logging.INFO)

from datetime import datetime, timedelta
from threading import Event
import signal

# read data from MTEC modbus
def read_MTEC_data( api, group ):
  logging.debug("Reading registers for group: {}".format(group))
  registers = api.get_register_list( group )
  now = datetime.now()
  data = api.read_modbus_data(registers=registers)
  pvdata = {}
  try: # assign all data
    for register in registers:
      item = register_map[register]
      if item["mqtt"]:
        if register.isnumeric():  
          pvdata[item["mqtt"]] = data[register]
        else: # non-numeric registers are deemed to be calculated pseudo-registers  
          if register == "consumption":  
            pvdata[item["mqtt"]] = data["11016"]["value"] - data["11000"]["value"]  # power consumption 
          elif register == "consumption-day":
            pvdata[item["mqtt"]] = data["31005"]["value"] + data["31001"]["value"] + data["31004"]["value"] - data["31000"]["value"] - data["31003"]["value"]  # power consumption 
          elif register == "autarky-day":
            pvdata[item["mqtt"]] = 100*(1 - (data["31001"]["value"] / pvdata["consumption_day"])) if pvdata["consumption_day"]>0 else 0
          elif register == "ownconsumption-day":
            pvdata[item["mqtt"]] = 100*(1-data["31000"]["value"] / data["31005"]["value"]) if data["31005"]["value"]>0 else 0
          elif register == "consumption-total":
            pvdata[item["mqtt"]] = data["31112"]["value"] + data["31104"]["value"] + data["31110"]["value"] - data["31102"]["value"] - data["31108"]["value"]  # power consumption 
          elif register == "autarky-total":
            pvdata[item["mqtt"]] = 100*(1 - (data["31104"]["value"] / pvdata["consumption_total"])) if pvdata["consumption_total"]>0 else 0
          elif register == "ownconsumption-total":
            pvdata[item["mqtt"]] = 100*(1-data["31102"]["value"] / data["31112"]["value"]) if data["31112"]["value"]>0 else 0
          elif register == "api-date":    
            pvdata[item["mqtt"]] = now.strftime("%Y-%m-%d %H:%M:%S") # Local time of this server
          else:  
            logging.warning("Unknown calculated pseudo-register: {}".format(register))

          if isinstance(pvdata[item["mqtt"]], float) and pvdata[item["mqtt"]] < 0: # Avoid to report negative values, which might occur in some edge cases  
            pvdata[item["mqtt"]] = 0 
 
  except Exception as e:
    logging.warning("Retrieved Modbus data is incomplete: {}".format(str(e)))
    return None
  return pvdata

#----------------------------------
def write_to_MQTT(pvdata, base_topic, publish):
  for param, data in pvdata.items():
    value = data["value"] if isinstance(data, dict) else data
    if isinstance(value, float):
      value = cfg["MQTT_FLOAT_FORMAT"].format(value)
    elif isinstance(value, bool):
      value = str(int(value))
    publish(base_topic + param, value)


def wait_for_inverter(api, stop):
  while not stop.is_set():
    if api.connect(ip_addr=cfg["MODBUS_IP"], port=cfg["MODBUS_PORT"], slave=cfg["MODBUS_SLAVE"]):
      config = read_MTEC_data(api, "config") or {}
      serial = (config.get("serial_no") or {}).get("value")
      if isinstance(serial, str):
        serial = serial.strip("\x00 \r\n")
        if serial:
          return serial
    api.disconnect()
    logging.warning("Waiting for inverter configuration, retrying in 10 s")
    stop.wait(10)
  return None


def poll(api, bridge, serial, stop):
  base = cfg["MQTT_TOPIC"] + "/" + serial + "/"
  extended = ("now-grid", "now-inverter", "now-backup", "now-battery", "now-pv")
  index = 0
  next_read = {}
  while not stop.is_set():
    if bridge.refresh.is_set():
      bridge.refresh.clear()
      next_read.clear()
    now = datetime.now()
    for group in ("now-base", extended[index], "day", "total", "config"):
      if stop.is_set():
        return
      if group in next_read and next_read[group] > now:
        continue
      values = read_MTEC_data(api, group)
      if values:
        write_to_MQTT(values, base + group + "/", bridge.publish)
        if group in ("day", "total", "config"):
          delay = cfg["REFRESH_" + group.upper()]
          next_read[group] = datetime.now() + timedelta(seconds=delay)
    index = (index + 1) % len(extended)
    stop.wait(cfg["REFRESH_NOW"])


def main():
  stop = Event()

  def shutdown(signum, frame):
    stop.set()

  signal.signal(signal.SIGTERM, shutdown)
  signal.signal(signal.SIGINT, shutdown)
  if cfg["DEBUG"]:
    logging.getLogger().setLevel(logging.DEBUG)
  logging.info("Starting")
  api = MTECmodbusAPI()
  bridge = None
  try:
    serial = wait_for_inverter(api, stop)
    if not serial or stop.is_set():
      return
    hass = HassIntegration() if cfg["HASS_ENABLE"] else None
    if hass:
      hass.initialize(serial)
    bridge = MQTTBridge(hass)
    bridge.start()
    poll(api, bridge, serial, stop)
  finally:
    if bridge:
      bridge.stop()
    api.disconnect()
    logging.info("Exiting")


if __name__ == "__main__":
  main()
