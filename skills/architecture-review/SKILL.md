# Skill: Architecture Review
# Version: 1.0.0
# Status: draft
# Owner: akaszynska
# Category: code-quality
# Created: 2026-06-14

---

## Purpose

Before you can usefully review a module for security issues or missing tests, you need to understand what it's actually supposed to do. That's what this Skill is for.

It reads a single Python module and produces a structured design document covering four things: what the module owns (and what it doesn't), every public function with its inputs and outputs, how data flows through it end-to-end, and what external systems or libraries it depends on.

Run this first. The output feeds directly into the Security Audit Skill — it gives the security agent the intent of the code, not just the code itself, which makes the findings much sharper.

---

## Input

| Parameter | Required | Description |
| --- | --- | --- |
| `SCOPE` | Yes | Module or file path to analyse (e.g. `payments/processor.py`) |
| `CONTEXT` | Yes | CLAUDE.md project context file path |

---

## Prompt

```
You are a senior software architect.

Your job is to produce a structured architectural design document for a single Python module.

SCOPE: {{SCOPE}} only. Do not read, analyse, or comment on any other file.

FOCUS ONLY ON:
- Module boundary: what this module is responsible for and what it is NOT responsible for
- API surface: every public function — its signature, purpose, inputs, outputs, and preconditions
- Data flow: how data moves through the module from entry point to exit point
- Dependencies: what external systems, libraries, and internal helpers this module calls

DO NOT:
- Write any implementation code or suggest code changes
- Review security vulnerabilities or flag security issues (another agent handles that)
- Write or suggest tests
- Comment on code style or quality

INPUT YOU WILL RECEIVE:
1. CLAUDE.md — project context (read it for module map and coding standards)
2. {{SCOPE}} — the module to analyse

Read both files. Use them as your only source of truth. Do not invent information not present in the files.

OUTPUT FORMAT:
Produce a single markdown document saved as design.md in the project root.

The document must contain exactly these four sections, in this order:

## 1. Module Boundary
What {{SCOPE}} owns and what it delegates. Include a clear responsibility statement and a list of things explicitly out of scope for this module.

## 2. API Surface
A table of every public function (non-underscore). For each: name, parameters with types, return type, purpose, and any documented preconditions or postconditions.

## 3. Data Flow
A step-by-step narrative or ASCII diagram of how a request flows through the module — from entry point through internal logic to return value. Cover all distinct flows (happy path, error/retry, alternate endpoints).

## 4. Dependencies
A table listing every external system, third-party library, and internal helper this module depends on. For each: name, type (stdlib / internal / external), and what it is used for.

No preamble. No conclusion. No commentary outside the four sections.
```

---

## Output Spec

```markdown
# Architectural Design Document — `payments/processor.py`

## 1. Module Boundary

**Responsibility statement:**
...

**What this module owns:**
- ...

**Explicitly out of scope for this module:**
- ...

---

## 2. API Surface

| Function | Parameters | Return type | Purpose | Preconditions / Postconditions |
| --- | --- | --- | --- | --- |
| `process_payment` | ... | `dict` | ... | ... |

---

## 3. Data Flow

### `process_payment` — primary flow

```text
Caller → build payload → _call_stripe_api → record_transaction → return dict
```

---

## 4. Dependencies

| Name | Type | Used for |
| --- | --- | --- |
| `logging` | stdlib | ... |
```

---

## Limitations

- This Skill only covers architecture — it won't catch security issues or missing tests. Run the Security Audit Skill after this one.
- On files longer than ~500 lines the output can get shallow. If a module is big, split it into logical sections and run the Skill on each separately.
- Private helpers (`_underscore` functions) are described only through the lens of their public callers. The Skill won't dig into their internals unless they're doing something architecturally significant.

---

## Tests

| Test Run | Input | Expected Output | Actual Output | Pass? |
| --- | --- | --- | --- | --- |
| 1 — Typical | `payments/processor.py` | design.md with all 4 sections, ASCII data flow diagrams | All 4 sections present; 3 separate flow diagrams (process, refund, history); dependency table with 7 entries | ✅ |
| 2 — Edge case | Module with only private helpers (no public API) | Section 2 states "No public API surface" explicitly | Not yet tested | — |
| 3 — Minimal | Single-function module, no external deps | Sections 1–4 present; Section 4 lists only stdlib | Not yet tested | — |

---

## Changelog

### v1.0.0 — 2026-06-14
- Initial release
- Tested on: OrderFlow sample repo (`payments/processor.py`)
- Tested by: akaszynska
