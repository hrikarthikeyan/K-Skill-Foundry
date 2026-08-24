# Obsidian Trusted Workbench contract

**Status:** experimental, activation OFF in SkillFoundry 0.8.0.

`scripts/sf_obsidian_projection.py` makes a one-way Markdown projection from
approved project Context, Work Intelligence records, and project-local Trust
Receipts. A vault must be separate from both the repository and customer
project roots. Obsidian is never authoritative; generated records can be
deleted and rebuilt, while user changes surface as conflicts rather than being
silently overwritten.

No Obsidian installation, vault creation, community plugin, or production use
is authorized by this promotion.
