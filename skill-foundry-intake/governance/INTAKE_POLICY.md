# Intake Policy

This policy governs how external material is handled inside
`skill-foundry-intake`. It exists to protect the project from unsafe,
unlicensed, or untraceable material, and to make sure nothing reaches
`skill-foundry-central` without being properly checked.

## Rules

1. **Every candidate needs a manifest.**
   Before any inspection work begins, create a copy of
   `templates/candidate-manifest.yaml` for the candidate in `candidates/`,
   and fill in as much as is known.

2. **Record exact source and provenance.**
   The manifest must capture where the candidate came from: the source
   repository or download location, the owner, the exact commit or version,
   and the license. If any of this is unknown, say so explicitly in the
   manifest rather than leaving it blank without explanation.

3. **Preserve the original files unchanged.**
   Once a candidate is received, an unmodified copy must be kept in
   `upstream-mirrors/`. This copy is never edited, renamed, or reorganized.
   It is the permanent record of exactly what was received.

4. **Perform all changes in a separate decomposition folder.**
   Any cleanup, extraction, restructuring, or editing happens in
   `decomposition/`, working from a copy — never on the preserved mirror.

5. **Never execute unknown scripts before inspection.**
   Do not run installers, build scripts, setup scripts, or any executable
   code from a candidate until it has been read and understood. Treat all
   incoming scripts as unsafe until reviewed.

6. **Never copy secrets.**
   If a candidate contains API keys, tokens, passwords, or other credentials,
   do not copy them anywhere, do not record them in reports, and note their
   presence (not their value) as a finding. Flag the candidate for review.

7. **Check license and permitted use.**
   Before decomposing or promoting anything, confirm what license the
   candidate is under and whether that license permits the intended use.
   Record this in the manifest.

8. **Record why components are accepted or rejected.**
   Every decision — to move a component forward, reject it, or set it aside
   — must be written down with a reason, in the manifest or in
   `rejected/`. Decisions without a stated reason are not considered valid.

9. **Promotion requires tests and human approval.**
   A component may not be promoted to `skill-foundry-central` unless it has
   actually been tested (with results recorded) and a human has explicitly
   approved the promotion. No automatic promotion is permitted.
