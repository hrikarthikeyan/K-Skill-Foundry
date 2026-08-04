# Tracked Repos — Plain-Language Guide

## What this folder contains

This folder is a simple, machine-readable record of which external
("upstream") Git repositories AI_Native_LC is keeping an eye on. It does
not contain any copies of those repositories' files — only facts *about*
them, like their web address, who owns them, and what commit they were on
the last time someone checked.

## The two files, and the difference between them

- **`repositories.yaml`** — the list of repositories we've decided to
  follow, and *why*. This changes rarely: only when a new upstream source
  is added, removed, or its purpose changes.
- **`current-state.yaml`** — the most recent snapshot of what was actually
  observed on each repository (which commit it was on, when it was
  checked, whether it was reachable). This is expected to change every time
  a check is performed, as upstream repositories get new commits over
  time.

In short: `repositories.yaml` answers "what are we following and why?" and
`current-state.yaml` answers "what did we last see when we looked?"

## What this registration does — and does not — do

Registering a repository here means AI_Native_LC now has a recorded
baseline for it: a specific commit, on a specific branch, observed at a
specific time. It does **not** mean any files, code, or content from that
repository have been copied, downloaded, or run. Nothing has been
imported.

## How future checks will work

The next time someone (or some automation) checks these repositories, the
newly observed commit will be compared against the commit recorded here.
If they match, nothing has changed. If they differ, that is a *detected
change* — and it must be handled according to the rule below.

## The rule that never changes

Detected changes must enter `skill-foundry-intake` first, going through the
full inspection, decomposition, testing, and approval process. Nothing
moves automatically into `skill-foundry-central`. An upstream update is
never, by itself, a central update.
