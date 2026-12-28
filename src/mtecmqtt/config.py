""" 
Read YAML config files
(c) 2024 by Christian Rödel 
"""
import yaml
import os
import sys
import logging
from pathlib import Path

if __package__:
  from .update_config import resolve_config
else:
  from update_config import resolve_config


def read_yaml(path):
  try:
    with path.open(encoding="utf-8") as stream:
      values = yaml.safe_load(stream)
  except yaml.YAMLError:
    raise ValueError(f"Invalid YAML in {path}") from None
  if values is None:
    return {}
  if not isinstance(values, dict):
    raise ValueError(f"Expected a mapping in {path}")
  return values


def init_config():
  defaults = read_yaml(Path(__file__).with_name("defaults.yaml"))
  config_home = os.environ.get("XDG_CONFIG_HOME") or os.environ.get("APPDATA")
  paths = [Path.cwd() / "config.yaml"]
  if config_home:
    paths.append(Path(config_home) / "mtecmqtt" / "config.yaml")
  paths.append(Path.home() / ".config" / "mtecmqtt" / "config.yaml")
  overrides = next((read_yaml(path) for path in paths if path.is_file()), {})
  return resolve_config(defaults, overrides, os.environ)


def init_register_map():
  BASE_DIR = os.path.dirname(__file__) # Base installation directory
  try:
    fname_regs = os.path.join(BASE_DIR, "registers.yaml")
    with open(fname_regs, 'r', encoding='utf-8') as f_regs:
      r_map = yaml.safe_load(f_regs)
  except IOError as err:
    logging.fatal("Couldn't open registers YAML file: {}".format(str(err)))
    sys.exit(1)
  except yaml.YAMLError as err:
    logging.fatal("Couldn't read config YAML file {}: {}".format(fname_regs, str(err)) )
    sys.exit(1)
    
  # Syntax checks 
  register_map = {}
  p_mandatory = [
    "name", 
  ]
  p_optional = [ 
    # param, default
    [ "length", None ], 
    [ "type", None ],
    [ "unit", "" ],
    [ "scale", 1 ],
    [ "writable", False ],
    [ "mqtt", None ],
    [ "group", None ],
  ] 
  register_groups = []

  for key, val in r_map.items():
    # Check for mandatory paramaters
    for p in p_mandatory: 
      error = False
      if not val.get(p):
        logging.warning("Skipping invalid register config: {}. Missing mandatory parameter: {}.".format( key, p ))
        error = True
        break

    if not error: # All madatory parameters found   
      item = val.copy()  
      # Check optional parameters and add defaults, if not found
      for p in p_optional:  
        if not item.get(p[0]):
          item[p[0]] = p[1]
      register_map[key] = item # Append to register_map
      if item["group"] and item["group"] not in register_groups:
        register_groups.append(item["group"]) # Append to group list
  return register_map, register_groups

#----------------------------------------
logging.basicConfig( level=logging.INFO, format="[%(levelname)s] %(filename)s: %(message)s" )


cfg = init_config()
register_map, register_groups = init_register_map()
