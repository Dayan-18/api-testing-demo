# API Testing Demo (pytest + requests)

Demo project for the article **"API Testing Frameworks Compared — and a Real Suite with Pytest + Requests"**.

- `test_api.py` — 14 tests against the public [JSONPlaceholder](https://jsonplaceholder.typicode.com) API: status codes, JSON schema, error handling, response time, query params, POST/PUT/DELETE, and parametrized cases
- `.github/workflows/api-tests.yml` — GitHub Actions workflow: runs the suite on every push/PR **and daily at 06:00 UTC**

## Run locally

```bash
pip install -r requirements.txt
pytest test_api.py -v
```

To point the suite at another environment:

```bash
API_BASE_URL=https://staging.example.com pytest test_api.py -v
```
