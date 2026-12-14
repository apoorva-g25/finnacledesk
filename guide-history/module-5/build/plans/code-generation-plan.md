# Code Generation Plan: Module 5

## Implementation Steps

### Step 1: Add imports to links.py
- [x] Add `import hmac` and `import hashlib` at the top of `links.py`, after the existing `import sqlite3`

### Step 2: Implement sign() function
- [x] Replace the `raise NotImplementedError` in `sign()` with:
  - Create HMAC object: `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
  - Return the hex digest: `.hexdigest()`
  - The result is 64 lowercase hex characters

### Step 3: Implement make_token() function
- [x] Replace the `raise NotImplementedError` in `make_token()` with:
  - Build the payload from the first three parts: `f"{claim_id}.{decision}.{expires_at}"`
  - Call `sign(payload, key)` to get the signature
  - Return the four-part token: `f"{payload}.{signature}"`

### Step 4: Implement check_token() function (validation and format)
- [x] Replace the `raise NotImplementedError` in `check_token()` with validation logic:
  - Split token on `.` and check for exactly 4 parts; if not, return `("invalid", "", "")`
  - Extract the four parts: `claim_id, decision, expires_str, signature`
  - Validate claim_id matches pattern `EXP-\d+` using a regex or manual check
  - Validate decision is exactly "approve" or "reject"
  - Validate expires_str is 1-12 digits
  - Validate signature is exactly 64 lowercase hex characters
  - If any validation fails, return `("invalid", "", "")`

### Step 5: Implement check_token() function (signature verification)
- [x] Add signature verification after format validation:
  - Build the payload from the first three parts: `f"{claim_id}.{decision}.{expires_str}"`
  - Compute the expected signature: `expected = sign(payload, key)`
  - Compare using `hmac.compare_digest(expected, signature)`
  - If signatures don't match, return `("invalid", "", "")`

### Step 6: Implement check_token() function (expiry check)
- [x] Add expiry check after signature verification:
  - Parse expires_str to int: `expires_at = int(expires_str)`
  - Check if expired: `if now >= expires_at`
  - If expired, return `("expired", claim_id, decision)`
  - Otherwise, return `("ok", claim_id, decision)`

### Step 7: Implement record_decision() function
- [x] Replace the `raise NotImplementedError` in `record_decision()` with:
  - Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
  - Check the row count: `return cursor.rowcount == 1`
  - Return True if 1 row changed (first click), False if 0 rows changed (already decided or not waiting)
  - Do not call `conn.commit()` or `conn.rollback()`

### Step 8: Run module tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass

### Step 9: Run integration tests
- [x] Run `uv run pytest` and verify all earlier tests still pass
- [x] Run `uv run approvals.py list` and verify waiting claims appear with links
- [x] Run `uv run approvals.py decide "<approve_link>"` twice and verify first prints "Decision recorded: approved" and second prints "Decision already recorded"
- [x] Run `uv run check.py` and verify all checks pass

## Key Implementation Details

**Timing-safe comparison (G1):** Step 5 uses `hmac.compare_digest(expected, signature)`, never `==`, to prevent timing attacks.

**Guarded UPDATE (G2):** Step 7 uses `WHERE claim_id = ? AND status = 'manager_review'` so only waiting claims can be changed, and the row count immediately reveals if this was the first click.

**No transaction control (G3):** Step 7 never calls `commit()` or `rollback()` — the caller owns the transaction.

**Strict validation (G4):** Steps 4-5 validate every part of the token before accepting it, returning empty strings for invalid tokens.
