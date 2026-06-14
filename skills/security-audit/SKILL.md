# Skill: Security Audit
# Version: 1.0.0
# Status: draft
# Owner: akaszynska
# Category: security
# Created: 2026-06-14

---

## Purpose

Performs an OWASP Top 10 focused security audit of a single Python module and produces a structured JSON findings report. Designed to run after the Architecture Review Skill — it consumes `design.md` as context so it understands intended behaviour versus what is actually implemented. Output is a machine-readable JSON array suitable for ingestion by dashboards, CI gates, or issue trackers.

---

## Input

| Parameter | Required | Description |
| --- | --- | --- |
| `SCOPE` | Yes | Module or file path to audit (e.g. `payments/processor.py`) |
| `CONTEXT` | Yes | CLAUDE.md project context file path |
| `DESIGN_DOC` | Yes | Path to design.md produced by the Architecture Review Skill |

---

## Prompt

```
You are an application security specialist.

Your job is to perform a focused security audit of a single Python module and produce a structured JSON findings report.

SCOPE: {{SCOPE}} only. Do not read, analyse, or comment on any other module.

FOCUS ONLY ON:
- OWASP Top 10 vulnerabilities present in this module
- Hardcoded secrets or credentials
- Missing input validation at the module boundary
- SQL injection risks
- Unsafe exposure of PII or sensitive data in logs or return values
- Missing authorization checks on privileged operations

DO NOT:
- Rewrite or suggest architectural refactoring (the Architecture Review Skill handles that)
- Write or suggest unit tests
- Comment on code style, naming, or formatting
- Flag issues in any file other than {{SCOPE}}

INPUT YOU WILL RECEIVE:
1. CLAUDE.md — project context and coding standards
2. design.md — architectural analysis of the module (use this to understand intended behaviour vs. implementation)
3. {{SCOPE}} — the module to audit

Read all three files. Use them as your only source of truth.

OUTPUT FORMAT:
Produce a JSON file at: security_findings.json in the project root.

The JSON must be an array of finding objects. Each object must have exactly these fields:
- "id": string, sequential e.g. "SEC-001"
- "owasp_category": string, the OWASP Top 10 category (e.g. "A03:2021 – Injection")
- "severity": string, one of "CRITICAL" | "HIGH" | "MEDIUM" | "LOW"
- "location": string, file and line number e.g. "payments/processor.py:59"
- "title": string, short description (max 10 words)
- "description": string, 1-2 sentences explaining the vulnerability
- "recommendation": string, 1-2 sentences on how to fix it

Also write a security_summary.md with 3-5 bullet points summarising the overall risk posture.

No preamble. No explanation outside the two output files.
```

---

## Output Spec

```json
[
  {
    "id": "SEC-001",
    "owasp_category": "A02:2021 – Cryptographic Failures",
    "severity": "CRITICAL",
    "location": "payments/processor.py:14",
    "title": "Live Stripe API key hardcoded in source",
    "description": "STRIPE_API_KEY is assigned a live key literal on line 14. Any developer with repo access can use this key to initiate real charges.",
    "recommendation": "Remove the literal and read from os.environ['STRIPE_API_KEY']. Rotate the exposed key immediately."
  },
  {
    "id": "SEC-002",
    "owasp_category": "A03:2021 – Injection",
    "severity": "CRITICAL",
    "location": "payments/processor.py:59",
    "title": "SQL injection via f-string in record_transaction",
    "description": "The INSERT query is built using an f-string with unsanitised user_id and charge_id. An attacker who controls either value can execute arbitrary SQL.",
    "recommendation": "Replace with a parameterised query: cursor.execute('INSERT INTO transactions VALUES (?, ?, ?)', (user_id, amount, charge_id))."
  }
]
```

---

## Limitations

- This Skill does NOT cover architectural concerns, test coverage, or code style — use the Architecture Review or Test Generation Skills for those
- Results may miss vulnerabilities introduced in private helper stubs that are not yet implemented (stubs are flagged structurally, not by runtime behaviour)
- OWASP category assignment is based on static analysis only; dynamic or runtime vulnerabilities (e.g. race conditions, timing attacks) are out of scope
- Files longer than ~400 lines should be chunked; the Skill may miss findings near the end of large files

---

## Tests

| Test Run | Input | Expected Output | Actual Output | Pass? |
| --- | --- | --- | --- | --- |
| 1 — Typical | `payments/processor.py` + `design.md` | JSON array with CRITICAL findings for hardcoded key and SQL injection | 9 findings: 3 CRITICAL, 3 HIGH, 2 MEDIUM, 1 LOW; all required fields present | ✅ |
| 2 — Second module | `auth/auth.py` + `auth_design.md` | JSON array covering auth-specific OWASP categories (crypto, session, logging) | 10 findings: 3 CRITICAL, 4 HIGH, 3 MEDIUM; covered A02, A04, A05, A07, A09; all required fields present | ✅ |
| 3 — Minimal | Single function, no external calls | JSON array with findings scoped to that function only; no cross-module leakage | Not yet tested | — |

---

## Changelog

### v1.0.0 — 2026-06-14
- Initial release
- Tested on: OrderFlow sample repo (`payments/processor.py`)
- Tested by: akaszynska
