# Provenance Policy

Every component in `skill-foundry-central` must have a clear, honest record
of where it came from and what was done to it. This policy defines what must
be recorded for each component before it is promoted.

## Required records

1. **Original repository** — where the material was originally obtained
   from.
2. **Original owner** — who created or maintains the original material.
3. **Original commit** — the exact commit (or equivalent snapshot marker)
   the material was taken from.
4. **Original version or tag** — the released version or tag, if one
   exists.
5. **License** — the license the original material was published under.
6. **Files selected** — which files from the original material were used.
7. **Files excluded** — which files from the original material were
   deliberately left out, and why.
8. **Changes made during normalization** — a plain description of what was
   edited, restructured, renamed, or rewritten to fit
   `skill-foundry-central` standards.
9. **Test results** — what was tested, how, and what the actual outcome was.
10. **Approval record** — who approved the promotion, and when.

## Why this matters

Without this record, nobody can tell whether a component is trustworthy,
whether it is still allowed under its license, or how it differs from the
original. Keeping this record is what makes the central repository
reproducible and auditable over time.
