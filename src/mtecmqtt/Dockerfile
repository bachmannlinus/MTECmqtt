FROM python:3.11-slim
WORKDIR /opt/mtecmqtt
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY config.py defaults.yaml registers.yaml update_config.py hass_int.py mqtt.py MTECmodbusAPI.py mtec_mqtt.py ./
# Keep legacy /app/config.yaml mounts without shadowing the packaged code.
WORKDIR /app
CMD ["python", "-u", "/opt/mtecmqtt/mtec_mqtt.py"]
