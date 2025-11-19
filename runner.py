import requests
from typing import Any, Dict, List
from datetime import datetime

from config_loader import get_environment_config, load_config


def build_url(base_url: str, path: str) -> str:
  if base_url.endswith("/") and path.startswith("/"):
    url = base_url[:-1] + path
  elif (not base_url.endswith("/")) and (not path.startswith("/")):
    url = base_url + "/" + path
  else:
    url = base_url + path

  return url


def run_single_test(env_name: str, base_url: str, test_config: Dict[str: Any]) -> Dict[str: Any]:
  name = test_config.get("name", "unnamed")
  path = test_config.get("path")
  method = test_config.get("method", "GET").upper()
  expected_status = test_config.get("expected_status")
  expected_json_keys = test_config.get("expected_json_keys")

  url = build_url(base_url, path)

  passed = False
  status_code = None
  error_message = None

  try:
    response = requests.request(method=method, url=url, timeout=5)
    status_code = response.status_code

    if expected_status is not None:
      if status_code != expected_status:
        error_message = f"expected {expected_status}, got {status_code}"
      else:
        passed = True

    if passed and expected_json_keys is not None:
      try:
        json_body = response.json()

        for key in expected_json_keys:
          if key not in json_body:
            passed = False
            error_message = f"missing json key: '{key}'"
            break
      except ValueError:
        passed = False
        error_message = "response is not valid JSON"

  except requests.RequestException as exc:
    passed = False
    error_message = f"request error: {exc}"

  
  result = {
    "timestamp": datetime.utcnow().isoformat(),
    "environment": env_name,
    "name": name,
    "path": path,
    "method": method,
    "expected_status": expected_status,
    "status_code": status_code,
    "expected_json_keys": expected_json_keys,
    "passed": passed,
    "error_message": error_message,
  }

  return result


def run_tests(config_path: str, env_name: str) -> List[Dict[str, Any]]:
  config = load_config(config_path)
  env_config = get_environment_config(config, env_name)

  base_url = env_config.get("base_url")
  tests = env_config.get("tests", [])

  if base_url is None:
    raise ValueError(f"environment '{env_name}' missing base_url")
  
  results = []

  for test in tests:
    result = run_single_test(env_name, base_url, test)
    results.append(result)

  return results