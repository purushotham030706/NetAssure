# NetAssure SIH Judge Demo Script

**Target Duration:** 3–5 Minutes  
**Goal:** Prove offline reliability, multi-vendor normalization, strict deterministic evidence chains, and human-in-the-loop learning.

---

### [00:00–00:30] Introduction & Problem
**Speaker:** 
"Hello Judges. Problem Statement 26155 asks for an AI-driven multi-vendor compliance auditor. The core challenge is that Cisco, Fortinet, and Juniper all use completely different syntax. Manual audits are slow, and probabilistic AI hallucinations are dangerous in cybersecurity. 

NetAssure solves this using a strictly deterministic pipeline supported by an offline Human-in-the-Loop learning engine."

---

### [00:30–01:15] Ingestion & Normalization
**Action:** Open NetAssure. Click "Upload Configuration". Select `sample_configs/demo/cisco_demo.cfg`.

**Speaker:**
"I am uploading a Cisco configuration. Instantly, NetAssure redacts all secrets before they hit the database, identifies it as Cisco IOS-XE, and computes a SHA-256 fingerprint for tamper protection.

The parser maps the proprietary syntax into standard 'Canonical Security Facts', giving us an exact coverage metric."

---

### [01:15–02:00] Deterministic Evidence Chain
**Action:** Go to the Compliance Audit view. Show the PASS / FAIL / UNKNOWN status badges. Click a FAIL finding (e.g., Telnet allowed).

**Speaker:**
"Instead of using an LLM to guess compliance, our engine evaluates the facts deterministically against NIST and CIS frameworks. 

If I click this finding, the **Evidence Inspector** gives a perfect 4-step proof chain:
1. The exact raw line of configuration.
2. The normalized security fact.
3. The exact compliance rule constraint.
4. The framework references."

---

### [02:00–02:40] Safe Remediation
**Action:** Scroll down in the Evidence Inspector to the Remediation pane. Show the "Copy Commands" button.

**Speaker:**
"For remediation, we do *not* execute code on the network automatically—that is an unacceptable risk for most enterprises. Instead, we generate deterministic, vendor-specific CLI commands labeled strictly as 'Dry Run Guidance'. The operator reviews and copies them."

---

### [02:40–03:30] Unknown Syntax Gate (Phase 6)
**Action:** Go to the "Learning Queue". Find the candidate for `aaa new-model`.

**Speaker:**
"What happens when the firmware uses a new, unknown command? 
Here, the system flagged `aaa new-model`. Rather than failing silently or hallucinating, it routes it to the **Unknown Syntax Gate**.

Our offline AI heuristics suggest mapping this to `authentication.aaa.enabled`. 
*AI suggests. Human decides.* 
I will approve this as an Administrator. This persists a new, versioned mapping rule."

**Action:** Re-run the audit on the Cisco configuration. Click the newly Passed rule. Point out the "LEARNED" provenance badge.

**Speaker:**
"Now, the coverage increases, the finding passes, and the Evidence chain transparently marks this fact's provenance as 'LEARNED' so future auditors know exactly where it came from."

---

### [03:30–04:30] Multi-Vendor Proof
**Action:** Upload `sample_configs/demo/fortigate_demo.conf` and `sample_configs/demo/juniper_demo.conf`.

**Speaker:**
"To prove vendor neutrality, I will upload a Fortinet firewall and a Juniper switch configuration. 
Notice that even though the raw text is entirely different, they map to the exact same Canonical Security Facts and are evaluated against the exact same rules."

---

### [04:30–05:00] Conclusion
**Action:** Open the System Monitor view.

**Speaker:**
"NetAssure is fully offline-capable with zero cloud dependencies. It transforms proprietary configurations into transparent, versioned security facts with an unbroken evidence chain. 

Thank you."
