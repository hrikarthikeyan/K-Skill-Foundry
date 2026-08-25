# SkillFoundry Integration Review

## Intended boundary

SkillFoundry project identity and approved Work Intelligence records own customer/project semantics. Task Cockpit should own only personal tasks plus derived project execution references, time blocks, status, priority, due date, and owner-only progress behavior.

## What now aligns

- Schema-v3 project records reject title, summary, finish-line, and evidence semantics.
- Governed service ingress validates canonical identity and approved Work Intelligence JSON.
- Candidate Inbox remains review-first and does not automatically create tasks.
- Different valid project IDs receive separate deduplication namespaces.
- Personal tasks retain WP1/WP2 title, evidence, scheduling, reflow, completion, and Outlook behavior.
- Progress Watcher remains owner-gated in automated tests.
- No new database, OAuth infrastructure, service, dependency, secret, or customer-content store was introduced.

## What remains misaligned

- Task Cockpit performs a weaker identity check than canonical project activation because it omits duplicate-ID detection.
- Schema-v3 load trusts self-asserted references without reconnecting them to project authority.
- Later execution mutations trust stale references established earlier.
- The owner UI cannot complete the governed project-candidate acceptance connection.
- Association can discard source provenance.

## Landscape conclusion

Task Cockpit does not persist customer semantic content in normal governed flows, so it is not currently a second Work Intelligence content store. However, its weaker identity/load/mutation rules create a parallel authority decision: it can decide that a project/reference remains actionable when canonical SkillFoundry can no longer prove that fact. That is sufficient to prevent design freeze.

## Connection-first correction

Reuse the existing project identity duplicate guard, canonical project context resolution, and approved Work Intelligence validator. Add one transaction boundary to the existing JSON store and one server-side project-resolution path for the UI. Do not add a registry database, new service, new OAuth flow, or duplicate semantic state.
