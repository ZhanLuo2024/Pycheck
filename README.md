# Pycheck — Config-Driven API Test Tool

Pycheck is a lightweight API testing tool written in Python.  
It uses a simple `config.yaml` file to define test cases, environments, and expected results, allowing you to run API checks without modifying any code.

This tool is suitable for:
- Basic API health checks
- Quick regression testing
- Smoke tests for staging environments
- QA / Support / DevOps portfolio projects

---

## ✨ Features

- **YAML-based configuration**  
  Add or modify test cases without touching the code.

- **Multi-environment support**  
  Easily switch between `staging`, `prod`, or custom environments.

- **HTTP validation**  
  - Check status codes  
  - Validate JSON fields (`expected_json_keys`)

- **Error-handled requests**  
  Network issues, timeouts, or HTTP failures will not crash the program.

- **Clear terminal output**  
  Shows `[PASS]` / `[FAIL]` results for each test with detailed reasons.

---

## 📁 Project Structure

```text
pycheck/
  main.py
  config.yaml
  requirements.txt
  .gitignore
  README.md

## ⚙️ Installation
It is recommended to use a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 🚀 How to Run
```bash
python main.py --env staging
```

## 🧩 Example config.yaml
```yaml
environments:
  staging:
    base_url: "https://httpbin.org"
    tests:
      - name: "Health check"
        path: "/status/200"
        method: "GET"
        expected_status: 200

      - name: "Get JSON"
        path: "/json"
        method: "GET"
        expected_status: 200
        expected_json_keys:
          - slideshow
```

## 📌 Notes
- Default request timeout is 5 seconds.
- This is an MVP version. Planned improvements include:
  - JSON result output
  - HTML reporting
  - GitHub Actions CI integration
  - Docker support