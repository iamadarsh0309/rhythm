# Contract, browser and resource tests

- Use Playwright locators by role and accessible name. Check refresh and
  persisted values; avoid explicit sleeps or dependency on test order.
- Cover empty states, invalid shapes, CSRF, unauthorized scope, pagination,
  and exhausted quotas. Use isolated, fictional data and unique test names.
- Measure a defined sample size, response status and latency. Keep test
  concurrency and API calls bounded. Report environmental limitations.
