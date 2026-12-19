# Releasing `FromFive`

## 1. Supply chain rules (non-negotiable)

| Rule | Detail |
|---|---|
| **No long-lived publish token** | Packages are published with **PyPI Trusted Publishing (OIDC)** or not at all. A `PYPI_API_TOKEN` or equivalent secret never exists in this repository, in CI, or on a maintainer's laptop. |
| **Manual approval gate** | The publish job targets the `release` environment, which requires a maintainer approval before it runs. A tag alone cannot publish. |
| **Immutable tags** | A published tag is never moved, deleted or force-pushed. A mistake is fixed by a new version. |
| **DCO on every commit** | `.github/workflows/dco.yml` verifies `Signed-off-by:` for every commit in the range, not only the head. |
| **Build provenance** | A published wheel carries a provenance attestation, so a consumer can tie the artefact to this repository at that commit. |
| **Zero dependencies stays zero** | The core must not gain a forced dependency in a release; `plugins.py` is how optional integrations arrive (off by default). |

CI permissions for a publish job are minimal: `permissions: {contents: read, id-token: write}` —
`id-token: write` mints the OIDC token that replaces the API token.

## 2. Release procedure

```bash
# 1. main is green and the tree is clean
git switch main && git pull --ff-only
gh run list -R Sysruna/fromfive -L 1

# 2. verify
PYTHONPATH=src python3 -m fromfive.cli validate
PYTHONPATH=src python3 -m unittest discover -s tests -v

# 3. annotated tag (the tag carries the release note)
git tag -a vX.Y.Z -m "FromFive vX.Y.Z — <one-line summary>"
git push origin main
git push origin vX.Y.Z

# 4. GitHub release from the tag
gh release create vX.Y.Z -R Sysruna/fromfive --title "FromFive vX.Y.Z — <summary>" --notes-file <notes>.md
```

## 3. What each release note must state

1. **Which line it is**: runtime release, contract/governance lock, or both. `v0.2.2` is a
   contract-version close-out; the package stays `0.1.0a1`.
2. **Conformance movement**: which `docs/P0_CONFORMANCE.md` rows changed status.
3. **Contract digests**: the five `sha256:` values in `schemas/contracts/contracts.lock.json` — these
   must equal the lock published by every other repository of the standard in the same release window.
4. **Safety defaults** that changed: cost ceilings, disclosure default, binding address, Origin
   allowlist. A change to any of these is called out in bold, because it changes what the assistant
   may spend or say.
5. **Verification**: the green CI run ids at the tagged commit.

## 4. Contract releases and `vestmd`

`vestmd` owns the contract index; every repository of the standard publishes the same bytes and the
same `contracts.lock.json`. A release whose lock differs from `Sysruna/vestmd` — or from the standard's
own ZIP — is not published. See `docs/CONTRACTS.md` §6.

## 5. Rollback

A bad release gets a new patch release that reverts it, plus a release note pointing at the good
version. Nothing is unpublished and no tag is rewritten: consumers pin a digest, and a moving tag
would break them silently.

## 6. Pre-release versions

`-alpha`, `-beta`, `-rc` suffixes publish as pre-releases and are marked "Pre-release" on GitHub.
`v0.1.0-alpha` was such a release. The first stable publish is a decision recorded in
`docs/decisions/`.
