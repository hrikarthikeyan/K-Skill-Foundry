> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Diagrams/Business Architecture/Business-Object-Contract-View.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Business Object / Contract View

## Purpose

- Use this diagram to show **business objects** (concepts and information used in the business domain) and **contracts** (agreements that specify rights, obligations, and parameters for interaction). It supports requirements and early-stage design by making data and agreement boundaries explicit before handover to a Solution Architect.
- Typical uses: **domain data model** (business view), **key business concepts and relationships**, **contracts and SLAs** (what is agreed between provider and consumer), **product–contract** linkage (product offered with an associated contract), and **alignment** with processes or services that access or realise these objects and contracts.
- Keep the view at **business level** (objects, contracts, representations); **Product** in ArchiMate is Strategy layer—use when showing product–contract–service bundling. Do not show logical or physical data structures; use Data Architecture diagrams for logical/physical data models.

## TOGAF & ArchiMate alignment

- **TOGAF**: Aligns with **Information Mapping** and business-oriented **data concepts** in Business Architecture: key business entities, their relationships, and how they support capabilities and value streams. Contracts and products relate to TOGAF’s view of business services and agreements (e.g. SLAs, terms).
- **ArchiMate**: **Business Object** and **Contract** are **Business Layer** passive structure elements. **Business Object** = concept used in the business domain; **Contract** = specification of an agreement. **Representation** = perceptible form of information (realizes business object). **Product** (Strategy layer) = coherent collection of services and/or passive structure offered with a contract—use **association** or **realization** to link product to contract and services. Use **access** (process/function accesses object), **association** (object–object, contract–service/product), **realization** (representation realizes object; product bundles contract/service).

## Rules for this diagram

- **Tool and location**: Create and maintain the diagram in **Draw.io**; store under `Deliverables/Diagrams/` (or the relevant solution folder) using a relative path. Reusable reference material may live under `references/`.
- **Business Object**: Each **Business Object** is a **concept used within the business domain** (e.g. "Order", "Contract", "Asset", "Customer Profile"). Use one shape per concept; name objects with **noun or noun phrase** consistent with business language. Avoid technical or system-specific names unless they are the agreed business term.
- **Contract**: Use **Contract** for formal or informal **agreements** between provider and consumer (rights, obligations, functional and non-functional parameters). Link contract to **Product** (product **realizes** or is accompanied by contract) or to **Business Service** when the service is governed by the contract. Name contracts clearly (e.g. "Support SLA", "Order Terms").
- **Optional elements**: Use **Representation** for a **perceptible form** of information carried by a business object (e.g. "Order Form", "PDF Report"). Use **Product** when showing a **coherent collection of services and/or passive structure** offered with a contract. Use **access** (behaviour **accesses** object) only when linking from a separate behaviour diagram or when showing which objects a process/function uses.
- **Relationships**: Use **association** between related business objects when the relationship is not strictly realisation or access. Use **realization** (object **realized by** representation; product **realizes** or is linked to contract). Use **access** only when showing behaviour on the same diagram (process/function **accesses** object). Label relationships where the meaning is not obvious.
- **Legend and metadata**: Include a **legend** and **title, version/date, owner**. Update when domain concepts or contracts change until handover to the Solution Architect.

## Elements and relationships

- **Primary elements**
  - **Business Object**: A concept used within a particular business domain. Use for each key concept. See ArchiMate Business Layer.
  - **Contract**: A specification of an agreement (rights, obligations, parameters). Use for each contract in scope. See ArchiMate Business Layer.
- **Optional elements**
  - **Representation**: A perceptible form of information carried by a business object. See ArchiMate Business Layer.
  - **Product**: A coherent collection of services and/or passive structure, with a contract, offered as a whole. See ArchiMate Strategy layer.
  - **Business Process**, **Business Function**, **Business Service**: When showing which behaviour **accesses** or **realizes** objects/contracts.
- **Recommended relationships**
  - **Association** (object **associated with** object; contract **associated with** product/service): conceptual or contractual links.
  - **Realization** (representation **realizes** object; product **realizes** or is accompanied by contract): form of information; product–contract link.
  - **Access** (process/function **accesses** object): when behaviour is shown on the diagram.
  - **Association** (contract **associated with** business service): when a service is governed or specified by a contract (Contract is passive structure; use association, not serving).
- Use only **valid ArchiMate relationships**; label where meaning is not obvious.

## Should include

- **Title, version/date, owner** in an annotation or corner.
- **Legend** (element and relationship meanings).
- **Business Objects** (key domain concepts) with noun or noun-phrase names; **Contracts** where in scope (agreements, SLAs, terms).
- **Association**, **realization**, or **access** as appropriate between objects, contracts, and optional Product/Representation.
- **Optional**: **Representation**, **Product**; behaviour (process/function/service) that **accesses** or **realizes** objects/contracts.

## Out of scope

- Do not include logical or physical data structures (use Data Architecture Logical-Data-Model or Data-Storage-Physical), application or technology elements, or database schemas.

## Links and references

- **ArchiMate Business Layer** (Business Object, Contract, Representation, Product): `references/Archimate-Business-Layer-Elements.md`
- **ArchiMate relationships and connectors** (Association, Realization, Access): `references/Archimate-Relationships-and-Connectors.md`
- **General architecture diagram rules**: `references/Archimate-Rules-for-Solution-Architecture-Diagrams.md`
- **Architecture Diagramming rules** (purpose, reference index): `references/drawio-governance.md`
- **Data Architecture** (for logical/physical data model): `references/Logical-Data-Model.md`
- **Draw.io**: Use ArchiMate 3 Business Layer shapes; keep style consistent with the business layer.
