> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Diagrams/Business Architecture/Business-Use-Case.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Business Use Case Diagram

## Purpose

- Use this diagram to show **who** (actors or roles) does **what** (goals or services) from a business perspective: the **use cases** or goals that the business supports and which actors or roles interact with them. It supports requirements and early-stage design by capturing user goals and scope before handover to a Solution Architect.
- Typical uses: **goal and actor mapping**, **scope of business behaviour** (what the business enables), **stakeholder–goal alignment**, **input to user stories or acceptance criteria**, and **boundary definition** (in scope vs out of scope use cases).
- Keep the view at **business level** (actors, roles, goals/services); do not show system use cases or application components. Use separate diagrams for system or application use cases if needed.

## TOGAF & ArchiMate alignment

- **TOGAF**: Supports Business Architecture by capturing **goals and actor–goal relationships** that feed Phase A (Architecture Vision) and requirements: what outcomes the business enables and for whom. Complements stakeholder maps and value streams by focusing on usage and goals.
- **ArchiMate**: **Business Layer**. Use **Business Actor** and **Business Role** for “who”; **Business Service** (behaviour exposed—the “what is offered”) or **Business Process** (sequence achieving a result—the “what is done”) for the use case/goal. **Serving** (service serves actor/role) or **association** (actor/role associated with service/process) for “actor uses use case”. **Assignment** (role assigned to actor) when showing role–actor mapping on the same diagram.

## Rules for this diagram

- **Tool and location**: Create and maintain the diagram in **Draw.io**; store under `Deliverables/Diagrams/` (or the relevant solution folder) using a relative path. Reusable reference material may live under `references/`.
- **Use case representation**: In ArchiMate, a use case or goal can be represented as a **Business Service** (behaviour the business exposes) or as a **Business Process** (sequence that achieves a result). Choose one convention and use it consistently: e.g. one shape per **business-relevant goal** (e.g. "Place Order", "Request Approval", "View Contract"). Name use cases with **verb–object** or **outcome** phrasing.
- **Actors and roles**: Use **Business Actor** (e.g. "Customer", "Regulator") or **Business Role** (e.g. "Requestor", "Approver") for who interacts with the use case. Use **assignment** only when showing role assigned to actor; for "actor uses use case" use **serving** (actor **served by** service) or **association** (actor **associated with** service/process).
- **Relationships**: Show which actor/role uses which use case (service/process) via **serving** or **association**. Optionally show **include**/ **extend**-style relationships between use cases (e.g. one process **composed of** or **triggering** another) if your notation supports it; in ArchiMate use **composition**, **triggering**, or **flow** as appropriate. Avoid overcrowding; split by domain or level if needed.
- **Boundary**: Optionally draw a **boundary** (e.g. rectangle or container) around the in-scope use cases and label it (e.g. "Order-to-Cash", "Project Alpha"). Include a **legend** and **title, version/date, owner**.
- **Maintenance**: Update when goals, actors, or scope change until handover to the Solution Architect.

## Elements and relationships

- **Primary elements**
  - **Business Actor**: Entity capable of performing behaviour (e.g. Customer, Partner). Use for external or named user types. See ArchiMate Business Layer.
  - **Business Role**: Responsibility or "hat" (e.g. Requestor, Approver). Use for internal roles that interact with use cases. See ArchiMate Business Layer.
  - **Business Service** or **Business Process**: Represents the use case or goal (e.g. "Place Order", "Approve Request"). Use one per use case; choose service for "what is offered", process for "what is done". See ArchiMate Business Layer.
- **Recommended relationships**
  - **Serving** (service **serves** actor/role; actor/role **served by** service): actor uses the use case.
  - **Association** (actor/role **associated with** service/process): actor participates in the use case.
  - **Assignment** (role **assigned to** actor): when showing role–actor mapping on the same diagram.
  - **Composition** or **Triggering** (process **composed of** sub-process; process **triggers** process): include/extend-style links between use cases when needed.
- Use only **valid ArchiMate relationships**; label where meaning is not obvious.

## Should include

- **Title, version/date, owner** in an annotation or corner.
- **Legend** (element and relationship meanings).
- **Actors or roles** (“who”) and **use cases** as Business Service or Business Process (“what”), with verb–object or outcome phrasing.
- **Serving** or **association** between actor/role and use case.
- **Optional**: **Boundary** (container) for in-scope use cases; **composition** or **triggering** for include/extend-style links.

## Out of scope

- Do not include system or application use cases, application components, or technology (use separate system use case or application diagrams).

## Links and references

- **ArchiMate Business Layer** (Business Actor, Business Role, Business Service, Business Process): `references/Archimate-Business-Layer-Elements.md`
- **ArchiMate relationships and connectors** (Serving, Association, Assignment, Composition, Triggering): `references/Archimate-Relationships-and-Connectors.md`
- **General architecture diagram rules**: `references/Archimate-Rules-for-Solution-Architecture-Diagrams.md`
- **Architecture Diagramming rules** (purpose, reference index): `references/drawio-governance.md`
- **Draw.io**: Use ArchiMate 3 Business Layer shapes; optionally use UML-style use case shapes if the team prefers and document the convention in the legend.
