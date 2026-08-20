# Static Security Review — BrandPresentationAgent_01 @ 5ed17a3b

This is a **static, pattern-based review only**. No upstream script was
executed. No discovered secret or access-identifier value is printed
anywhere in this report or was displayed during inspection — only finding
category, file path, severity, and recommended handling are recorded.

## Final DAM classification (human review completed)

**Classification:** Internal Autodesk DAM asset catalogue with scoped,
read-only delivery references. No conventional secret, personal
credential, authenticated API mechanism, signed URL, or expiring
credential mechanism was found through static inspection.

This is a finalized conclusion following a dedicated read-only technical
re-check (field names, query-parameter names, request-header behavior, and
setup requirements all inspected without ever reading or printing any
identifier value) plus human confirmation from the repository creator that
the repository was shared with, and intended for, internal Autodesk reuse.

The upstream `README.md`'s original phrase, "asset-delivery tokens," is the
**upstream author's own terminology** and is preserved here rather than
silently renamed or removed — see the "Embedded access identifiers"
section below for the exact quoted language. This report's classification
reflects what was structurally verified (no named token/key/auth/
signature/expiry field or parameter anywhere; a fixed-length opaque
catalog reference; no authentication headers; no credential setup
requirement), which is consistent with, but more specific than, the
upstream author's informal description.

**Practical risk level:** Low credential risk for controlled
Autodesk-internal use, subject to normal asset-rights and internal-access
governance. These are **not public URLs** — they remain Autodesk-internal
DAM delivery references and must be handled accordingly (see
`DECOMPOSITION_PLAN.md` for the specific handling rules).

## Security and credential review required

- The upstream asset manifest (`assets/manifest.json`) contains Widen CDN
  access identifiers.
- No identifier values were copied into any AI_Native_LC report.
- No credential or token value may be printed, committed, duplicated, or
  moved into a central component.
- Static inspection alone cannot determine whether these identifiers are:
  - public scoped identifiers,
  - non-secret read-only access identifiers,
  - expiring credentials,
  - or secrets requiring rotation.
- A human security or repository-owner review is required before any
  asset manifest or asset-retrieval configuration is copied into the
  governed decomposition workspace.
- Until that review is completed, the asset manifest and related
  authentication configuration must remain excluded from decomposition.
- The generic presentation workflow, story contract, design contract,
  renderer, and QA architecture can be reviewed separately from the asset
  credentials.
- BrandPresentationAgent_01 remains inventoried and not approved, not
  promoted, not integrated, and not production ready.

## Important limitation, stated up front

**Pattern-based static scanning does not prove the absence of secrets.**
It can only report what a fixed set of patterns matched or did not match
in the text it could read.

## Embedded access identifiers — the most significant finding in this repository

| Finding category | File path | Severity | Recommended handling |
|---|---|---|---|
| Embedded CDN access identifiers, self-disclosed by the repository | `assets/manifest.json` | **Medium** | Human/security review required before this file (or any component that includes it) is promoted or made broadly accessible. Do not commit this file into any other repository, including AI_Native_LC, without an explicit decision on handling. |

Details, without exposing any value:

- The repository's own `README.md` states, in its own words: "assets/
  manifest.json's `download_url`/`preview_url` fields carry Widen CDN
  access tokens for Autodesk's DAM. These are scoped, read-only
  asset-delivery tokens (not API keys/passwords) used to fetch approved
  brand assets on demand; if they ever expire (401/403), re-export the
  source CSVs and re-run `scripts/build_manifest.py` to regenerate the
  index with fresh tokens."
- Structural verification (field names and URL structure only, no values
  read or displayed): all 6,850 manifest entries with `download_url`/
  `preview_url` fields point to the host `autodesk.widen.net`; 13,195 of
  those URLs carry a query string. The query parameters observed by name
  only are `color`, `crop`, `download`, `keep`, `quality`, `u`, `w` — this
  is consistent with a CDN image-transform URL scheme where `u` most
  likely functions as the access/embed identifier the README refers to.
  No value of any parameter was read, logged, or displayed.
- This is a **self-disclosed, described** embedded credential-like value —
  not a suspected leak found by pattern-matching alone — and the
  repository's own maintainers classify it as a scoped, read-only,
  rotatable asset-delivery token rather than a full API key or password.
  It should still be treated as sensitive: do not commit `assets/
  manifest.json` (or any file derived from it that retains these URLs)
  into a more widely-accessible repository without a decision from
  whoever owns Autodesk's DAM/Widen access about whether that is
  acceptable.

## Passwords, personal access tokens, API keys, secret keys (pattern search)

No line-level matches for `password=`, `api_key=`, `secret_key=`,
`access_token=`, or private-key headers were found anywhere in the
repository outside the CDN-URL finding above.

## .env files

**None found.**

## Private keys / certificates

No matches for private-key headers or certificate file extensions
(`.pem`, `.crt`, `.cer`, `.key`).

## Authentication cookies / credential-bearing URLs (user:password@host form)

No matches for cookie-header patterns or `user:password@host`-style
embedded-credential URLs. (The Widen CDN URLs above use query-string
identifiers, not this pattern.)

## Personal absolute paths

**None found.** No `/Users/...` or `C:\Users\...` paths anywhere in the
tracked tree — including inside `scripts/check_portability.py`'s own
personal-path detection regex, which exists specifically to catch this
class of problem in the repository's own code (and found none, consistent
with this review's independent scan).

## Unsafe shell execution / dynamic code execution

No matches for `eval(`, `exec(`, `Invoke-Expression`, or
`subprocess...shell=True` in any `.py` or `.ps1` file.

## Network downloads

`scripts/fetch_assets.py` and `scripts/fetch_product_logo.py` download
from the Widen CDN using manifest-embedded URLs — documented, on-demand,
user/agent-directed behavior, not a hidden background call. No other
network calls were found.

## Destructive commands / force push / package installation commands

No destructive shell commands, no `git push --force`/`-f`, and no
automatic package-installation commands embedded in any script
(`requirements.txt` exists but is not auto-invoked by any script).

## Unknown binary executables

No file has the executable bit set. No compiled binaries were found in the
tree (unlike CursorTemplateDevelopment, which had a stray committed
`.pyc` — this repository's `.gitignore` correctly excludes `__pycache__/`,
`*.pyc`, `*.pyo`).

## Overall static security posture

One significant, but self-disclosed, human-reviewed, and now classified,
finding: CDN access identifiers embedded in `assets/manifest.json`,
described by the repository's own maintainers as scoped and read-only, and
independently confirmed by structural re-inspection to carry no
token/key/auth/signature/expiry-named field, no authentication header, and
no credential setup requirement anywhere in the codebase (see "Final DAM
classification" above). No other credential material, no personal paths,
no unsafe execution patterns, and no unexplained binaries were found
anywhere in the repository — a materially cleaner static security posture
than CursorTemplateDevelopment on every dimension except this one disclosed
finding, which CursorTemplateDevelopment did not have at all (it had no
embedded access identifiers of any kind). This finding is resolved for the
purpose of proceeding to controlled internal decomposition, subject to the
DAM handling rules in `DECOMPOSITION_PLAN.md`.
