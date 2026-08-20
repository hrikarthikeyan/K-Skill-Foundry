# Dependency Review Template
# Copy into candidates/<candidate-id>/DEPENDENCY_REVIEW.md and fill it in.
# No dependency may be installed, upgraded, or executed during this review.

# Dependency Review — [Candidate Name] @ [short commit]

No dependency was installed, upgraded, or executed during this review.

## Runtime languages

- [Language] — [where it's used, e.g. "all N scripts"]. [Minimum version
  stated, or "not specified anywhere - unknown".]

## Required interpreter/runtime version

[State plainly if unknown.]

## Package manifest

[Name the manifest file(s) - requirements.txt, package.json, etc.]

| Package | Version | Purpose |
|---|---|---|
| [name] | [version or "unpinned"] | [what it's used for] — **Required/Optional** |

## Lock files

[Any lock files beyond simple pins? Is the lack of one reasonable given the
size/flatness of the dependency list?]

## External command-line tools

- [Tool name] — [what it's needed for, whether it's bundled, whether it's
  the only path or an optional alternative].

## Office / document-format dependencies

[Does generation require an actual Office/LibreOffice install, or is it a
pure-language library that produces the file format directly?]

## Image / chart / diagram tools

[Libraries used for raster handling, charting, vector graphics.]

## Network services / APIs

[Any outbound calls to external services. What they fetch, whether
credentials are involved - cross-reference SECURITY_STATIC_REVIEW.md.]

## Transitive dependencies

[Resolved or not resolved? Any known concerns?]

## Overall assessment

[Is the dependency footprint minimal and clearly declared, or is anything
undeclared/unpinned/ambiguous?]
