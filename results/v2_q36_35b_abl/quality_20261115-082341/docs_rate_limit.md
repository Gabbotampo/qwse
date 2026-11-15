Based on the provided documentation excerpt, here are the precise answers to your questions:

**Q1. A key created in 2023 sends only /v2/batch calls: how many can it send in 10 minutes?**
**120 requests.**
*Reasoning:* The standard budget is 600 requests per 10 minutes. Keys created before 2024-01-01 (which includes 2023) have half the budget, so their budget is 300 requests. Since each `/v2/batch` request counts as 5 requests, the key can send $300 / 5 = 120$ batch calls.

**Q2. Do requests answered with 404 count against the budget? And those answered with 429?**
*   **404 requests:** **Yes**, they count against the budget.
*   **429 requests:** **No**, they do not count against the budget.
*Reasoning:* The text states, "Requests that fail with HTTP 4xx (except 429) still consume budget; requests rejected with 429 do not." Since 404 is a 4xx status code and is not 429, it consumes budget.

**Q3. Which header tells the client how long to wait, and what is its unit?**
*   **Header:** `X-RateLimit-Reset`
*   **Unit:** Seconds
*Reasoning:* The text specifies the header is `X-RateLimit-Reset` and it contains "the number of seconds until enough budget is available again (not a timestamp)."

**Q4. What happens if the client retries before that time?**
The block is **extended by 60 seconds** each time.
*Reasoning:* The text states, "Clients MUST wait at least that long; retrying earlier extends the block by 60 seconds each time."