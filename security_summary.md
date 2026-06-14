# Security Review Summary — `payments/processor.py`

- **Hardcoded live Stripe secret key (SEC-001, CRITICAL):** A live `sk_live_*` key is embedded directly in source code at line 14. It must be rotated immediately and replaced with an environment variable.
- **Two SQL injection vulnerabilities (SEC-002, SEC-003, CRITICAL):** Both `record_transaction` (line 59) and `get_payment_history` (line 81) build SQL strings using f-string interpolation of user-supplied values; both must be rewritten with parameterised queries.
- **Missing authorization on refund endpoint (SEC-004, HIGH):** `refund_payment` issues a Stripe refund for any charge ID with no check that the caller owns the charge, enabling any party to refund arbitrary transactions.
- **Sensitive data leaked through logs (SEC-006, SEC-007, HIGH):** The full SQL INSERT query—including user identity and financial data—is logged at INFO level in `record_transaction`, and the raw query is also logged at DEBUG level in `_execute_query`, persisting PII in plain-text log files.
- **PII over-fetched and returned unfiltered (SEC-008, MEDIUM):** `get_payment_history` uses `SELECT *`, returning all columns (including card_last4 and email) directly to callers with no field-level filtering or masking.
