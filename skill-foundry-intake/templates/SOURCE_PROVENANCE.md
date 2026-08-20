# Source Provenance Template
# Copy into candidates/<candidate-id>/SOURCE_PROVENANCE.md and fill it in.
# Every claim here must come from a read-only, static inspection. Do not
# execute any upstream script, installer, build command, or macro.

# Source Provenance — [Candidate Name] @ [short commit]

- **Repository URL:** [source_repository]
- **Owner:** [source_owner]
- **Branch:** [source_branch]
- **Exact inspected commit:** `[full 40-character commit hash]`
- **Inspection date and time:** [date, start time, timezone]
- **Authentication:** [how access was authenticated - never record credential values]

## Confirmation: matches the previously supplied artifact

[If a ZIP or other snapshot was supplied first, confirm the inspected commit
matches it exactly, or record any drift found.]

## Temporary-clone method

[Exact clone command used, and confirmation the clone was made outside this
repository, e.g. under a system temp directory created by `mktemp -d`.]

## Confirmations

- The upstream repository was **not modified** — only read-only Git commands
  and read-only file inspection were used.
- **No upstream script, installer, build command, renderer, or macro was
  executed.** Every finding in this candidate's reports comes from reading
  file contents and Git metadata only.
- **No raw upstream source was committed into this repository.** Only the
  generated reports, `git-tree.tsv`, and the candidate manifest were written
  into `skill-foundry-intake/candidates/`.
- **The temporary clone was removed** after all inspection reports were
  completed.

## Human confirmation of intended reuse

[Record any explicit statement from the repository owner/creator about
intended reuse. State plainly what it does and does not establish - e.g. it
may confirm internal reuse without approving public distribution, a formal
license, or legal clearance.]

## License and version findings

- [Was a LICENSE file found? Where was license text searched?]
- **License status:** [known / unknown]. If unknown, this must be resolved
  with the repository owner before any component is promoted.
- [Version tags found, if any.]

## Submodule and Git LFS findings

- [Presence/absence of `.gitmodules` and Git LFS filters.]

## Limitations of this inspection

- [Shallow/single-branch clone scope, if applicable.]
- **This is a static inspection only.** No script was executed, so runtime
  behavior was not verified by this phase.
- Pattern-based static scanning for secrets and personal paths was
  performed, but this does not prove the complete absence of secrets — see
  `SECURITY_STATIC_REVIEW.md`.
- [Any content inspected by listing/parsing rather than full manual review.]
