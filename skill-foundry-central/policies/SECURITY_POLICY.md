# Security Policy

This policy defines what is never allowed to enter `skill-foundry-central`.
Any component found to violate these rules must be rejected or fixed before
promotion, no exceptions.

## Prohibited material

- **Embedded secrets** — API keys, passwords, or any other sensitive value
  written directly into a file.
- **Personal access tokens** — tokens tied to an individual account or
  service.
- **Hardcoded credentials** — usernames, passwords, or connection strings
  written directly into code or configuration.
- **Unreviewed executable scripts** — any script, binary, or installer that
  has not been read and understood by a human before being allowed in.
- **Unknown binary files** — compiled files, archives, or other non-text
  files whose origin and purpose are not clearly documented.
- **Unsafe network calls** — code that connects to unknown or undocumented
  external addresses, especially without the user's knowledge or consent.
- **Personal absolute computer paths** — file paths that reveal a specific
  person's computer, username, or folder structure (for example,
  `/Users/janedoe/...` or `C:\Users\JaneDoe\...`).

## What to do if one of these is found

Do not attempt to "clean" the value in place and continue silently. Record
that the issue was found (describing the type of issue, not the sensitive
value itself), reject or fix the component, and note the finding in the
candidate's manifest or in `rejected/` within `skill-foundry-intake`.
