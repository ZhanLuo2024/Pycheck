import yaml
from typing import Any, Dict


def load_config(config_path: str) -> Dict[str, Any]:
  file = open(config_path, "r", encoding="utf-8")
  config = yaml.safe_load(file)
  file.close()
  return config


def get_environment_config(config: Dict[str, Any], env_name: str) -> Dict[str, Any]:
  environments = config.get("environments")

  if environments is None:
    raise ValueError("config.yaml missing 'environments' section")
  
  env_config = environments.get(env_name)

  if env_config is None:
    raise ValueError(f"environment '{env_name}' not found")
  
  return env_config