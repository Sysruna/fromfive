# Disputes and Decision Record

This document says how a disagreement about `FromFive` (`fromfive`) is raised, decided and recorded,
so that a contested change does not depend on who spoke last in a thread.

It covers technical disputes, conformance claims, safety defaults, security findings, licensing
questions, and the use of the project name. It does not create legal rights and is not legal advice;
where a real dispute needs a lawyer, this document only says who decides the project's own next step.

## 1. What counts as a dispute

| Kind | Example | First stop |
|---|---|---|
| **Behaviour** | "The 5-minute tick calls the model when nothing changed." | Issue with a reproduction |
| **Safety default** | "The cost cap should be higher by default." | Issue; owner decision, see §5 |
| **Conformance** | "Art. 50 disclosure must be machine-readable on this channel." | Issue citing the clause (§4) |
| **Contract** | "Changing this pulse field breaks the tick loop." | Issue here, per `docs/CONTRACTS.md` §6 |
| **Security** | "A page can open the local WebSocket." | Private advisory, never a public issue |
| **Licensing** | "This file has no SPDX line." | Issue; fixed by the licence owner of that path |
| **Naming** | "The package is not `fromfive`." | Blocking issue; see §7 |

## 2. Raising it

1. Open an issue with: the exact input (rhythm, pulse, config, message), the observed output, the
   expected output, and the clause or spec file that supports the expectation. A reproduction beats a
   description.
2. Label it `dispute` and name the kind from §1.
3. Security findings do **not** go through issues. Use GitHub private security advisories
   (`SECURITY.md`). A public issue containing exploit detail is closed and the reporter is asked to
   re-file privately, with no other consequence for the reporter.

## 3. Timeline

| Stage | Window | What happens |
|---|---|---|
| Response | 7 days | A maintainer acknowledges the issue and states which branch of §1 it is |
| Comment | 14 days | Anyone may argue in the thread; the reporter may revise the proposal |
| Decision | 21 days | A maintainer writes the decision, reasoning and the alternatives rejected |
| Implementation | next release | If accepted, the change lands with a test that fails before and passes after |
| Security fix | per `SECURITY.md` | Private triage, then coordinated disclosure |

A dispute that misses the response window is escalated by tagging the repository maintainers in the same thread.
Silence is not a decision: an issue with no decision after 21 days stays open, not refused.

## 4. Standing of a conformance claim

A standards or policy claim wins over an opinion only with the clause attached. Operative clauses for
this project:

- **EU AI Act (Regulation (EU) 2024/1689) Article 50** — AI-generated content presented to a person
  is marked so that it is detectable; the obligation is on the *deployer* of the system, which is
  the user of this software, so the software makes the marking the default and removes the excuse
  (`docs/EU_AI_ACT_DISCLOSURE.md`).
- **RFC 9457 / RFC 6750** — transport and authentication failures are problem details plus a bearer
  challenge; a policy denial is not one of them (`schemas/contracts/problem.schema.json`).
- **RFC 8785 (JCS)** — anything hashed or compared is canonicalised first, and `NaN`/`Infinity` are
  not representable.
- **The pulse contract** — `schemas/pulse.schema.json` (shared with `syncdok`), `docs/PULSE_WATCHER.md`:
  a 5-minute tick reads a cheap signal and never wakes a model.
- **The cost contract** — `spec/cost-budget.schema.json`: three hard ceilings, `halt_and_notify`.
- **The local binding rules** — `docs/LOCAL_DAEMON_SECURITY.md`: loopback only, strict `Origin`
  allowlist, `Host` check.

If two cited rules conflict, the stricter one holds: the assistant stops rather than acts.

## 5. Who decides, and what is not up for a thread vote

- The repository maintainer (the Sysruna maintainers) decides, and must give reasons a reader can check.
- A change to a shared contract needs the same decision recorded in `vestmd`; one repository cannot
  move the contract alone.
- The following are **owner decisions, not community decisions**, because they spend the user's money
  or expose the user's identity: raising a cost ceiling, disabling the default AI disclosure,
  binding the local server beyond loopback, and placing an outbound call in the user's name. An issue
  may recommend; the owner decides.
- A decision never overrides the licence of a file, the DCO requirement, or the standalone-first
  rule. Changing one of those is a MAJOR governance change (§6).

## 6. Recording the decision

Accepted design decisions land as a short record in `docs/decisions/NNNN-<slug>.md`:

```
# NNNN — <decision in one line>
Status: accepted | rejected | superseded by NNNN
Context: <the dispute, the constraints>
Decision: <what will be true after this>
Consequences: <what breaks, what is now forbidden>
Clauses: <EU AI Act article, RFC, contract URN>
```

The release notes say *what* changed; the decision record explains *why*. A published tag is
immutable: if a decision invalidates a shipped tag, the record says so and a new version is released.

## 7. Project name

The product, package and package directory are `fromfive` / `FromFive` (one word, capital F's, no
hyphen, no space — "From Five" and "from-five" are wrong in a package name and break an import).
A publication that uses a different name for the same thing is a blocking defect for review.

## 8. Conduct

Arguments are about artefacts: inputs, outputs, clauses, tests. A comment addressed to a person's
motives rather than a claim is removed and the substantive part kept. Repeated personal attacks end
the participant's ability to comment on this repository.

## 9. Nothing here limits a licence

Nothing in this document adds a restriction to Apache-2.0, and nothing here is a patent licence
beyond what that licence already grants.
