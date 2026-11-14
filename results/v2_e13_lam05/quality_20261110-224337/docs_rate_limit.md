**Q1.** A key created in 2023 sends only `/v2/batch` calls: how many can it send in 10 minutes?

- Keys created before 2024-01-01 have **half the budget**.
- The standard budget is **600 requests per 10 minutes**.
- Therefore, a key created in 2023 has **300 requests per 10 minutes**.
- Since each `/v2/batch` call counts as **5 requests**, the number of `/v2/batch` calls is:
  $$
  \frac{300}{5} = 60 \text{ calls}
  $$

**Answer: 60 calls**

---

**Q2.** Do requests answered with 404 count against the budget? And those answered with 429?

- According to the documentation: "Requests that fail with HTTP 4xx (except 429) still consume budget; requests rejected with 429 do not."
- Therefore:
  - **404 requests** **do count** against the budget.
  - **429 requests** **do not count** against the budget.

**Answer: 404 requests count against the budget; 429 requests do not.**

---

**Q3.** Which header tells the client how long to wait, and what is its unit?

- The documentation states: "the header `X-RateLimit-Reset`, containing the number of seconds until enough budget is available again."

**Answer: The `X-RateLimit-Reset` header, with unit **seconds**.

---

**Q4.** What happens if the client retries before that time?

- The documentation states: "Clients MUST wait at least that long; retrying earlier extends the block by 60 seconds each time."

**Answer: Retrying earlier extends the block by 60 seconds each time.**