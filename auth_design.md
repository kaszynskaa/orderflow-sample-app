# Architectural Design Document — auth/auth.py

## 1. Module Boundary

**Responsibility statement:**
`auth/auth.py` owns user authentication and HTTP session lifecycle for the OrderFlow backend. It is the single authority for issuing, validating, and revoking session tokens, and it provides a decorator that enforces authentication on individual route handlers.

**In scope:**
- Verifying a username/password pair against a stored password hash
- Generating a session token upon successful authentication
- Maintaining the in-memory session store (create, lookup, delete)
- Exposing a route-level decorator (`require_auth`) that extracts and validates a Bearer token from an HTTP `Authorization` header and injects the resolved `user_id` into the request object
- Internal helpers for token generation and simulated user lookup

**Explicitly out of scope for this module:**
- Persistent user storage or database queries (the user lookup is a stub returning a hard-coded record)
- Password storage or schema management
- Database migrations
- Token expiry or rotation policy enforcement
- Permission scoping or role-based access control (RBAC)
- Frontend or API-layer routing concerns
- Email/SMS notifications triggered by auth events (handled by `notifications/notifier.py`)
- Payment processing (handled by `payments/processor.py`)
- Stripe webhook handling (handled by `payments/webhook.py`)

---

## 2. API Surface

| Function | Parameters | Return type | Purpose | Preconditions / Postconditions |
|---|---|---|---|---|
| `login` | `username: str`, `password: str` | `Optional[str]` | Authenticates a user by comparing an MD5 hash of the supplied plain-text password against the stored hash. On success, creates a session entry in `_sessions` and returns the token. On failure, returns `None`. | Pre: `username` and `password` are non-empty strings. Post: if return value is not `None`, a corresponding entry exists in `_sessions` keyed by that token. |
| `validate_session` | `token: str` | `Optional[dict]` | Looks up the given token in the in-memory session store. Returns the session payload `{"user_id": str, "created_at": float}` if found, or `None` if the token is unknown. | Pre: `token` is a string. Post: no side effects on `_sessions`. |
| `logout` | `token: str` | `bool` | Removes the session entry for the given token from `_sessions`. Returns `True` if the token existed and was deleted, `False` if it was not found. | Pre: `token` is a string. Post: if `True` is returned, the token no longer exists in `_sessions`. |
| `require_auth` | `fn: Callable` | `Callable` (wrapper) | Decorator factory. Wraps a route handler function so that it is only invoked if a valid session token is present in the `Authorization: Bearer <token>` request header. On success, sets `request.user_id` to the resolved user ID before calling the wrapped function. On failure, returns `({"error": "Unauthorized"}, 401)` without calling the wrapped function. | Pre: the decorated function must accept `request` as its first positional argument and `request` must expose a `.headers` dict-like interface. Post: if the session is valid, `request.user_id` is populated before the inner function is called. |

---

## 3. Data Flow

### Flow 1 — Login (success)

```
Caller
  |
  | login(username, password)
  v
[login]
  |-- hashlib.md5(password.encode()).hexdigest() --> password_hash
  |
  |-- _get_user_by_username(username)
  |     |
  |     v
  |   [_get_user_by_username]  (stub DB lookup)
  |     |-- returns {"id", "username", "password_hash", "email"}
  |     v
  |   user dict
  |
  |-- compare user["password_hash"] == password_hash  --> MATCH
  |
  |-- _generate_token(user["id"])
  |     |
  |     v
  |   [_generate_token]
  |     |-- raw = f"{user_id}{time.time()}{SECRET_KEY}"
  |     |-- hashlib.md5(raw.encode()).hexdigest()
  |     v
  |   token (str)
  |
  |-- _sessions[token] = {"user_id": user["id"], "created_at": time.time()}
  |
  v
token (str)  <-- returned to caller
```

### Flow 2 — Login (failure)

```
Caller
  |
  | login(username, password)
  v
[login]
  |-- hashlib.md5(password.encode()).hexdigest() --> password_hash
  |
  |-- _get_user_by_username(username)
  |     v
  |   user dict  (or None)
  |
  |-- compare user["password_hash"] == password_hash  --> NO MATCH
  |   (or user is None)
  |
  |-- logger.warning(f"Failed login for {username} with password {password}")
  |
  v
None  <-- returned to caller
```

### Flow 3 — Session validation

```
Caller
  |
  | validate_session(token)
  v
[validate_session]
  |
  |-- _sessions.get(token)
  |     |-- token found    --> {"user_id": str, "created_at": float}
  |     |-- token not found --> None
  |
  v
session dict | None  <-- returned to caller
```

### Flow 4 — Logout

```
Caller
  |
  | logout(token)
  v
[logout]
  |
  |-- token in _sessions?
  |     |-- YES: del _sessions[token]  --> return True
  |     |-- NO:                        --> return False
  |
  v
bool  <-- returned to caller
```

### Flow 5 — Decorator usage (require_auth)

```
Definition time
  |
  | @require_auth
  | def my_route(request, ...): ...
  v
[require_auth(fn)]  --> returns wrapper function bound to fn

------------------------------------------------------------

Request time
  |
  | wrapper(request, *args, **kwargs)
  v
[wrapper]
  |
  |-- request.headers.get("Authorization", "")
  |     |-- strip "Bearer " prefix  --> token (str)
  |
  |-- validate_session(token)
  |     |-- None (invalid/missing)
  |     |     v
  |     |   return ({"error": "Unauthorized"}, 401)  <-- early exit
  |     |
  |     |-- session dict (valid)
  |           |
  |           |-- request.user_id = session["user_id"]
  |           |
  |           v
  |         fn(request, *args, **kwargs)
  |           |
  |           v
  |         (route handler return value)
  |
  v
Response  <-- returned to HTTP layer
```

---

## 4. Dependencies

| Name | Type | Used for |
|---|---|---|
| `hashlib` | stdlib | MD5 hashing of passwords (in `login`) and token generation (in `_generate_token`) |
| `time` | stdlib | Recording session creation timestamp (`created_at`) and providing the time component of token generation inputs |
| `logging` | stdlib | Emitting a `WARNING`-level log entry on failed login attempts |
| `typing.Optional` | stdlib | Type annotation for return types that may be `None` (`Optional[str]`, `Optional[dict]`) |
| `_sessions` (module-level `dict`) | internal | In-memory key-value store mapping token strings to session payload dicts; serves as the sole session persistence layer for this module |
| `SECRET_KEY` (module-level `str`) | internal | Provides a fixed secret component mixed into the token generation hash input |
| `_generate_token` | internal helper | Produces an MD5-based hex digest token from user ID, current time, and `SECRET_KEY`; called exclusively by `login` |
| `_get_user_by_username` | internal helper (stub) | Simulates a database lookup by returning a hard-coded user record keyed to the supplied username; called exclusively by `login` |
