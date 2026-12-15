# Outbound AI disclosure, default on (EU AI Act Article 50) (`v0.2.0`)

When `FromFive` writes an email, a chat message, a webhook payload, an SMS or a spoken line, the
recipient is talking to an AI assistant acting for a person. Saying so is not a compliance chore
bolted on at the end — it is attached by the adapter, on by default, before the owner can forget.

Contract: [`../spec/outbound-notice.schema.json`](../spec/outbound-notice.schema.json) ·
Example: [`../spec/examples/outbound-notice.example.json`](../spec/examples/outbound-notice.example.json)

## 1. What every outbound adapter attaches

| Layer | Content | Purpose |
|---|---|---|
| **Machine-readable** | `X-AI-Generated: true`, `X-AI-Disclosure-Version: 1`, `X-AI-Agent: fromfive` | a mail filter, a CRM, or a counterpart agent can detect and route AI-generated content without reading it |
| **Human-readable** | one sentence: written by an AI assistant on the account owner's instruction; reply to the owner to reach a person | the person reading knows who they are dealing with |
| **Body placement** | email/document: footer; chat: first line or message metadata; voice: first sentence; webhook: `ai_disclosure` field in the JSON body | the disclosure survives quoting, forwarding and copy-paste |

The human-readable sentence names the **human decision-maker** ("on the account owner's
instruction"), not a model vendor, because the counterparty needs to reach the person, not the
provider.

## 2. Channel mapping

| Channel | Machine-readable | Human-readable | Notes |
|---|---|---|---|
| `email` | transport headers `X-AI-Generated`, `X-AI-Disclosure-Version` | footer | headers survive most clients; the footer survives forwarding |
| `chat` (Slack, Teams, Mattermost) | message metadata / `blocks` context element | first line | never rely on a reaction or an avatar |
| `webhook` | headers + `ai_disclosure` object in the body | `ai_disclosure.human_readable` | the receiving agent must be able to read it programmatically |
| `sms` | none available | first sentence | keep it short; state the assistant and the owner |
| `voice` | none available | spoken in the first sentence | a call in the user's name says an AI assistant is calling on their behalf |
| `document` | document property / front matter | header or footer line | also covers PDFs and exports |

## 3. Default-on, and what turning it off costs

`disclosure.outbound.enabled` defaults to **`true`**. There is no silent off switch:

- Turning it off is an owner action in the app, not a config file an agent may edit.
- Turning it off is recorded (who, when, which channel) and shown in the app's safety screen.
- Turning it off never covers a **call in the owner's name**: the person on the phone is told an AI
  assistant is calling, always, because the call is the owner's identity in another person's day.
- A channel that cannot carry a disclosure (an API that rejects unknown headers) is documented as
  such per adapter, with what it does instead; it is not quietly exempt.

## 4. What the disclosure does not do

- It does not make a message the owner's opinion. Text that commits the owner to a purchase, a
  booking, a legal position or a payment still requires HITL approval (`hitl.py`), and the disclosure
  does not substitute for it.
- It is not a claim about human review. `reviewed_by_human` is `false` unless a person actually read
  the final text; a disclosure footer must not imply review that did not happen.

## 5. Conformance status (`v0.2.0`)

| Requirement | Status |
|---|---|
| Disclosure contract (headers, human-readable sentence, per-channel placement) | **locked** — `spec/outbound-notice.schema.json`, this document |
| Default-on setting with recorded off-switch | **locked** (runtime owner) |
| HITL before committing actions, independent of disclosure | **implemented** (`src/fromfive/hitl.py`) |
| Outbound adapters (email/chat/webhook/phone) | **not in this repository yet** — the adapters are runtime work; this tag fixes the rule they must satisfy |
