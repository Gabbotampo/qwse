**Q1.** A key created in 2023 sends only `/v2/batch` calls: how many can it send in 10 minutes?  
**Answer:** 60 requests.  
- Each `/v2/batch` call counts as 5 requests.  
- The key has half the budget (300 requests) due to being created before 2024-01-01.  
- Therefore, 300 / 5 = **60** requests can be sent in 10 minutes.

---

**Q2.** Do requests answered with 404 count against the budget? And those answered with 429?  
**Answer:**  
- Requests answered with **404** count against the budget.  
- Requests answered with **429** do **not** count against the budget.

---

**Q3.** Which header tells the client how long to wait, and what is its unit?  
**Answer:**  
- The header `X-RateLimit-Reset` tells the client how long to wait.  
- Its unit is **seconds**.

---

**Q4.** What happens if the client retries before that time?  
**Answer:**  
- If the client retries before the time specified in `X-RateLimit-Reset`, the block is extended by **60 seconds** each time.