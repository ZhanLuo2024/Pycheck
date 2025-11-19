import json
import os
from datetime import datetime
from typing import List, Dict


def save_results_json(results: List[Dict[str, any]]) -> str:
  timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
  filename = f"results_{timestamp}.json"

  file = open(filename, "w", encoding="utf-8")
  json.dump(results, file, indent=2)
  file.close()

  return filename


def generate_html_report(results: List[Dict[str, any]]) -> str:
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"report_{timestamp}.html"

    total = len(results)
    passed = len([r for r in results if r["passed"]])
    failed = total - passed

    # Build HTML string
    html = "<html><head><title>Pycheck Report</title></head><body>"
    html += f"<h1>Pycheck Test Report</h1>"
    html += f"<p>Total Tests: {total}</p>"
    html += f"<p>Passed: {passed}</p>"
    html += f"<p>Failed: {failed}</p>"
    html += "<table border='1' cellspacing='0' cellpadding='6'>"
    html += "<tr><th>Name</th><th>Path</th><th>Status</th><th>Error</th></tr>"

    for r in results:
        color = "green" if r["passed"] else "red"
        html += (
            f"<tr>"
            f"<td>{r['name']}</td>"
            f"<td>{r['path']}</td>"
            f"<td style='color:{color};'>{'PASS' if r['passed'] else 'FAIL'}</td>"
            f"<td>{r['error_message']}</td>"
            f"</tr>"
        )

    html += "</table></body></html>"

    file = open(filename, "w", encoding="utf-8")
    file.write(html)
    file.close()

    return filename
