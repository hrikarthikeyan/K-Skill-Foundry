# Task Cockpit WP3 morning owner UAT

## Gate before UAT

Do not use real customer/project data until F-01 through F-05 in
`FINAL-INDEPENDENT-REVIEW.md` are corrected and independently rerun. Personal-only
smoke testing may continue with disposable data.

When launching from the feature worktree, explicitly set
`SKILLFOUNDRY_WORK_ROOT` to the governed canonical Work area. The location-derived
default points to the feature worktree's sibling Work location, not the canonical
OneDrive sibling used by the authoritative workspace.

## Personal execution UAT

1. Create a personal task with title, finish line, estimate, and file evidence.
2. Edit priority, due date, remaining effort, and finish line.
3. Schedule two blocks and verify the task remains separate from both blocks.
4. Complete one block partially and verify only remaining effort changes.
5. Release a block and confirm the task remains.
6. Run Suggest replan and verify existing meetings/blocks are respected.
7. Run End day and verify it proposes carry-forward without changing due dates.
8. Verify Today and Board show the same underlying task state.

## Project-boundary UAT after correction

1. Bind a task through an actual project `.skillfoundry/project.json` and approved
   project-local work record.
2. Confirm a fabricated, unknown, malformed, or mismatched project identity fails.
3. Confirm project ID, project label, and work reference cannot be changed after
   creation.
4. Submit identical source IDs for two projects and confirm both remain isolated.
5. Confirm arbitrary prose, an external cross-project path, and a nonexistent path
   cannot be used as a reference.
6. Associate a pending candidate and confirm no title/summary is lost before the
   authoritative project record exists.
7. Confirm Today/Board remains derived and opens the correct authoritative project
   reference for each item.
8. Exercise a safe legacy reference-only fixture containing empty default evidence.

## Outlook and Progress Watcher UAT

1. Use only an existing approved Autodesk Graph connection; do not create OAuth or
   persist a token.
2. Confirm created calendar blocks are private/busy and use stable task/block IDs.
3. Move and delete a block in Outlook and verify local reconciliation retains task
   state without duplication.
4. Confirm deterministic adapter results are not described as live connectivity.
5. Enable Progress Watcher as the owner and verify warning cooldown.
6. Run as a different or blank identity and verify Progress Watcher stays disabled.
7. Exercise browser notification permission and OS delivery explicitly.

## Accessibility UAT

1. Complete the workflow keyboard-only, including dialogs, Inbox actions, inspector,
   scheduling, and a non-drag Board alternative.
2. Verify focus enters dialogs, remains contained, and returns to the invoking
   control on close.
3. Verify Today, Inbox, Board, alerts, candidate count, and progress states with a
   screen reader.
4. Check focus indicators, contrast, and 390 px responsive layout.
5. Confirm no horizontal overflow and no browser console errors.

## Integration truth boundary

- Live Outlook calendar/mail: required only when an approved connection is available.
- Live Teams: may remain BLOCKED; do not infer from signal fixtures.
- Miro: out of scope and may remain NOT TESTED.
- Real customer content: prohibited until the project-boundary correction passes.
