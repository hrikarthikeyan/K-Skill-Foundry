# Capability Map Template
# Copy into candidates/<candidate-id>/CAPABILITY_MAP.md and fill it in.
# Every entry must be backed by a specific source path actually observed
# during static inspection - do not describe capabilities you have not
# directly verified exist in the source.

# Capability Map — [Candidate Name] @ [short commit]

Every entry below is backed by a specific source path actually observed
during static inspection.

## Agent instructions and orchestration

- [file path] — [what it defines: mission, phases, rules, anti-patterns,
  definition of done, etc.]

## [Capability area, e.g. "Narrative planning" / "Story contract"]

- [file path(s)] — [what this file/schema provides, with enough detail that
  a reviewer could verify the claim by opening the file].

## [Capability area, e.g. "Rendering" / "Assembly"]

- [file path] — [what it does, and how it does it - e.g. deterministic
  schema-to-output assembly, native vs. raster output choices].

## [Capability area, e.g. "Quality assurance" / "Determinism tests"]

- [file path] — [what is checked, and whether it was executed during this
  review or only read].

## Capabilities claimed but not verified

[Anything the upstream README/docs claim that this static inspection could
not independently confirm - state this honestly rather than omitting it.]
