# Security Review — `auth/auth.py`
**Reviewed:** 2026-06-14 | **Reviewer:** Security Audit Skill v1.0.0

---

## Summary

Honestly, this module needs significant work before it should be anywhere near production. The core problems aren't subtle edge cases — they're foundational. Passwords are hashed with MD5 (which is not a password hashing algorithm), session tokens are generated from predictable inputs, and — most critically — every failed login attempt writes the user's plain-text password to the application log. That last one alone is a data breach waiting to happen.

On top of that, sessions never expire, the secret key is hardcoded in the source file, and the auth decorator doesn't actually check what a user is allowed to *do*, only whether they're logged in at all.

The good news: all of these are fixable with well-understood patterns (bcrypt, `secrets.token_urlsafe`, expiry checks). Nothing here requires rethinking the module's design — it just needs to use the right tools.

---

## Findings

### CRITICAL

**SEC-001 — MD5 used for password hashing** (`auth.py:33`)

MD5 is a general-purpose hash function, not a password hashing algorithm. It's extremely fast, which is exactly what you don't want — attackers can test billions of candidates per second with consumer GPU hardware. If someone gets hold of the hash store, recovering the original passwords is a matter of minutes, not years.

*Fix:* Replace `hashlib.md5` with `bcrypt` or `argon2-id`. These are deliberately slow and include a built-in salt.

---

**SEC-002 — MD5 used for session token generation** (`auth.py:83`)

Session tokens are produced by MD5-hashing a string built from `user_id`, `time.time()`, and the hardcoded secret key. This combines a broken hash function with low-entropy, guessable inputs. An attacker who knows a user's ID and approximate login time could brute-force candidate tokens in a reasonable timeframe — especially since the secret key is also exposed in source (see SEC-005).

*Fix:* Use `secrets.token_urlsafe(32)`. It's one line and draws directly from the OS cryptographic RNG.

---

**SEC-004 — Plain-text password written to the log on failed login** (`auth.py:39`)

This one is straightforward and severe. Every time someone types their password incorrectly, it gets written to the application log verbatim. Logs are frequently shipped to aggregation services, stored on shared infrastructure, and retained for months. This turns every typo into a potential credential leak.

*Fix:* Remove `password` from the log message entirely. Log the username and the event — never credential material.

---

### HIGH

**SEC-005 — Secret key hardcoded in source** (`auth.py:18`)

`SECRET_KEY = "super_secret_key_do_not_share"` — the comment is doing a lot of heavy lifting here. Anyone with repo access has this key, it can't be rotated without a code change, and CI logs may expose it further.

*Fix:* `os.environ['AUTH_SECRET_KEY']`, raise a clear error at startup if it's missing.

---

**SEC-006 — Sessions never expire** (`auth.py:47–52`)

`validate_session` returns the session dict if the token exists, full stop. The `created_at` timestamp is stored but never checked. A stolen token is valid permanently — there's no window where revocation or re-authentication kicks in.

*Fix:* Add a max-age check: `if time.time() - session['created_at'] > SESSION_TTL: return None`.

---

**SEC-003 — Token entropy relies on `time.time()`** (`auth.py:82`)

Even setting aside the MD5 issue, using a wall-clock timestamp as part of the token seed is a problem. It's observable and guessable. Combined with a known user ID and a leaked secret key, the space of possible tokens for a given login is much smaller than it should be.

*Fix:* Absorbed by SEC-002 — switch to `secrets.token_urlsafe` and this goes away entirely.

---

**SEC-009 — The user lookup stub always succeeds** (`auth.py:86–94`)

`_get_user_by_username` returns a populated user dict for every input, including empty strings and usernames that don't exist. It's marked as a stub, but it sits on the authentication critical path. If this reaches production without being replaced, every login attempt succeeds.

*Fix:* Add a `raise NotImplementedError("Replace stub before production")` guard that fails loudly outside test environments.

---

### MEDIUM

**SEC-007 — No input validation on username or password** (`auth.py:21–44`)

Empty strings, 10,000-character inputs, and null bytes are all accepted without complaint. Given the stub behavior in SEC-009, an empty username currently authenticates successfully.

*Fix:* Reject empty values and enforce a reasonable max length (e.g. 256 chars) before any hashing or DB lookup.

---

**SEC-008 — Authorization header parsing is too loose** (`auth.py:69`)

`.replace("Bearer ", "")` strips every occurrence of the substring, not just a leading prefix. A header like `Bearer Bearer <token>` passes through partially processed. A token submitted without the `Bearer ` prefix also slips through to `validate_session`.

*Fix:* Parse strictly — split on one space, verify the scheme is exactly `Bearer`, reject anything else.

---

**SEC-010 — `require_auth` provides no authorization, only authentication** (`auth.py:63–75`)

The decorator confirms a valid session exists and injects `user_id` into the request — that's it. There's no concept of roles, scopes, or resource ownership. Every authenticated user has implicit access to every decorated route.

*Fix:* Accept optional `roles` or `scopes` arguments and verify the session payload includes them before calling the wrapped handler.
