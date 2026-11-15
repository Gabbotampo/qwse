Based on the documentation provided, here are the precise answers to your questions:

**Q1. A key created in 2023 sends only /v2/batch calls: how many can it send in 10 minutes?**
*   **Answer:** **300 requests**.
    *   *Reasoning:* The standard budget is 600 requests. Keys created before 2024-01-01 (which includes 2023) have **half the budget** (600 / 2 = 300). Since each `/v2/batch` call counts as **5 requests**, the calculation is 300 total budget units divided by 5 units per call, resulting in 60 calls.
    *   *Correction/Refinement:* Wait, let's re-read carefully. "Every API key has a budget of 600 requests... Requests to `/v2/batch` count as 5 requests each."
    *   *Calculation:*
        1.  Base Budget: 600 "request units".
        2.  Key Type (2023): Half budget = 300 "request units".
        3.  Endpoint Cost: 5 "request units" per call.
        4.  Total Calls: 300 / 5 = **60 calls**.

**Q2. Do requests answered with 404 count against the budget? And those answered with 429?**
*   **Answer:**
    *   **404:** **Yes** (The text states requests failing with HTTP 4xx *except* 429 still consume budget).
    *   **429:** **No** (The text explicitly states requests rejected with 429 do not consume budget).

**Q3. Which header tells the client how long to wait, and what is its unit?**
*   **Answer:** The header is **`X-RateLimit-Reset`**, and its unit is **seconds**.
    *   *Note:* The documentation specifies it contains the number of seconds until budget is available, not a timestamp.

**Q4. What happens if the client retries before that time?**
*   **Answer:** The retry **extends the block by 60 seconds** each time.
    *   *Context:* This penalty applies because the client did not wait the full duration specified in the `X-RateLimit-Reset` header.