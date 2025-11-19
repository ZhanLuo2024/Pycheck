import argparse
import sys

from runner import run_tests
from reporter import save_results_json, generate_html_report



# 命令參數解析
def parse_args():
    parser = argparse.ArgumentParser(description="Pycheck test runner")
    parser.add_argument("--env", required=True, help="Environment name")
    parser.add_argument("--config", default="config.yaml", help="Path to config")
    return parser.parse_args()

# 主程式入口
def main() -> None:
  args = parse_args()

  try:
    results = run_tests(args.config, args.env)
  except Exception as exc:
    print(f"[ERROR] {exc}")
    sys.exit(1)

  # Save JSON
  json_file = save_results_json(results)
  print(f"JSON saved: {json_file}")

  # save HTML
  html_file = generate_html_report(results)
  print(f"HTML saved: {html_file}")

  # Summary
  print("")
  if all(r["passed"] for r in results):
    print("All tests passed")
    sys.exit(0)
  else:
    print("Some test failed")
    sys.exit(1)

# python entry point
if __name__ == "__main__":
  main()