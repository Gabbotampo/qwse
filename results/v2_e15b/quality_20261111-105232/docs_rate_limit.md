**Q1.** A key created in 2023 sends only `/v2/batch` calls: how many can it send in 10 minutes?

- Keys created before 2024-01-01 have **half the budget**.
- The standard budget is **600 requests** per 10-minute window.
- Half of that is **300 requests**.
- Each `/v2/batch` call counts as **5 requests**.
- So, the number of `/v2/batch` calls allowed is:  
  $ \frac{300}{5} = 60 $.

**Answer: 60**

---

**Q2.** Do requests answered with 404 count against the budget? And those answered with 429?

- Requests that fail with **HTTP 4xx (except 429)** still consume budget.
- Requests rejected with **429** do **not** consume budget.

**Answer:**  
- **404** counts against the budget.  
- **429** does **not** count against the budget.

---

**Q3.** Which header tells the client how long to wait, and what is its unit?

- The header `X-RateLimit-Reset` tells the client how long to wait.
- The value is the **number of seconds** until the budget is available again.

**Answer:**  
- Header: `X-RateLimit-Reset`  
- Unit: **seconds**

---

**Q4.** What happens if the client retries before that time?

- Clients **MUST wait at least** the time specified in `X-RateLimit-Reset`.
- If they retry **earlier**, the block is **extended by 60 seconds** each time.

**Answer:**  
- The block is extended by **60 seconds** each time the client retries before the specified time.