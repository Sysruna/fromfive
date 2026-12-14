# Security Policy

## Core Security Guarantees
- **Zero-Echo Vault:** Secret values stored in the Personal Vault are referenced only by handle (`{{vault:<name>}}`) and redacted from logs and outputs.
- **Built-In HITL & Kill-Switch:** Sensitive actions (payments, outbound calls, destructive writes) require explicit user approval and halt immediately when the kill-switch is armed.

## Reporting a Vulnerability
Please open a private security advisory on GitHub rather than posting exploit details in public issues.
