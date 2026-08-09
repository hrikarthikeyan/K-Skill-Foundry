# Skill Foundry — Central Repository

## Purpose

This repository is the **stable, trusted source** of approved components for
the Skill Foundry project. It only contains material that has already been
inspected, decomposed, normalized, tested, and formally approved through the
process defined in `skill-foundry-intake`.

This is the repository that other tools and integrations rely on, including:

- Claude Code
- Cursor
- GitHub Copilot
- ChatGPT integrations

## Component categories

Approved components are organized into these categories under `components/`:

- **skills** — reusable instructions/behaviors an AI assistant can follow.
- **tools** — executable capabilities or scripts that extend an assistant.
- **knowledge** — reference material, documentation, or domain knowledge.
- **brand-packs** — branding, style, and voice/tone material.
- **adapters** — glue code or configuration that connects a component to a
  specific platform or integration.

## The one rule that matters most

**The `main` branch must never contain raw candidate repositories.**

Nothing enters this repository directly from the outside world. Everything
here arrived by being fully processed through `skill-foundry-intake` first —
inspected, decomposed, normalized, tested, and approved by a human. If you
ever see an unprocessed, raw copy of an external repository in this
repository, that is a mistake and should be treated as a policy violation.

## Where to look

- Current status: `PROJECT_STATE.md`
- History of changes: `CHANGELOG.md`
- What sources are registered: `registry/sources.yaml` and
  `registry/sources.lock.yaml`
- What components exist: `catalog/components.yaml` and `catalog/capabilities.yaml`
- Capability implementation governance: `policies/CAPABILITY_REGISTRATION_POLICY.md`
- Customer deliverable content (admin): `policies/DELIVERABLE_CONTENT_POLICY.md`
- Rules for entry: `policies/PROMOTION_POLICY.md`,
  `policies/SECURITY_POLICY.md`, `policies/PROVENANCE_POLICY.md`
- Mandatory engineering-restraint policy for any component code:
  `../ENGINEERING_RESTRAINT.md`
- Past decisions: `decisions/`
- Session handoffs: `sessions/`

## Questions or help

Contact **karthikeyan.thirumaran@autodesk.com** — see **`../docs/CONTACT.md`**.
