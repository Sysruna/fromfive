# License texts

This directory holds the verbatim licence texts referenced by SPDX identifiers in this repository, in
the layout used by the [REUSE](https://reuse.software/) specification.

| SPDX identifier | Text | Applies to |
|---|---|---|
| `Apache-2.0` | [`Apache-2.0.txt`](./Apache-2.0.txt) | Everything in this repository: `src/fromfive/`, `spec/`, `contracts/`, `examples/`, `tests/`, documentation |

The root [`../LICENSE`](../LICENSE) file is the same Apache-2.0 text and is kept because GitHub and
downstream packagers read the licence from the repository root. Every source file carries an
`SPDX-License-Identifier: Apache-2.0` line.

There is no dual-licensed content in this repository and no per-directory exception: a file whose
SPDX line differs from `Apache-2.0` needs a decision record before it can be merged.

Third-party material is **not** vendored. Standards and regulations referenced by name (EU AI Act
Article 50, OpenID AuthZEN 1.0, OpenID CAEP, RFC 6750, RFC 8785, RFC 9457, JSON Schema 2020-12)
remain the property of their publishers and are cited, not copied.
