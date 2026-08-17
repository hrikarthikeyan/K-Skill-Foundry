# Small Claude Code task — apply already-tested patch

Do **not** redesign or rewrite these files. The heavy implementation and local tests are already done.

1. From the SkillFoundry repository root, copy the contents of this patch folder into the matching repository paths. Do not delete or replace unrelated files.
2. Run exactly:

```bash
python3 -m unittest discover .cursor/skills/architecture-diagramming/tests -v
python3 -m unittest discover .cursor/skills/process-mapping/tests -v
python3 -m unittest discover .cursor/skills/brand-presentation/tests -v
```

3. Run the existing SkillFoundry test suite that normally covers changed `.cursor/skills` files, if one is already documented. Do not invent new test infrastructure.
4. Inspect `git diff --check` and `git diff`.
5. Confirm no new dependency, no new user-facing skill, and no existing default capability was replaced.
6. Stop and report the diff and test output. Do not promote capability status or change onboarding/catalogue defaults unless I explicitly approve that second step.

If any patch path conflicts with a newer file that appeared after this package was prepared, stop instead of overwriting it.
