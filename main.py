import argparse
import json
import sys
from typing import Any, Dict, List

import requests
import yaml

# 讀取 YAML 設定
def load_config(config_path: str) -> Dict[str, Any]:
  file = open(config_path, "r", encoding="utf-8")
  config = yaml.safe_load(file)
  file.close()
  return config

# 從 config 中取出指定的 environment
def get_environment_config(config: Dict[str, Any], env_name: str) -> Dict[str, Any]:
  environments = config.get("environments")
  if environments is None:
    raise ValueError("config.yaml missing 'environments' section")
  
  env_config = environments.get(env_name)
  if env_config is None:
    raise ValueError(f"environment: '{env_name}' not found")
  
  return env_config

# 組合 base_url + path
def build_url(base_url: str, path: str) -> str:
  if base_url.endswith("/") and path.startswith("/"):
    url = base_url[:-1] + path
  elif (not base_url.endswith("/")) and (not path.startswith("/")):
    url = base_url + "/" + path
  else:
    url = base_url + path

  return url

# 執行 API 測試
def run_single_test(env_name: str, base_url: str, test_config: Dict[str, Any]) -> Dict[str, Any]:
  # 每個測試的基本欄位
  name = test_config.get("name", "unnamed")
  path = test_config.get("path")
  method = test_config.get("method", "GET").upper()
  expected_status = test_config.get("expected_status")
  expected_json_keys = test_config.get("expected_json_keys")

  # 完整 url
  url = build_url(base_url, path)

  # 初始預設值
  passed = False
  status_code = None
  error_message = None

  try:
    # 發送 HTTP 請求
    response = requests.request(method=method, url=url, timeout=5)
    status_code = response.status_code

    # 檢查 status 
    if expected_status is not None:
      if status_code != expected_status:
        error_message = (
          f"expected {expected_status}, got {status_code}"
        )
      else:
        passed = True
    
    # 檢查 JSON 欄位
    if passed and expected_json_keys is not None:
      json_ok = True
      try:
        json_body = response.json()
      except ValueError:
        json_ok = False
        error_message = "response is not valid JSON"
        passed = False
      else:
        for key in expected_json_keys:
          if key not in json_body:
            json_ok = False
            error_message = (
              f"missing json key: '{key}'"
            )
            break

        if json_ok:
          passed = True

  except requests.RequestException as exc:
    # 抓 HTTP 相關錯誤
    error_message = f"request error: {exc}"
    passed = False

  # 輸出結果到 terminal
  if passed:
    print(f"[PASS] {env_name} - {name} ({path})")
  else:
    if error_message is None:
      error_message = "unknown error"
    print(
      f"[FAIL] {env_name} - {name} ({path}) {error_message}"
    )
  
  # 回傳測試結果
  result = {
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

# 執行某個環節下所有測試
def run_tests(config_path: str, env_name: str) -> List[Dict[str, Any]]:
  # 讀取 YAML
  config = load_config(config_path)
  # 取的指定 environment
  env_config = get_environment_config(config, env_name)

  base_url = env_config.get("base_url")
  tests = env_config.get("tests", [])

  if base_url is None:
    raise ValueError(f"environment '{env_name}' missing base_url")
  
  if len(tests) == 0:
    print(f"environment {env_name} not any tests setting")
    return []
  
  results = []
  
  # 跑每一個case
  for test_config in tests:
    result = run_single_test(env_name, base_url, test_config)
    results.append(result)
  
  return results

# 命令參數解析
def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(
    description="Config-driven API test tool"
  )

  parser.add_argument(
    "--env",
    required=True,
    help="environment name, e.g. 'staging' or 'prod'",
  )

  parser.add_argument(
    "--config",
    default="config.yaml",
    help="path to config file (default: config.yaml)",
  )

  args = parser.parse_args()
  return args

# 主程式入口
def main() -> None:
  args = parse_args()

  try:
    results = run_tests(args.config, args.env)
  except Exception as exc:
    print(f"[ERROR] {exc}")
    sys.exit(1)

  all_passed = True

  for item in results:
    if not item.get("passed", False):
      all_passed = False
      break

  if all_passed:
    print("")
    print("All tests passed")
    exit_code = 0
  else:
    print("")
    print("Some tests failed")
    exit_code = 1

  sys.exit(exit_code)

# python entry point
if __name__ == "__main__":
  main()