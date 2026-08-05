# brand-presentation — team quick-start

## 1. Start from the project template

Open your AI_Native_LC-based project in Cursor or Claude Code.

## 2. Ask for a PowerPoint

Ask your AI tool to create a PowerPoint, e.g.:

> "Create an Autodesk-branded PowerPoint about <topic>, with these slides: ..."

Cursor and Claude Code both recognize this request via the existing
discovery mechanisms and route it to this skill — see
`SKILL.md`.

## 3. First-time setup (once per machine)

```bash
sh skill-foundry-central/integrations/brand-presentation-agent/skill/setup.sh
```

If this reports `BLOCKED`, run:

```bash
sh skill-foundry-central/integrations/brand-presentation-agent/skill/setup.sh --show-plan
```

to see exactly what is missing. Installation only proceeds with
`--install --approve-install`, and only once the license-disposition
blocker recorded in `SKILL.md` and `../LICENSE_AND_PYTHON_DECISION.md` is
actually resolved.

## 4. Generate

Once your AI tool has produced a `deck.json` (upstream Narrative + Design
passes — see the upstream `CLAUDE.md`):

```bash
python3 skill-foundry-central/integrations/brand-presentation-agent/skill/generate_presentation.py \
    generate deck.json -o ~/Documents/AI_Native_LC_Output/my-deck.pptx --qa
```

## 5. Later uses

Repeat step 3 only as a quick check — the managed environment, once
created, is reused. Skip straight to step 4.

## Windows

A PowerShell setup path exists (`scripts/project-start.ps1` against this
skill's `prerequisites.json`), but it has not yet been run on a real
Windows machine — treat it as requiring one real-machine pilot before
team-wide use.
