# Requirements Verification Questions — Module 5

Before I write the requirements, here are my questions about what we're building and my current assumptions.

## Questions

**Q1: Token structure precision**
The docstring says the token is `claim_id.decision.expires_at.signature`. Should I validate that:
- Claim IDs match the pattern `EXP-\d+` (like EXP-0035)?
- Decision is exactly "approve" or "reject" (lowercase)?
- The expiry is a reasonable-length integer (1-12 digits)?
- The signature is exactly 64 lowercase hexadecimal characters?

A. Yes, validate all four parts exactly as described  
B. Only validate the signature format, accept any text in the other three parts  
C. Validate claim ID and decision, but accept any digits for expiry  
D. Other (please describe)

**Recommended: A** — The test file shows these exact formats (`EXP-\d+`, "approve"/"reject", digits, 64 hex), and strict validation prevents confused tokens from being accepted.

[Answer]:A

---

**Q2: Expiry boundary**
When checking if a token is expired, should a token with `expires_at == now` be considered:

A. Expired (the link expired the instant that second arrived)  
B. Still valid (it expires after that second)  
C. Other (please describe)

**Recommended: A** — The test `test_an_expired_link_is_refused` checks that `expires_at = NOW` is expired, and "at or after" is the safest interpretation for time limits.

[Answer]:A

---

**Q3: Invalid token return values**
When a token is invalid (wrong format, bad signature), `check_token()` should return:

A. `("invalid", "", "")` — empty strings for claim_id and decision  
B. `("invalid", claim_id, decision)` — return the parsed values even though the token is invalid  
C. Other (please describe)

**Recommended: A** — The docstring says "For 'invalid', return '' for claim_id and decision", and the test confirms this.

[Answer]:A

---

**Q4: Database transaction control**
`record_decision()` must not commit, because approvals.py runs it inside its own transaction. Should the function:

A. Never call `conn.commit()` or `conn.rollback()` — leave all transaction control to the caller  
B. Call `conn.rollback()` on failure, but never `conn.commit()`  
C. Other (please describe)

**Recommended: A** — The docstring says "Don't commit", and the caller manages the entire transaction including rollback, so we touch nothing.

[Answer]:record_decision() is one UPDATE with WHERE claim_id = ? AND status = 'manager_review', and the row count says whether it changed a row. No separate read first. approvals.py commits; record_decision() doesn't.

---

**Q5: WHERE clause for first-click-wins**
The UPDATE that records the decision should use:

A. `WHERE claim_id = ? AND status = 'manager_review'`  
B. `WHERE claim_id = ?` (update regardless of status)  
C. `WHERE claim_id = ? AND status = 'manager_review' AND decided_by = ''`  
D. Other (please describe)

**Recommended: A** — The rules say "WHERE clause includes `status = 'manager_review'`", and that's the precise condition for "still waiting". The test verifies that claims with other statuses are never changed.

[Answer]:A

---

**Q6: Testing with expired links**
When a token is expired, `check_token()` should still return the claim_id and decision (so the user knows what link they clicked), but with outcome "expired". Is that right?

A. Yes, return `("expired", claim_id, decision)` — the user sees what they tried to do  
B. No, return `("expired", "", "")` — treat it like invalid  
C. Other (please describe)

**Recommended: A** — The test `test_an_expired_link_is_refused` verifies that an expired token returns `("expired", "EXP-0035", "reject")`, not empty strings.

[Answer]:A

---

## Assumptions

1. **HMAC-SHA256 encoding:** I'll use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()` to produce the 64-character lowercase hex signature.

2. **Parsing the token:** I'll split on `.` and expect exactly 4 parts. If there aren't 4 parts, it's invalid.

3. **Validation order in check_token():** First check the format and signature (invalid if either fails), then check the expiry (expired if at or after), then return "ok".

4. **Return value from record_decision():** The function returns a boolean: `True` if this click was first (the UPDATE changed 1 row), `False` if the claim was already decided or not waiting (the UPDATE changed 0 rows).

5. **SQL for record_decision():** `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The row count from `cursor.rowcount` tells us if it was first.

6. **No imports needed beyond the given ones:** The existing imports in links.py are `sqlite3`. I'll add `hmac` and `hashlib` at the top.

Please confirm these assumptions or correct anything that's different from what you expect.
