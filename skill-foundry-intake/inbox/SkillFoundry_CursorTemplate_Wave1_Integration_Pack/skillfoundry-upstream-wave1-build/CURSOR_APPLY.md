# CURSOR APPLY — TOKEN-MINIMAL INSTRUCTIONS

Do **not** analyze, redesign, refactor, or re-interpret this integration. ChatGPT has already performed the source review and prepared deterministic changes.

From the SkillFoundry repository root, do only the following:

```bash
# 1. Read the current upstream hash (authentication is the only reason Cursor is needed here).
UPSTREAM_COMMIT=$(git ls-remote https://git.autodesk.com/isaace/CursorTemplateDevelopment refs/heads/main | awk '{print $1}')
echo "$UPSTREAM_COMMIT"

# 2. Apply the prepared integration. Replace <PACK_DIR> with this extracted pack folder.
python3 <PACK_DIR>/apply_integration.py --root . --upstream-commit "$UPSTREAM_COMMIT"

# 3. Synchronize generated onboarding surfaces/deck using SkillFoundry's existing mechanism.
./scripts/onboarding-sync

# 4. Run prepared + existing validation.
python3 <PACK_DIR>/verify_wave1.py --root .

# 5. Run engineering restraint check using the repository's normal invocation.
python3 scripts/check_engineering_restraint.py

# 6. Show git status and diff summary.
git status --short
git diff --stat
```

If `apply_integration.py` reports **BASELINE MISMATCH**, stop. Do not repair it with AI. Send the named changed files back to ChatGPT.

If a test fails, stop and paste only the failing command/output back to ChatGPT. Do not redesign the solution.

Do not commit or push yet.

Report only:

```text
APPLY: PASS/FAIL
UPSTREAM COMMIT: <hash>
ONBOARDING SYNC: PASS/FAIL
TESTS: PASS/FAIL
ENGINEERING RESTRAINT: PASS/FAIL
WORKING TREE: CLEAN/DIRTY
FILES CHANGED: <git diff --stat summary>
BLOCKER: <none or exact failing command>
READY FOR COMMIT APPROVAL: YES/NO
```
