# Requirements: Module 5 — Signed Links and First Click Wins

## Goal

Implement four functions in `links.py` to create and validate signed approval links using HMAC-SHA256, and record the manager's decision exactly once using a guarded database UPDATE. This ensures links cannot be forged and only the first click counts, even if two requests arrive simultaneously.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signature (sign function)
The `sign()` function must create an HMAC-SHA256 signature of the payload string using the given key, and return it as 64 lowercase hexadecimal characters. The payload is encoded as UTF-8 before signing.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` verifies the signature for "EXP-0035.approve.1800172800" with a known key matches the expected 64-character hex string, that different payloads and keys produce different signatures, and that all characters are lowercase hex digits.

### FR2: Build a signed token (make_token function)
The `make_token()` function must build a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts joined by dots.

**Test:** `test_a_good_link_works` verifies a token starts with "EXP-0035.approve." and has exactly 3 dots, and that `check_token()` accepts it as valid.

### FR3: Validate token format and signature (check_token function)
The `check_token()` function must validate the token's format and signature:
- Split the token on `.` and expect exactly 4 parts
- Validate claim_id matches pattern `EXP-\d+` (like EXP-0035)
- Validate decision is "approve" or "reject" (lowercase)
- Validate expires_at is 1-12 digits
- Validate signature is exactly 64 lowercase hex characters
- Recompute the signature for the first three parts and compare it to the token's signature using `hmac.compare_digest()`, never `==`

If any validation fails, return `("invalid", "", "")`. Timing-safe comparison prevents an attacker from learning how much of a forged signature was correct.

**Test:** `test_a_changed_letter_is_refused` verifies that changing any character in the signature, claim ID, decision, or expiry returns "invalid". `test_a_link_signed_with_another_key_is_refused` verifies wrong-key signatures are refused. `test_a_badly_formed_token_is_refused` verifies malformed tokens return "invalid".

### FR4: Check token expiry (check_token function)
After validating format and signature, `check_token()` must check if the token is expired: if `now >= expires_at`, return `("expired", claim_id, decision)`. A token expires the instant that second arrives (at or after means expired).

**Test:** `test_an_expired_link_is_refused` verifies a token with `expires_at = NOW - 1` returns "expired" with the claim_id and decision populated, and that `expires_at = NOW` is also expired.

### FR5: Return validation outcome (check_token function)
Return a tuple `(outcome, claim_id, decision)`:
- "invalid" with empty strings if format or signature fails
- "expired" with claim_id and decision if the token is expired
- "ok" with claim_id and decision if all checks pass

**Test:** `test_a_good_link_works` verifies a valid, non-expired token returns `("ok", "EXP-0035", "approve")`.

### FR6: Record decision atomically (record_decision function)
The `record_decision()` function must record the manager's decision only if the claim is still waiting, using one guarded UPDATE:
```sql
UPDATE claims SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```
The WHERE clause ensures only waiting claims are changed. The function returns `True` if `cursor.rowcount == 1` (this click was first), or `False` if `rowcount == 0` (already decided or not waiting). The function never commits; `approvals.py` manages the transaction.

**Test:** `test_the_first_click_records_the_decision` verifies the first call returns True and updates the status and decided_by. `test_a_second_click_changes_nothing` verifies the second call returns False and leaves the row unchanged. `test_a_claim_that_is_not_waiting_is_never_changed` verifies claims with other statuses are never updated.

## Guardrails

**G1: Signatures use timing-safe comparison**
Signatures must be compared with `hmac.compare_digest()`, never with `==`. String comparison with `==` takes different amounts of time depending on where the first mismatch occurs, potentially revealing information to an attacker about how much of their forged signature was correct.

**Code enforcement:** `check_token()` uses `hmac.compare_digest(computed_signature, token_signature)` to compare the recomputed signature with the one in the token.

**G2: First click wins, guaranteed by database constraint**
The decision is recorded with one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`. Two simultaneous clicks on Approve and Reject cannot both succeed because the first UPDATE changes the status from `manager_review`, making the second UPDATE's WHERE clause false. The row count immediately reveals whether this click was first, with no race condition.

**Code enforcement:** `record_decision()` uses one UPDATE with `WHERE claim_id = ? AND status = 'manager_review'` and returns `cursor.rowcount == 1`. No separate read-then-write that could allow both clicks to pass.

**G3: Transaction control belongs to the caller**
`record_decision()` never calls `conn.commit()` or `conn.rollback()`. The caller (`approvals.py`) runs the function inside its own transaction and handles commit or rollback. This allows the caller to coordinate multiple operations (updating both `claims` and `approval_requests` tables) in one atomic transaction.

**Code enforcement:** `record_decision()` contains no call to `commit()` or `rollback()`.

**G4: Token validation is strict**
Every part of the token is validated: claim ID pattern, decision keyword, expiry digits, signature format. This prevents confused or malformed tokens from being accepted. An invalid token returns empty strings for claim_id and decision, ensuring the caller never acts on unvalidated data.

**Code enforcement:** `check_token()` validates all four parts before computing the signature, and returns `("invalid", "", "")` if any part fails validation.
