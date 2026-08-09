# Skill Foundry — Workspace Guide (Plain-Language)

This document explains, in simple terms, how this workspace is organized and
why. It is meant to be understandable without any programming background.

## What is `skill-foundry-intake` for?

Think of this as the **loading dock and inspection room**. It is where
anything from outside — a downloaded repository, a ZIP file, a skill someone
shared with you — first arrives. Here it gets unpacked, inspected, tested,
and taken apart into its useful pieces. Some of what arrives will turn out to
be useless, broken, incompatible, or unsafe, and that is expected. This
repository is allowed to be messy and to contain things that don't work yet.

## What is `skill-foundry-central` for?

Think of this as the **finished, trusted warehouse**. It only contains
components that have gone through inspection, been cleaned up, tested, and
formally approved. This is the repository that actual tools (Claude Code,
Cursor, GitHub Copilot, ChatGPT integrations) will eventually rely on. Nothing
messy, untested, or unapproved is allowed to live here.

## Why must they stay separate?

If untested or unsafe material could leak directly into the trusted
warehouse, everything relying on that warehouse would become unreliable. By
keeping a hard wall between "stuff we're inspecting" and "stuff we trust,"
the trusted repository can stay dependable, and problems in the intake area
never contaminate it.

**Update (Phase 2):** the two areas are no longer separate Git repositories.
As of Phase 2, the entire `SkillFoundry` folder is **one single Git
repository**, named `AI_Native_LC`, with `skill-foundry-intake` and
`skill-foundry-central` as **governed folders** inside it — plain folders
with their own rules, not their own version history. The separation between
"inspecting" and "trusted" is now enforced by process and policy (see
`skill-foundry-intake/governance/INTAKE_POLICY.md` and
`skill-foundry-central/policies/`), not by having two separate Git
repositories. Raw candidate repositories must still never be copied directly
into `skill-foundry-central`.

## Where should new ZIP files or downloaded repositories be placed?

Always into `skill-foundry-intake/inbox`. Never place them directly into
`skill-foundry-central`, and never place them loose in the parent
`SkillFoundry` folder.

## Why can't raw external content go straight into the central repository?

Raw external material has not been checked yet. It might contain broken code,
unsafe scripts, license restrictions, hidden secrets, or files that don't
belong. The whole point of the intake process — inspect, take apart,
normalize, test, approve — is to make sure that only the safe, useful, and
working pieces make it through. Skipping that process would defeat the
purpose of having a trusted repository at all.

## What is Git being used for?

Git keeps a full version history of the whole workspace: what changed,
when, and (eventually) why. This means nothing is ever silently lost — you
can always look back at an earlier version. As of Phase 2, the whole
`SkillFoundry` folder is tracked as one Git repository named `AI_Native_LC`,
with its authoritative copy at
`https://git.autodesk.com/thirumk/AI_Native_LC.git`. Never create another
Git repository (a nested `.git` folder) anywhere inside this workspace —
doing so would break the single-repository model.

## What does OneDrive do here?

This whole workspace lives inside a OneDrive-synced folder. OneDrive keeps a
copy of your working files backed up and synced across your devices. Git and
OneDrive do different jobs: OneDrive backs up and syncs files, while Git
tracks the detailed version history and changes within each repository. Both
can operate at the same time without conflicting.

## Why does "build only what's needed" matter here?

`ENGINEERING_RESTRAINT.md` is a mandatory rule for every AI tool working in
this workspace: build the smallest solution that solves the problem you
actually have right now, rather than guessing at future needs or adding
extra complexity "just in case." This keeps the system easier for you to
understand and for any tool to safely change later, without ever cutting
corners on security, correctness, or the safeguards described above.

## Where do I get a simple overview and start using the project?

See **`START_HERE.md`** and **`docs/GETTING_STARTED.md`** for how to open
the workspace, example prompts, work continuity phrases, and ChatGPT/Copilot
setup. SkillFoundry is **one holistic system** — do not think in terms of
separate advisory and presentation products.

## Where do I learn about consulting capabilities?

See **`docs/CAPABILITIES.md`** for what you can accomplish. For deeper detail
on the lead-consultant operating model, see
**`docs/AI_NATIVE_LEAD_CONSULTANT_ONBOARDING.md`**.

## Questions or help

Contact **Karthikeyan Thirumaran** at **karthikeyan.thirumaran@autodesk.com**.
See **`docs/CONTACT.md`**.

## What about sign-in and sign-off?

A future phase will add a proper "sign-in and sign-off" mechanism — a way to
record who reviewed a candidate, who approved a promotion, and when. That
does not exist yet in Phase 1. For now, approval decisions are simply
recorded as plain text notes.
