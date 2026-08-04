# ADR-0005: Separate the presentation engine from brand packs

Status: Proposed

## Context

BrandPresentationAgent_01 combines reusable presentation-generation logic with
Autodesk-specific branding, assets, and environment assumptions.

## Proposed decision

- Normalize generic presentation planning and rendering independently.
- Store Autodesk branding as a separate governed brand pack.
- Keep large assets separate from portable skill packages.
- Use adapters for Claude Code, Cursor, Copilot, and ChatGPT.
- Preserve exact upstream provenance.
- Promote components only after decomposition, testing, licensing review,
  security review, and human approval.

## Consequences

### Positive

- The presentation engine can support multiple brands.
- Autodesk assets remain governed separately.
- Portable packages remain smaller.
- Tool-specific instructions do not become the canonical workflow.

### Trade-offs

- More components must be maintained.
- Integration tests are required across the engine and brand pack.
- Asset retrieval and permissions require clear governance.
