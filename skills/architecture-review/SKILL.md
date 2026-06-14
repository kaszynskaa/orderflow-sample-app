# Skill: Architecture Review
# Version: 1.0.0
# Status: draft
# Owner: akaszynska
# Category: code-quality
# Created: 2026-06-14

---

## Purpose

Produces a structured architectural design document for a single Python module. Use this Skill before a security or test review — its output (`design.md`) serves as the input context for downstream agents. It maps module boundaries, public API surface, internal data flow, and external dependencies without touching implementation code.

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

- This Skill does NOT cover security vulnerabilities, test coverage, or code quality — use the Security Audit or Test Generation Skills for those
- Results may be incomplete on files longer than ~500 lines — chunk the file and re-run per logical section
- Private helper functions are described by their public callers only; the Skill does not document internal implementation details of helpers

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
