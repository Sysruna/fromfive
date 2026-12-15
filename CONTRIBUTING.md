# Contributing to FromFive

Thank you for contributing to `FromFive`.

## Guidelines

1. **Standalone First:** core features must work with zero external ecosystem dependencies.
   Integrations with external specs belong under `src/fromfive/plugins/` and stay **off by default**.
2. **ToS-Safe Only:** never add consumer-subscription OAuth scraping or credential-bypass flows. Use
   official APIs (BYOK) or local LLMs.
3. **Zero Private Leaks:** never commit personal domains, private IPs, tokens, or real credentials.
   A file that contains one is removed and the credential must be rotated.
4. **The 5-minute tick stays free:** a change that makes a 5-minute tick call a model is rejected —
   see [`docs/PULSE_WATCHER.md`](docs/PULSE_WATCHER.md).
5. **Safety defaults are owner decisions:** the cost ceilings, the default AI disclosure, the
   loopback bind and the `Origin` allowlist may be tightened by a contribution, never loosened
   without the owner's decision (`DISPUTES.md` §5).
6. **SPDX line on every file:** `SPDX-License-Identifier: Apache-2.0`.

## Developer Certificate of Origin (DCO 1.1)

Every commit must be signed off under the [Developer Certificate of Origin 1.1](https://developercertificate.org):

```bash
git commit -s -m "feat: add pulse dedupe store"
```

which appends a trailer matching the commit author:

```
Signed-off-by: wgd85 <wgd85@users.noreply.github.com>
```

Rules:

- The sign-off email **must equal the commit author email**.
- `.github/workflows/dco.yml` checks **every** commit of a pull request or push, not just the last
  one. A branch with one unsigned commit fails; the fix is `git rebase --signoff`.
- By signing off you certify the DCO: you wrote the contribution, or you have the right to submit it
  under this project's licence. There is no separate CLA.

## Changing a contract or a spec

`schemas/contracts/` and `schemas/pulse.schema.json` are byte-identical to the copies published by the
other repositories of the standard; `spec/` is this product's own wire format. Both are contracts that
someone already codes against.

1. Classify the change: additive (**MINOR**) or breaking (**MAJOR**).
2. Read [`docs/CONTRACTS.md`](docs/CONTRACTS.md) §6 and [`spec/README.md`](spec/README.md).
3. Change the bytes and `schemas/contracts/contracts.lock.json` together, and keep `spec/examples/`
   and `schemas/examples/` valid — CI validates the digests and the examples, and rejects the negative
   controls (`tools/verify_contracts.py`).
4. A shared contract change lands identically in every repository that publishes it in the same
   release window. There is no per-repository `$id` to adjust any more.
5. A published tag is never rewritten: a change means a new contract version, a new `$id` path and new
   URN suffixes.

## Local verification

```bash
PYTHONPATH=src python3 -m fromfive.cli validate
PYTHONPATH=src python3 -m unittest discover -s tests -v

# shared contracts and specs (same checks as the workflows)
pip install jsonschema   # CI-only tool, not a runtime dependency of fromfive

# DCO before you push
git log --format='%h %s' --no-merges origin/main..HEAD
git rebase --signoff origin/main
```

## Pull requests

- One concern per pull request. A safety-default change and a feature are two pull requests.
- Say which `docs/P0_CONFORMANCE.md` row moves, and to which status.
- Runtime changes never ride along with a documentation, contract or governance release: `v0.2.0`
  contains no runtime change.

## Contribution licensing

By submitting a pull request you agree that your contribution is licensed under the Apache-2.0
License (`LICENSES/Apache-2.0.txt`).
