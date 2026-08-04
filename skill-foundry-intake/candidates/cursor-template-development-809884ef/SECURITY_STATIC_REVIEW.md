# Static Security Review — CursorTemplateDevelopment @ 809884ef

This is a **static, pattern-based review only**. No upstream script,
installer, or macro was executed. No discovered secret value is printed
anywhere in this report or was displayed during inspection — only finding
category, file path, severity, and recommended handling are recorded.

## Important limitation, stated up front

**Pattern-based static scanning does not prove the absence of secrets.**
It can only report what a fixed set of patterns matched or did not match
in the text it could read. It cannot detect secrets in binary formats
(images, `.pptx`/`.docx` internals) beyond filename/path heuristics, novel
credential formats, or secrets deliberately obfuscated.

## .env files

**None found.** No file matching `.env` or `.env.*` exists anywhere in the
tracked tree, and `.gitignore` already excludes `.env` / `.env.local`.

## Passwords, access tokens, personal access tokens, API keys, secret keys

Pattern search (`password=`, `api_key=`, `secret_key=`, `access_token=`,
etc.) found **7 line-level matches**, all inside third-party API reference
documentation, unrelated to the presentation capability:

| Finding category | File path | Severity | Recommended handling |
|---|---|---|---|
| Credential-related keyword in documentation | `Development Rules&References/Platform API Documentation/Datum/PIM360_Nodes_User_Guide.md` | Low | Human review before promotion; almost certainly documents a field name, not a live secret |
| Credential-related keyword in reference doc | `Development Rules&References/Platform API Documentation/Miro/Miro-REST-API-Reference.md` | Low | Human review; documents Miro's own auth field names |
| Credential-related keyword in exported API collection | `Development Rules&References/Platform API Documentation/Miro/Miro Developer Platform.postman_collection.json` | Low | Human review; Postman collections typically use placeholder variables, not live values |
| Credential-related keyword in script (×2) | `Development Rules&References/Platform API Documentation/Miro/export_board_to_markdown.py` | Low | Human review; script references an environment-variable **name** (`MIRO_ACCESS_TOKEN`) and a config filename, not an embedded value |
| Credential-related keyword in notebook | `Development Rules&References/Platform API Documentation/Neo4J/Neo4J_Local.ipynb` | Medium | Human review recommended before promotion — notebook cell outputs can sometimes retain values from a prior local run; not confirmed either way here |
| Credential-related keyword in reference doc | `Development Rules&References/Platform API Documentation/Neo4J/Neo4j-API-Reference.md` | Low | Human review; documents Neo4j's own auth parameter names |

None of these paths are part of the presentation/PowerPoint capability
(`deck-builder`, `deck-review`, or the `scripts/docs/*.ps1` build scripts).

## Private keys / certificates

No matches for private-key headers (`-----BEGIN ... PRIVATE KEY-----`) or
certificate file extensions (`.pem`, `.crt`, `.cer`, `.key`) were found.

## Authentication cookies / embedded credentials / credential-bearing URLs

No matches for cookie-header patterns, `user:password@host` URL patterns,
or otherwise embedded credential strings were found anywhere in the
tracked tree.

## Personal absolute paths

Found in several places (categories and paths only; the actual path
strings themselves are not secrets, just personal-machine identifiers, so
recording the path is safe and necessary for remediation):

| Finding | File path | Severity | Recommended handling |
|---|---|---|---|
| Hardcoded Windows user path (`c:\Users\isaace\...`) | `tmp/parse_brand_colors.py` | Low (portability, not a secret) | Exclude from any promoted component; this is scratch code |
| Hardcoded Windows user path | `tmp/postprocess_mdm_user_guide_md.py` | Low | Exclude; scratch code |
| Hardcoded Windows user paths (×7, as copy destinations) | `scripts/copy_template_folders.json` | Low | Exclude or rewrite with relative/configurable paths if this script is ever considered for reuse |
| Personal path fragments in notebook cell output | `Development Rules&References/Platform API Documentation/Airtable/Airtable.ipynb`, `Neo4J_Archimate.ipynb`, `Neo4J_Base.ipynb`, `Neo4J_DrawIO_Importer.ipynb`, `Neo4J_TextImporter.ipynb` | Low | Unrelated to presentation capability; not reviewed further |

No `/Users/...` (macOS-style) personal paths were found — all personal-path
findings are Windows-style, consistent with the repository owner's
workstation.

## Unsafe shell execution / dynamic code execution

No matches for `eval(`, `exec(`, `Invoke-Expression`, or
`subprocess...shell=True` patterns in any `.py` or `.ps1` file.

## Network downloads

- `tmp/parse_brand_colors.py` uses `urllib.request` (scratch script, low
  severity, excluded from any promoted component).
- `deck-builder/update.md` documents a user-directed `Invoke-WebRequest`
  call to embed a remote image the user explicitly provided — this is
  expected, documented behavior, not a hidden network call.
- `export_board_to_markdown.py` calls the Miro API — unrelated to the
  presentation capability.

## Destructive commands / force push / package installation commands

No `rm -rf`-style destructive commands, no `git push --force` / `git push
-f`, and no package-installation commands (`pip install`, `npm install`,
etc.) were found embedded in any script. (`requirements-*.txt` files exist
but are not invoked automatically by any script in this repository.)

## Unknown binary executables

No file has the executable bit set, and no compiled binary (beyond the
committed `.pyc` bytecode file already noted in `REPOSITORY_INVENTORY.md`)
was found. The `.pyc` file is a build artifact, not a security concern by
itself, but should not be carried into any promoted component.

## Overall static security posture

No confirmed embedded secret was found. Several low/medium-severity items
require a **human** to confirm they are not real credentials before any
related file is promoted — pattern scanning alone cannot close this out.
All personal-path and credential-keyword findings are outside the
presentation-capability files that are the actual subject of this intake
(`deck-builder`, `deck-review`, `build-pptx.ps1` and its helpers contain
**no** findings of either kind).
