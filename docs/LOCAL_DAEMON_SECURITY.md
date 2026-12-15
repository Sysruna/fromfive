# Local daemon security (`v0.2.0`)

`FromFive` runs a small local management server and, on some setups, a local WebSocket for the app.
A localhost server is reachable by **any** page the user's browser has open, which is how a private
assistant becomes a public one. The rules below are defaults, not options.

## 1. Bind to loopback only

- Default binding is **`127.0.0.1`**. `0.0.0.0`, `::` and a LAN address are refused at startup.
- A LAN binding requires an explicit `--allow-lan` flag **and** a printed warning with the reachable
  address, because the user is about to expose the vault to the coffee-shop network.
- The port is written to a per-user file (`$XDG_RUNTIME_DIR/fromfive/port` or the platform
  equivalent) with `0600`, so the app never scans ports.
- Unix domain sockets are preferred where the platform has them.

## 2. `Origin` allowlist on every browser-reachable endpoint

A browser always sends `Origin` on a cross-origin request, so a missing or unknown `Origin` is
itself the signal:

| Check | Rule |
|---|---|
| Exact match only | `Origin` must equal one of the configured origins (`http://127.0.0.1:<port>`, `http://localhost:<port>`, plus the user's configured app origin). Prefix, suffix and `*` matching are refused. |
| `null` | `Origin: null` (sandboxed iframe, `file://`, some redirects) is refused, always. |
| WebSocket upgrade | An upgrade without an allowed `Origin` is rejected before the socket is accepted — this is the `ClawJacked`-class attack: a page in another tab opening `ws://127.0.0.1:<port>`. |
| CORS | `Access-Control-Allow-Origin` echoes only an allowed origin; never `*`; `Access-Control-Allow-Credentials` only with an exact origin. |
| Custom header | State-changing endpoints require a custom header (e.g. `X-FromFive-Client`), which forces a preflight that a cross-origin page cannot satisfy without being in the allowlist. |
| `Sec-Fetch-Site` | When present, `cross-site` is refused on state-changing endpoints. |
| DNS rebinding | Host header must be `127.0.0.1:<port>` or `localhost:<port>`; any other `Host` is refused, so a rebound domain name cannot reach the daemon. |

## 3. Zero-Echo secrets

- Secret values live in the **OS keychain** (macOS Keychain, Windows Credential Manager, libsecret /
  GNOME Keyring, `pass` as a documented fallback) — never in a plaintext file next to the notes.
- The vault stores a **handle**, not the value, and the value is substituted at call time
  (`{{vault:<key>}}` → resolved in-process, immediately before the request).
- Secrets are never placed in a prompt, a tool argument transcript, a log line, a crash dump or an
  error message. `vault.redact()` scrubs known handles and their resolved values from anything
  emitted; a log line containing a resolved value is a defect, not a cosmetic issue.
- A secret never leaves the machine as part of a model request: the model may see `{{vault:gmail}}`,
  never the token.

## 4. Local data at rest

| Data | Where | Protection |
|---|---|---|
| Notes, receipts, long-term memory | local store (SQLite/JSON under the app data dir) | file permissions `0600`-equivalent; optional passphrase encryption |
| Secret values | OS keychain | platform-managed |
| Session state, dedupe digests | local store | no secrets, safe to back up |
| Logs | local, rotated | redacted; no prompts containing vault values |

A backup leaves the machine only when the owner exports it, and an export states plainly that it
contains personal data and whether secrets are included (default: not included).

## 5. Conformance status (`v0.2.0`)

| Requirement | Status |
|---|---|
| Loopback-only default, LAN opt-in with warning | **locked** — this document; the daemon entry point is runtime work |
| `Origin` / `Host` / `Sec-Fetch-Site` checks, WebSocket upgrade rejection | **locked** (rules §2) |
| Handle-based vault with `{{vault:<key>}}` late binding and redaction | **implemented in part** (`src/fromfive/vault.py`: handles, resolution, `redact()`) |
| OS keychain storage of secret values | **locked** — today the value store is in-process; keychain binding is runtime work |

Nothing in this document permits a remote bind "for convenience". A feature that needs remote access
is a feature that goes through the user's own tunnel, configured by the user.
