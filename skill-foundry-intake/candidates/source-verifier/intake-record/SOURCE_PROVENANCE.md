# Source Provenance — Source Verifier

## Received artifacts

- Received integration-kit location: `skill-foundry-intake/inbox/source-verifier-skillfoundry-integration-codex.zip`
- Preserved integration-kit copy: `skill-foundry-intake/upstream-mirrors/source-verifier/source-verifier-skillfoundry-integration-codex.zip`
- Integration-kit SHA-256: `b46457ec285c4a1d14d53f4a2fdafa21ebf3d6188961423c556c0e7d35977ace`
- Received: 2026-08-18
- Source snapshot named by the kit: `source-verifier-main.zip`
- Source-snapshot SHA-256 recorded by the kit: `8049fd2fb8e6bfdf51f6891a37451e719b9cf8ab58d7b50085de00a45b1122eb`
- Repository URL stated by the kit: `https://github.com/YuqiC-Sinolytics/source-verifier`
- Exact commit or tag: unknown; no Git metadata was present in the received source snapshot.

## Ownership and permission

See `OWNER_DECLARATION.md`. The declared owner authorizes internal SkillFoundry use, modification, and maintenance. The permission basis is a direct owner authorization, not a public open-source license.

## Normalization decision

No upstream application source file was copied into the SkillFoundry implementation. The retained concepts were normalized into a clean-room, Python-standard-library evidence guardrail inside Customer Context Intelligence.

Selected concepts:

- separate source accessibility from semantic source support;
- require grounded evidence for `SUPPORTED`;
- preserve material-number specificity;
- target citation repair at the evidence gap;
- accept only grounded `SUPPORTED` replacement candidates.

Excluded implementation surfaces:

- FastAPI application and UI;
- browser extension and authenticated-page extraction;
- network fetch layer and TLS overrides;
- provider SDKs and API-key configuration;
- independent cache or evidence database;
- separate consultant-facing Source Verifier skill or capability.

## Destination

The normalized behavior is implemented only in the existing Customer Context Intelligence packages under `.cursor/skills/customer-context-intelligence/` and `.agents/skills/customer-context-intelligence/`.
