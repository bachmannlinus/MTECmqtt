"""Resolve runtime overrides in memory. Never write secrets to a YAML file."""

ALIASES = {
    "REFRESH_NOW": ("REFRESH_NOW_S", 1),
    "REFRESH_DAY": ("REFRESH_DAY_M", 60),
    "REFRESH_TOTAL": ("REFRESH_TOTAL_M", 60),
    "REFRESH_CONFIG": ("REFRESH_CONFIG_M", 60),
}


def resolve_config(defaults, overrides, environ):
    result = {}
    for key, default in defaults.items():
        value = environ.get(key, overrides.get(key, default))
        factor = 1
        if key in ALIASES and key not in environ:
            alias, multiplier = ALIASES[key]
            if alias in environ:
                value, factor = environ[alias], multiplier
        if isinstance(default, bool):
            normalized = str(value).strip().lower()
            if normalized not in ("true", "1", "on", "yes", "false", "0", "off", "no"):
                raise ValueError(f"{key} must be a boolean")
            value = normalized in ("true", "1", "on", "yes")
        elif isinstance(default, int):
            try:
                value = int(str(value)) * factor
            except ValueError:
                raise ValueError(f"{key} must be an integer") from None
            minimum = 0 if key in ("HASS_BIRTH_GRACETIME", "MODBUS_RETRIES", "MODBUS_SLAVE") else 1
            if value < minimum or (key.endswith("_PORT") and value > 65535):
                raise ValueError(f"{key} out of range")
        else:
            value = "" if value is None else str(value)
            if key in ("MQTT_TOPIC", "HASS_BASE_TOPIC"):
                value = value.rstrip("/")
                if not value or "+" in value or "#" in value:
                    raise ValueError(f"Invalid {key}")
        result[key] = value
    return result
