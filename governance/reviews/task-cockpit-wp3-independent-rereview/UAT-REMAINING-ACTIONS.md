# UAT Remaining Actions

Engineering fixes and automated re-review must complete before owner UAT.

1. Verify a valid project candidate can be accepted from Candidate Inbox without entering an arbitrary filesystem path.
2. Verify copied/duplicated project identities produce a clear fail-closed owner message.
3. Verify missing or stale project authority blocks update, schedule, completion, and reflow without losing local state.
4. Repeat personal task creation, edit, schedule, partial completion, reflow, and end-of-day carry-forward.
5. Complete keyboard-only navigation using Tab, Shift+Tab, Enter, Space, Escape, and visible focus through tabs, dialogs, candidate actions, schedule, and completion.
6. Complete VoiceOver or the approved screen reader flow for landmarks, headings, tabs, candidate cards, dialogs, errors, and focus return.
7. Confirm desktop and mobile layout with real owner content; independent 390×844 smoke test passed without page overflow.
8. Confirm contrast and readability in the owner's display environment; computed representative ratios passed AA.
9. Exercise live Autodesk Outlook only through an already approved connection: create, move, delete, retry after failure, duplicate prevention, and reconciliation.
10. Confirm Progress Watcher notifications only for the owner and verify cooldown behavior across restart.

Live Outlook/Graph: **NOT TESTED**.
Screen reader: **NOT TESTED**.
Owner acceptance: **NOT PERFORMED**.
