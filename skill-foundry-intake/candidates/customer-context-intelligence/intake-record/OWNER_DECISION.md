# Owner Decision — Customer Context Intelligence

## Decision

Create **Customer Context Intelligence** (`customer-context-intelligence`) as a new user-facing SkillFoundry skill using a **connection-first** integration.

## Approved approach

- Add a new skill rather than restructuring the existing AI-Native Lead Consultant or Brand Presentation skills.
- Reuse SkillFoundry's existing project creation, active-project context, session/sign-in/sign-off, work continuity, artifact routing, capability discovery, onboarding sync, governance, and promotion mechanisms.
- Do not reproduce the portable kit's separate `.cursor`, `.github`, `CLAUDE.md`, `AGENTS.md`, session model, or `00_ADMIN`–`09_DECISIONS` project operating system.
- Preserve the portable kit's evidence-led methodology as skill instructions and references.
- Keep existing capability defaults unchanged unless the owner explicitly approves a default change later.
- Run current SkillFoundry tests and Promotion Gate before making the skill generally available.

## Intended skill boundary

Customer Context Intelligence owns the learning/validation problem: evidence, customer context, research, discovery, current state, opportunity hypothesis, contradictions, scope correction, and evidence-led next engagement selection.

AI-Native Lead Consultant remains the broader advisory/design/delivery skill once the opportunity is sufficiently understood.

Brand Presentation remains the governed presentation-generation capability.
