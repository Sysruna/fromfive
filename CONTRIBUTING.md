# Contributing to FromFive

Thank you for contributing to `FromFive`.

## Guidelines
1. **Standalone First:** Core features must work with zero external ecosystem dependencies. Integrations with external specs belong under `src/fromfive/plugins/`.
2. **ToS-Safe Only:** Never add consumer-subscription OAuth scraping or credential-bypass flows. Use official APIs (BYOK) or local LLMs.
3. **Zero Private Leaks:** Never commit personal domains, private IPs, tokens, or real credentials.
4. **DCO Sign-Off Required:** Every commit must include `Signed-off-by: Name <email>` (`git commit -s`).

## Contribution Licensing

By submitting a pull request, you agree that your contribution is licensed under the Apache-2.0 License.

## Local Verification
```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m fromfive.cli validate
```
