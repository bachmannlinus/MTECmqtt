import json
import os
import unittest
from threading import Event
from unittest.mock import Mock, patch

import config
import mtec_mqtt as app
from mqtt import MQTTBridge


class StartupTests(unittest.TestCase):
    def test_first_run_and_legacy_intervals(self):
        env = dict(HASS_ENABLE="False", HASS_BIRTH_GRACETIME="15", MQTT_DISABLE="0",
                   REFRESH_DAY_M="3", REFRESH_NOW_S="7", REFRESH_TOTAL="20",
                   REFRESH_TOTAL_M="5", MQTT_PORT="1884", MQTT_PASSWORD="  example  ")
        with patch.dict(os.environ, env, clear=True):
            settings = config.init_config()
        self.assertIs(settings["HASS_ENABLE"], False)
        self.assertIs(settings["MQTT_DISABLE"], False)
        self.assertEqual(settings["HASS_BIRTH_GRACETIME"], 15)
        self.assertEqual(settings["MQTT_PORT"], 1884)
        self.assertEqual(settings["REFRESH_DAY"], 180)
        self.assertEqual(settings["REFRESH_TOTAL"], 20)
        self.assertEqual(settings["REFRESH_NOW"], 7)
        self.assertEqual(settings["MQTT_PASSWORD"], "  example  ")

    def test_bad_values_hide_input(self):
        for key in ("HASS_ENABLE", "HASS_BIRTH_GRACETIME", "REFRESH_NOW"):
            with self.subTest(key=key), patch.dict(os.environ, {key: "invalid-value"}):
                with self.assertRaises(ValueError) as caught:
                    config.init_config()
                self.assertIn(key, str(caught.exception))
                self.assertNotIn("invalid-value", str(caught.exception))

    def test_register_decode_and_poll(self):
        api = app.MTECmodbusAPI()
        api.modbus_client = Mock()
        api.modbus_client.read_holding_registers.side_effect = (
            lambda address, count, slave: Mock(registers=[0x4142] * count, isError=lambda: False)
        )
        with patch.object(api, "connect", return_value=True):
            stop = Event()
            with patch.object(stop, "wait", side_effect=lambda seconds: stop.set()):
                self.assertEqual(app.wait_for_inverter(api, stop), "AB" * 8)
        for group in ("now-base", "now-grid", "now-inverter", "now-backup",
                      "now-battery", "now-pv", "day", "total"):
            with self.subTest(group=group):
                self.assertTrue(app.read_MTEC_data(api, group))
        api.disconnect()

    def test_inverter_not_ready(self):
        api = Mock()
        api.connect.side_effect = [False, True, True]
        stop = Mock()
        stop.is_set.return_value = False
        with patch.object(app, "read_MTEC_data", side_effect=[{}, {"serial_no": {"value": "TEST"}}]):
            self.assertEqual(app.wait_for_inverter(api, stop), "TEST")
        self.assertEqual(stop.wait.call_count, 2)
        self.assertEqual(api.disconnect.call_count, 2)

    def test_shutdown_while_waiting(self):
        api = Mock()
        api.connect.return_value = False
        stop = Event()
        with patch.object(stop, "wait", side_effect=lambda seconds: stop.set()):
            self.assertIsNone(app.wait_for_inverter(api, stop))
        api.connect.assert_called_once()

    @patch.dict(config.cfg, MQTT_TOPIC="pv", HASS_BASE_TOPIC="ha")
    def test_reconnect_resubscribes_and_stop_keeps_entities(self):
        hass = app.HassIntegration()
        hass.initialize("TEST")
        bridge = MQTTBridge(hass)
        client = bridge.client = Mock()
        client.publish.return_value.rc = 0
        for attempt in range(2):
            bridge.on_connect(client, None, None, Mock(is_failure=False), None)
            client.subscribe.assert_called_with("ha/status")
            self.assertTrue(bridge.refresh.is_set())
            bridge.refresh.clear()
        bridge.stop()
        self.assertEqual(client.subscribe.call_count, 2)
        self.assertGreater(len(hass.devices_array), 0)
        self.assertEqual(client.publish.call_count, 2 * len(hass.devices_array))
        for call in client.publish.call_args_list:
            topic, payload = call.args
            self.assertTrue(topic.startswith("ha/"))
            data = json.loads(payload)
            if "state_topic" in data:
                self.assertTrue(data["state_topic"].startswith("pv/TEST/"))

    @patch.dict(config.cfg, MQTT_DISABLE=True)
    def test_disabled(self):
        bridge = MQTTBridge()
        bridge.start()
        self.assertIsNone(bridge.client)
        bridge.stop()

    def test_refresh_after_reconnect(self):
        stop = Event()
        bridge = MQTTBridge()
        cycles = []

        def advance(_):
            cycles.append(None)
            if len(cycles) == 2:
                bridge.refresh.set()
            if len(cycles) == 3:
                stop.set()

        with patch.object(stop, "wait", side_effect=advance), \
             patch.object(app, "read_MTEC_data", return_value={"example": 1}) as read, \
             patch.object(bridge, "publish"):
            app.poll(None, bridge, "TEST", stop)
        self.assertEqual([c.args[1] for c in read.call_args_list].count("config"), 2)
