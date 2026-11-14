Q1. A key created in 2023 sends only `/v2/batch` calls: how many can it send in 10 minutes?  
**Answer:** 60 requests.  
Explanation: Keys created before 2024-01-01 have half the budget (600 requests → 300 requests). Each `/v2/batch` call counts as 5 requests, so 300 / 5 = 60 calls.

Q2. Do requests answered with 404 count against the budget? And those answered with 429?  
**Answer:** Yes, 404 counts against the budget; 429 does not.  
Explanation: The documentation states that requests failing with HTTP 4xx (except 429) consume budget, while 429 responses do not.

Q3. Which header tells the client how long to wait, and what is its unit?  
**Answer:** The `X-RateLimit-Reset` header, with the unit being seconds.  
Explanation: The header contains the number of seconds until the budget is available again.

Q4. What happens if the client retries before that time?  
**Answer:** Retrying earlier extends the block by 60 seconds each time.  
Explanation: Clients must wait at least the time specified in `X-RateLimit-Reset`; otherwise, the block period increases by 60 seconds for each premature retry.