# PS 26155 — AI-Driven Multi-Vendor Network Security Compliance Auditor
## Technical Architecture Blueprint (48-hour MVP) — working name: **NetAssure**

> No application code is included. Schemas and contracts are specification only.

---

## 1. Executive Summary

NetAssure ingests raw network configs from any vendor, turns every config line into **vendor-neutral security facts** (each carrying its raw-line evidence), and evaluates those facts with a **deterministic rule engine** mapped to multiple frameworks. AI is used only where syntax is unfamiliar: it *proposes* a mapping for an unrecognised command, an administrator *approves* it, and the approved mapping is persisted as a declarative rule in the same format the built-in vendor adapters use. Nothing the AI suggests affects a verdict until a human accepts it.

Core idea in one line: **vendors are data (mapping packs), not code; compliance is rules over a neutral model; AI is a proposal engine behind a human gate.**

Headline differentiators (all buildable in 48h): (1) human-in-the-loop unknown-syntax learning, (2) tri-state, coverage-aware verdicts (PASS / FAIL / UNKNOWN / N/A — never "missing = pass"), (3) click-through evidence chain, (4) add-a-vendor-by-YAML adapter packs, (5) tamper-evident hash-chained audit ledger (a cheap, honest nod to the "Blockchain" theme — we call it a hash chain, not a blockchain).

---

## 2. Problem Decomposition

| # | Sub-problem | Solution layer |
|---|---|---|
| 1 | Many syntaxes (indent CLI, `config/edit/set`, `set` paths, braces) | Structure parsers → generic `Statement` stream |
| 2 | Same intent, different commands | Declarative vendor mapping packs → neutral `Fact`s |
| 3 | Unseen vendor/commands | Unknown-command intelligence + human gate + persisted mappings |
| 4 | Multiple frameworks | Rules decoupled from framework refs (separate mapping file) |
| 5 | Trust | Deterministic verdicts, evidence chain, confidence, UNKNOWN state |
| 6 | Actionability | Per-vendor remediation templates (dry-run text only) |
| 7 | Auditor itself handles secrets | Redact-after-parse, local-first, schema-validated LLM I/O |

## 3. Official Requirements vs Assumptions

**From the problem statement screenshot (verified):** ID 26155; NTRO; Software; Blockchain & Cybersecurity; frameworks CIS Benchmarks, NIST SP 800-53, DISA STIGs, ISO/IEC 27001; heterogeneous vendors (firewalls/SASE, routers/switches, specialized/white-box); *list is illustrative — app should support any device config regardless of vendor*; dataset pointer: nciipc.gov.in, framework docs, vendor CLI samples.

| Item | Status |
|---|---|
| Vendor-agnostic design, any vendor/segment | **Official** |
| Four frameworks as target standards | **Official** |
| Neutral model, deterministic compliance, evidence, PDF, training loop, dashboard | **Team design / confirm vs hidden text** |
| Cisco + Fortinet + Juniper + generic unknown for MVP | **Architectural decision** |
| SQLite, FastAPI, React, local-first LLM | **Architectural decisions** |
| Verified framework control IDs for CIS/ISO | **Assumption: not available offline → placeholders** |

---

## 4. Proposed Solution

Pipeline: `Upload → Validate → Detect vendor → Structure-parse → Map to Facts (adapter pack + learned mappings) → Unrecognised-statement triage → [AI suggestion → admin review] → Rule evaluation → Findings + evidence → Scoring → Remediation → Dashboard / PDF / JSON / CSV`.

**Architectural decision:** structural parsing is generic per *syntax family* (4 parsers), while *semantic* meaning lives in YAML mapping packs per vendor. Cisco, Fortinet and Juniper are three packs; learned mappings are a fourth, user-writable pack layer. This is what makes "add a vendor" = write a pack, not touch the engine.

## 5. Architecture Overview

Single FastAPI process + SQLite file + React SPA + optional local Ollama. No microservices, no queues (audits are synchronous; 2 MB configs parse in <1 s).

## 6. Detailed Component Architecture

| Component | Responsibility | Key I/O |
|---|---|---|
| Ingestion | Validate file/paste, size/encoding checks, hash (SHA-256) for dedupe, store metadata | file → `Configuration` |
| Vendor Detector | Fingerprint → vendor/OS/syntax family + confidence | text+metadata → `Detection` |
| Structure Parsers | `indent_cli`, `fortios_block`, `junos_set` (+ brace→set flatten), `generic_kv` | text → `Statement[]` (line_no, raw, context path, tokens) |
| Mapping Engine | Apply pack rules (regex/token templates) → Facts; track which statements matched | `Statement[]` + packs → `Fact[]`, `Unrecognised[]` |
| Triage | Filter unrecognised lines to *security-relevant candidates* by keyword/context; rest counted as "unparsed" (coverage disclosure) | → `Candidate[]` |
| AI Interpreter | Suggest `{category, field, value-extraction, confidence, explanation}` | candidate → `Suggestion` |
| Mapping Store | Versioned learned mappings, conflict/duplicate checks, rollback | review actions → pack entries |
| Compliance Engine | Evaluate rule tree over facts → tri-state results | `Fact[]` + rules → `Finding[]` |
| Risk Engine | Score + coverage band | findings → scores |
| Remediation Engine | Render vendor template with params | finding → text (dry-run) |
| Reporting | PDF (ReportLab), JSON, CSV | audit → files |
| Audit Ledger | Hash-chained action log | every mutating action |

## 7. Canonical Security Baseline Model

**Choice: a flat map of `Fact` objects keyed by dotted field ID, not a nested `{field: value}` tree.**
Why: (a) every value needs provenance (evidence lines, parser, confidence, mapping id) — a bare value can't carry that; (b) a field can have multiple evidence lines (e.g., 3 `snmp-server community` lines); (c) rules address fields by string key, so adding a field never changes the schema; (d) UNKNOWN/ABSENT states are first-class; (e) trivially serializable to JSON for export. A *nested view* is generated for display only.

**Fact states** (critical for correctness):
- `PRESENT` — value derived from explicit evidence.
- `ABSENT` — adapter *covers* this field, found no evidence, and the adapter's `defaults` table says what absence means (e.g., Cisco: no `exec-timeout` ⇒ default 10 min on line vty is non-obvious → rule decides via `on_absent`).
- `UNKNOWN` — field not covered by the adapter, or low-confidence/pending mapping touched it.
- `CONFLICT` — contradictory evidence (e.g., two timeouts on different lines); rule evaluates worst case, flags it.

**Coverage declaration:** each pack lists `covers: [field ids]`. Absent + covered ⇒ ABSENT; absent + not covered ⇒ UNKNOWN. This is how "can't tell" never silently becomes PASS.

**Fact fields:** `field, value, value_type, state, category, confidence (0–1), evidence[{line_no, raw_redacted, context_path}], source {parser, pack, mapping_id, mapping_version, origin: builtin|learned}, vendor, extracted_at`.

### 8. JSON Schema (abridged, Draft 2020-12)

```json
{
  "$id": "netassure/security-state.schema.json",
  "type": "object",
  "required": ["schema_version", "device", "facts", "unrecognised", "coverage"],
  "properties": {
    "schema_version": {"const": "1.0"},
    "device": {"type": "object", "required": ["device_id", "hostname"],
      "properties": {
        "device_id": {"type":"string"}, "hostname": {"type":"string"},
        "vendor": {"type":"string"}, "model": {"type":["string","null"]},
        "os": {"type":["string","null"]}, "version": {"type":["string","null"]},
        "device_type": {"enum":["firewall","router","switch","other"]},
        "environment": {"enum":["prod","staging","lab","unknown"]},
        "detection": {"type":"object", "properties":{"method":{"type":"string"},"confidence":{"type":"number"}}}}},
    "facts": {"type":"object", "additionalProperties": {"$ref":"#/$defs/Fact"}},
    "unrecognised": {"type":"array","items":{"$ref":"#/$defs/Unrecognised"}},
    "coverage": {"type":"object","properties":{
      "total_statements":{"type":"integer"},"mapped":{"type":"integer"},
      "unrecognised_security_candidates":{"type":"integer"},"unparsed_other":{"type":"integer"}}}
  },
  "$defs": {
    "Fact": {"type":"object","required":["field","state","confidence"],
      "properties":{
        "field":{"type":"string","pattern":"^[a-z0-9_]+(\\.[a-z0-9_]+)*$"},
        "value":{},
        "value_type":{"enum":["bool","int","string","enum","list"]},
        "state":{"enum":["PRESENT","ABSENT","UNKNOWN","CONFLICT"]},
        "category":{"enum":["management","authentication","session","snmp","logging","time","services","crypto","network_policy"]},
        "confidence":{"type":"number","minimum":0,"maximum":1},
        "evidence":{"type":"array","items":{"type":"object","properties":{
          "line_no":{"type":"integer"},"raw":{"type":"string"},"context":{"type":"array","items":{"type":"string"}}}}},
        "source":{"type":"object","properties":{
          "parser":{"type":"string"},"pack":{"type":"string"},
          "origin":{"enum":["builtin","learned"]},"mapping_id":{"type":["string","null"]},"mapping_version":{"type":["integer","null"]}}}}},
    "Unrecognised": {"type":"object","properties":{
      "line_no":{"type":"integer"},"raw":{"type":"string"},"context":{"type":"array"},
      "security_relevant":{"type":"boolean"},"suggestion_id":{"type":["string","null"]}}}
  }
}
```

**Pydantic models (spec):** `Device`, `Statement(line_no, raw, context: list[str], tokens: list[str])`, `Evidence`, `Fact`, `Unrecognised`, `SecurityState`, `Rule`, `Condition` (recursive), `Finding`, `Suggestion`, `LearnedMapping` — one-to-one with the JSON above.

---

## 9. Vendor Parser Architecture

**Contract:** `Parser.parse(text) -> Statement[]` (pure, no semantics). `Pack` = YAML: `vendor, os, detect: {...}, syntax_family, covers: [...], defaults: {...}, rules: [...]`.

---

## 12. Compliance Rule Engine

**Rule schema (YAML/JSON):**
```yaml
id: MGMT-001
title: Telnet management must be disabled
intent: "Cleartext remote administration must not be available"
applies_to: {device_type: [firewall, router, switch], vendors: any}
condition: {field: mgmt.telnet.enabled, op: eq, value: false}
on_absent: FAIL | UNKNOWN | NOT_APPLICABLE | PASS_DEFAULT
on_unknown: UNKNOWN
severity: CRITICAL
weight_override: null
framework_refs: [NIST-AC17, STIG-TBV-001]
remediation: {ref: rem.mgmt.telnet_disable}
```
**Operators:** `eq, ne, gt, gte, lt, lte, in, not_in, contains, regex, exists, is_true, is_false`; **compound:** `all`, `any`, `not` (nestable); **applicability gate:** `applies_if`.
