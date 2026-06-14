# Architectural Design Document — `payments/processor.py`

## 1. Module Boundary

**Responsibility statement:**
`payments/processor.py` is the single authoritative point for initiating payment charges, issuing refunds, recording transactions to the database, and retrieving payment history for a user. It owns the complete lifecycle of a payment transaction from the moment a charge is requested until a result is returned to the caller.

**What this module owns:**

- Constructing the charge payload and dispatching it to the Stripe API
- Retry logic with exponential backoff for failed charge attempts
- Writing transaction records to the `transactions` database table
- Reading transaction records from the `transactions` database table
- Routing full and partial refund requests to the Stripe API

**Explicitly out of scope for this module:**

- Webhook event handling (owned by `payments/webhook.py`)
- User authentication and session management (owned by `auth/auth.py`)
- Email or SMS notification delivery (owned by `notifications/notifier.py`)
- Frontend tokenisation of card data (caller's responsibility; this module receives an already-tokenised `card_token`)
- Database schema definition or migrations
- HTTP transport to Stripe (currently stubbed in `_call_stripe_api`; intended to be replaced by a real HTTP client)
- Database connection management (currently stubbed in `_execute_query`; intended to be replaced by a real ORM or driver)
- Input validation of amounts, currencies, or user identifiers

---

## 2. API Surface

Public functions are those without a leading underscore. The two private helpers (`_call_stripe_api`, `_execute_query`) are internal implementation details and are not part of the public API.

| Function | Parameters | Return type | Purpose | Preconditions / Postconditions |
| --- | --- | --- | --- | --- |
| `process_payment` | `amount` (`int \| float`), `currency` (`str`), `card_token` (`str`), `user_id` (untyped) | `dict` with keys `success: bool`, `charge_id: str \| None`, `error: str \| None` | Attempts to charge the given card token via Stripe, with up to `MAX_RETRIES` (3) attempts. On success, records the transaction and returns the charge ID. On exhaustion of retries, returns a failure dict. | **Pre:** caller must supply a valid Stripe card token and a non-negative amount (no validation is enforced by the module). **Post:** on success, a row has been written to the `transactions` table via `record_transaction`. |
| `record_transaction` | `user_id` (untyped), `amount` (`int \| float`), `charge_id` (`str`) | `None` (implicit; return value of `_execute_query` is discarded) | Constructs and executes an `INSERT` statement to persist a transaction record. | **Pre:** called internally by `process_payment` after a successful Stripe charge; can also be called directly. `charge_id` is not validated for non-null before the write. |
| `refund_payment` | `charge_id` (`str`), `amount` (`int \| float \| None`, default `None`) | Return value of `_call_stripe_api` — a `dict` with at minimum an `"id"` key | Issues a full refund when `amount` is `None`; issues a partial refund when `amount` is provided. Delegates entirely to the Stripe `refunds` endpoint. | **Pre:** `charge_id` must correspond to an existing Stripe charge. No caller identity or authorisation check is performed by this module. |
| `get_payment_history` | `user_id` (untyped) | `list` of raw database rows (exact row schema determined by the `transactions` table) | Queries all transaction rows for the given user and returns them unfiltered. | **Pre:** `user_id` must identify a valid user. **Post:** returns all columns from the `transactions` table, including any sensitive fields present in the schema. |

**Module-level constant:**

- `MAX_RETRIES = 3` — controls the maximum number of Stripe charge attempts in `process_payment`.

---

## 3. Data Flow

### `process_payment` — primary flow

```text
Caller
  │
  │  process_payment(amount, currency, card_token, user_id)
  ▼
Build payload dict
  { amount, currency, source: card_token, metadata: { user_id } }
  │
  │  Loop: attempt in range(MAX_RETRIES)  [0, 1, 2]
  ▼
_call_stripe_api(payload, endpoint="charges")
  │
  ├── SUCCESS → charge = { "id": "ch_..." }
  │       │
  │       ▼
  │   record_transaction(user_id, amount, charge["id"])
  │       │
  │       ▼
  │   _execute_query(INSERT INTO transactions ...)
  │       │
  │       ▼
  │   return { success: True, charge_id: "ch_...", error: None }
  │                                                    │
  │                                                    ▼
  │                                                 Caller
  │
  └── EXCEPTION raised
          │
          ▼
      logger.error("Payment attempt N failed: ...")
          │
          ├── attempt < MAX_RETRIES - 1 ?
          │       YES → time.sleep(2 ** attempt)  [0 s, 1 s, 2 s]
          │              └── loop continues to next attempt
          │
          └── attempt == MAX_RETRIES - 1 (final attempt exhausted)
                  │
                  ▼
          return { success: False, charge_id: None, error: "Max retries exceeded" }
                  │
                  ▼
               Caller
```

### `refund_payment` — refund flow

```text
Caller
  │
  │  refund_payment(charge_id, amount=None)
  ▼
Build payload dict { charge: charge_id }
  │
  ├── amount is truthy → add "amount" key to payload
  │
  ▼
_call_stripe_api(payload, endpoint="refunds")
  │
  ▼
Return Stripe response dict directly to Caller
```

### `get_payment_history` — read flow

```text
Caller
  │
  │  get_payment_history(user_id)
  ▼
Build SQL string: SELECT * FROM transactions WHERE user_id = '{user_id}'
  │
  ▼
_execute_query(query)
  │
  ▼
Return raw row list to Caller (unfiltered, all columns)
```

---

## 4. Dependencies

| Name | Type | Used for |
| --- | --- | --- |
| `time` | stdlib | `time.sleep()` for exponential backoff between retry attempts; `time.time()` inside `_call_stripe_api` stub to generate a simulated charge ID |
| `logging` | stdlib | Module-level logger (`logging.getLogger(__name__)`) used for error and info messages in `process_payment`, `record_transaction`, and `_execute_query` |
| `typing.Optional` | stdlib | Imported but not currently applied to any public function signature (present in import block) |
| `_call_stripe_api` | internal (private helper) | Encapsulates the outbound HTTP call to the Stripe API; currently a stub returning a simulated charge dict. Called by `process_payment` (charges endpoint) and `refund_payment` (refunds endpoint) |
| `_execute_query` | internal (private helper) | Encapsulates database query execution; currently a stub that logs and returns an empty list. Called by `record_transaction` and `get_payment_history` |
| Stripe API | external (HTTP — stubbed) | Charge creation (`/v1/charges`) and refund issuance (`/v1/refunds`). Accessed via `_call_stripe_api`. Real implementation would use an HTTP client (e.g. `requests`) authenticated with `STRIPE_API_KEY` |
| `transactions` table | external (relational database — stubbed) | Persistent store for transaction records. Accessed via `_execute_query` for both `INSERT` (in `record_transaction`) and `SELECT` (in `get_payment_history`) operations |
